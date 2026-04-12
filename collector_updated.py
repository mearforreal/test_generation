# collector.py
import argparse
import requests
import subprocess
import json
import os
import re
from pathlib import Path

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

import time

def github_get(url, headers=HEADERS, params=None, retries=3, timeout=30):
    """Robust GitHub API GET with timeout and retry on transient errors."""
    for attempt in range(retries):
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=timeout)
            resp.raise_for_status()
            return resp
        except requests.exceptions.Timeout:
            print(f"  ⏱ Timeout on attempt {attempt+1}/{retries}: {url}")
            if attempt < retries - 1:
                time.sleep(2 ** attempt)  # exponential backoff: 1s, 2s, 4s
            else:
                print(f"  ✗ Giving up after {retries} timeouts")
                return None
        except requests.exceptions.RequestException as e:
            print(f"  ✗ Request error: {e}")
            return None
    return None

def get_issues(owner, repo, max_issues=50, labels=None):
    """Fetch closed issues that were fixed by a PR, paginating as needed.
    
    Args:
        labels: Optional label filter string (e.g. "bug"). If None, collects all closed issues.
    """
    url = f"https://api.github.com/repos/{owner}/{repo}/issues"
    results = []
    page = 1

    while len(results) < max_issues:
        batch_size = min(100, max_issues - len(results))  # never exceed 100 per page
        params = {
            "state": "closed",
            "per_page": batch_size,
            "page": page,
            "sort": "updated",
            "direction": "desc",
        }
        if labels:
            params["labels"] = labels

        resp = github_get(url, headers=HEADERS, params=params)
        if resp is None:
            print("  ✗ Failed to fetch issues page, stopping pagination")
            break
        resp.raise_for_status()
        page_data = resp.json()
        # Exclude PRs (GitHub issues API returns PRs too)
        batch = [i for i in page_data if "pull_request" not in i]

        if not batch:
            break  # no more pages

        results.extend(batch)
        page += 1

        # GitHub returned fewer than requested → we've hit the last page
        if len(page_data) < batch_size:
            break

    return results[:max_issues]


def find_closing_pr(owner, repo, issue_number):
    """Find the PR that closed this issue using the Timeline API."""
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_number}/timeline"
    headers = {**HEADERS, "Accept": "application/vnd.github.mockingbird-preview+json"}
    resp = github_get(url, headers=headers)
    if resp is None:
        print(f"  ✗ Failed to fetch timeline for issue #{issue_number}")
        return None
    resp.raise_for_status()

    for event in resp.json():
        # "cross-referenced" events link to PRs that mention the issue
        if event.get("event") == "cross-referenced":
            source = event.get("source", {}).get("issue", {})
            if source.get("pull_request") and source.get("state") == "closed":
                return source["number"]

        # "connected" or "closed" events directly link a PR
        if event.get("event") == "closed" and event.get("commit_id"):
            # Find PR containing this commit
            commit_sha = event["commit_id"]
            pr_url = f"https://api.github.com/repos/{owner}/{repo}/commits/{commit_sha}/pulls"
            pr_resp = github_get(pr_url, headers=HEADERS)
            if pr_resp is not None and pr_resp.ok and pr_resp.json():
                return pr_resp.json()[0]["number"]

    return None


def get_pr_details(owner, repo, pr_number):
    """Get PR metadata, merge commit, and diff."""
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    pr_resp = github_get(url, headers=HEADERS)
    if pr_resp is None:
        print(f"  ✗ Failed to fetch PR #{pr_number} details")
        return {
            "pr_number": pr_number,
            "title": None,
            "body": None,
            "merge_commit_sha": None,
            "base_sha": None,
            "head_sha": None,
            "files_changed": [],
            "commits": [],
        }
    pr = pr_resp.json()

    files_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    files_raw = github_get(files_url, headers=HEADERS)
    files_resp = files_raw.json() if files_raw is not None else []

    commits_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/commits"
    commits_raw = github_get(commits_url, headers=HEADERS)
    commits_resp = commits_raw.json() if commits_raw is not None else []

    # Guard against API errors returning a dict instead of a list
    files = files_resp if isinstance(files_resp, list) else []
    commits = commits_resp if isinstance(commits_resp, list) else []

    return {
        "pr_number": pr_number,
        "title": pr.get("title"),
        "body": pr.get("body"),
        "merge_commit_sha": pr.get("merge_commit_sha"),
        "base_sha": pr.get("base", {}).get("sha"),
        "head_sha": pr.get("head", {}).get("sha"),
        "files_changed": [
            {
                "filename": f["filename"],
                "status": f["status"],
                "patch": f.get("patch", ""),
                "additions": f["additions"],
                "deletions": f["deletions"],
            }
            for f in files
        ],
        "commits": [c["sha"] for c in commits],
    }

def get_commit_before_fix(owner, repo, merge_commit_sha):
    """Get the parent commit (state before the fix was applied)."""
    url = f"https://api.github.com/repos/{owner}/{repo}/commits/{merge_commit_sha}"
    resp = github_get(url, headers=HEADERS)
    if resp is None:
        print(f"  ✗ Failed to fetch commit {merge_commit_sha}")
        return None
    data = resp.json()
    parents = data.get("parents", [])
    if parents:
        return parents[0]["sha"]  # first parent = mainline before merge
    return None


def get_file_content_at_commit(owner, repo, filepath, commit_sha):
    """Fetch file content at a specific commit."""
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{filepath}?ref={commit_sha}"
    resp = github_get(url, headers=HEADERS)
    if resp is None:
        return None
    if resp.status_code == 200:
        import base64
        data = resp.json()
        if isinstance(data, list):
            return None  # path resolved to a directory, not a file
        content = data.get("content", "")
        if not content:
            return None
        return base64.b64decode(content).decode("utf-8", errors="replace")
    return None


def collect_data(owner, repo, max_issues=20, labels=None):
    """Main collection pipeline."""
    issues = get_issues(owner, repo, max_issues, labels=labels)
    results = []

    for issue in issues:
        issue_number = issue["number"]
        print(f"Processing issue #{issue_number}: {issue['title']}")

        # Find closing PR
        pr_number = find_closing_pr(owner, repo, issue_number)
        if not pr_number:
            print(f"  ⏭ No closing PR found, skipping")
            continue

        # Get PR details
        pr = get_pr_details(owner, repo, pr_number)
        if not pr["merge_commit_sha"]:
            print(f"  ⏭ PR not merged, skipping")
            continue

        # Get commit before fix
        pre_fix_sha = get_commit_before_fix(owner, repo, pr["merge_commit_sha"])

        # Get file contents BEFORE and AFTER the fix
        files_context = []
        skip_issue = False
        for f in pr["files_changed"]:
            before_content = get_file_content_at_commit(
                owner, repo, f["filename"], pre_fix_sha
            ) if pre_fix_sha else None

            after_content = get_file_content_at_commit(
                owner, repo, f["filename"], pr["merge_commit_sha"]
            )

            if after_content is None:
                print(f"  ⏭ Could not fetch after_fix for {f['filename']}, skipping issue")
                skip_issue = True
                break

            files_context.append({
                "filename": f["filename"],
                "patch": f["patch"],
                "before_fix": before_content,
                "after_fix": after_content,
            })

        if skip_issue:
            continue

        result = {
            "issue_number": issue_number,
            "issue_title": issue["title"],
            "issue_body": issue.get("body", ""),
            "issue_labels": [l["name"] for l in issue.get("labels", [])],
            "pr_number": pr_number,
            "pr_title": pr["title"],
            "pr_body": pr.get("body", ""),
            "merge_commit_sha": pr["merge_commit_sha"],
            "pre_fix_sha": pre_fix_sha,
            "files": files_context,
        }
        results.append(result)
        print(f"  ✓ Collected: PR #{pr_number}, {len(files_context)} files")

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect issue/PR pairs from a GitHub repo.")
    parser.add_argument("repo", help="Owner and repo in the form owner/repo (e.g. facebook/react)")
    parser.add_argument(
        "--max",
        type=int,
        default=20,
        dest="max_issues",
        help="Maximum number of issues to collect (default: 20). Paginates automatically beyond 100.",
    )
    parser.add_argument(
        "--labels",
        type=str,
        default=None,
        help="Comma-separated label filter (e.g. 'bug' or 'bug,enhancement'). If omitted, collects all closed issues.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output JSON file path. Defaults to collected_<owner>_<repo>.json",
    )
    args = parser.parse_args()

    owner, repo = args.repo.split("/")
    label_info = f" with labels [{args.labels}]" if args.labels else ""
    print(f"Collecting up to {args.max_issues} issues{label_info} from {owner}/{repo}…\n")

    data = collect_data(owner, repo, max_issues=args.max_issues, labels=args.labels)

    output_path = Path(args.output) if args.output else Path(f"collected_{owner}_{repo}.json")
    output_path.write_text(json.dumps(data, indent=2))
    print(f"\n✅ Collected {len(data)} issues → {output_path}")