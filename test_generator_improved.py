import anthropic
import json
import re
import time
import argparse
from pathlib import Path
from datetime import datetime


CHECKPOINT_FILE = "generation_checkpoint.json"


# ── Checkpoint helpers ────────────────────────────────────────────────────────

def load_checkpoint(output_dir: Path) -> dict:
    """Load existing checkpoint, or return empty state."""
    cp_path = output_dir / CHECKPOINT_FILE
    if cp_path.exists():
        try:
            return json.loads(cp_path.read_text())
        except Exception:
            pass
    return {"completed": {}, "failed": {}, "started_at": datetime.now().isoformat()}


def save_checkpoint(output_dir: Path, checkpoint: dict) -> None:
    cp_path = output_dir / CHECKPOINT_FILE
    checkpoint["updated_at"] = datetime.now().isoformat()
    cp_path.write_text(json.dumps(checkpoint, indent=2))


def mark_done(output_dir: Path, checkpoint: dict, bug: dict, result: dict) -> None:
    checkpoint["completed"][str(bug["issue_number"])] = result
    save_checkpoint(output_dir, checkpoint)


def mark_failed(output_dir: Path, checkpoint: dict, bug: dict, error: str) -> None:
    checkpoint["failed"][str(bug["issue_number"])] = {
        "error": error,
        "failed_at": datetime.now().isoformat(),
    }
    save_checkpoint(output_dir, checkpoint)


# ── Prompt / generation ───────────────────────────────────────────────────────

def build_prompt(bug_data: dict) -> str:
    files_section = ""
    for f in bug_data["files"]:
        files_section += f"""
### File: `{f['filename']}`
**Diff (patch):**
```diff
{f['patch']}
```
**Buggy version (before fix):**
```
{(f['before_fix'] or 'N/A')[:3000]}
```
**Fixed version (after fix):**
```
{(f['after_fix'] or 'N/A')[:3000]}
```
"""
    return f"""You are a senior test engineer. Your task is to write a regression test \
that **fails on the buggy code** and **passes on the fixed code**.

## Bug Report (GitHub Issue #{bug_data['issue_number']})
**Title:** {bug_data['issue_title']}
**Description:**
{bug_data['issue_body'][:2000]}

## Fix (PR #{bug_data['pr_number']})
**Title:** {bug_data['pr_title']}
**Description:**
{bug_data['pr_body'][:2000]}

## Changed Files
{files_section}

## Instructions
1. Analyze the bug and the fix carefully.
2. Write a test that exercises the EXACT buggy behavior.
3. The test MUST:
   - **FAIL** when run against the buggy (pre-fix) code
   - **PASS** when run against the fixed (post-fix) code
4. Use the project's existing test framework (detect from file extensions/imports).
5. Include clear test names describing what bug is being caught.
6. Return ONLY the test file content, no explanation.
7. At the top, add a comment with the suggested file path for the test.

Return the test as a single code block.
"""


def extract_code(text: str) -> str:
    match = re.search(r'```[\w]*\n(.*?)```', text, re.DOTALL)
    return match.group(1) if match else text


def generate_test(bug_data: dict, retries: int = 3, retry_delay: float = 5.0) -> str:
    """Call Claude API with retry on transient errors."""
    client = anthropic.Anthropic()
    prompt = build_prompt(bug_data)

    for attempt in range(1, retries + 1):
        try:
            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                system="You are an expert test engineer. Generate precise regression tests.",
                messages=[{"role": "user", "content": prompt}],
            )
            return extract_code(response.content[0].text)
        except anthropic.RateLimitError as e:
            if attempt == retries:
                raise
            wait = retry_delay * attempt
            print(f"    Rate-limited. Waiting {wait}s before retry {attempt}/{retries}…")
            time.sleep(wait)
        except anthropic.APIStatusError as e:
            # Don't retry on auth / billing errors — they won't resolve themselves
            if e.status_code in (401, 403, 402):
                raise
            if attempt == retries:
                raise
            wait = retry_delay * attempt
            print(f"    API error ({e.status_code}). Waiting {wait}s before retry {attempt}/{retries}…")
            time.sleep(wait)


def get_suggested_path(test_code: str, issue_number: int) -> str:
    match = re.search(r'#\s*(?:File|Path|Suggested path):\s*(.+)', test_code, re.IGNORECASE)
    return match.group(1).strip() if match else f"tests/test_issue_{issue_number}.py"


# ── Main pipeline ─────────────────────────────────────────────────────────────

def load_bugs(bugs_file: str) -> list:
    """Load bugs from a JSON file. Handles JSON array, JSON Lines, and single object."""
    path = Path(bugs_file)
    if not path.exists():
        raise FileNotFoundError(f"Bugs file not found: {bugs_file}")

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        raise ValueError(f"Bugs file is empty: {bugs_file}")

    # Try standard JSON first (array or single object)
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
        raise ValueError(f"Unexpected top-level JSON type: {type(data)}")
    except json.JSONDecodeError:
        pass

    # Try JSON Lines (one JSON object per line)
    bugs = []
    errors = []
    for i, line in enumerate(raw.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            bugs.append(json.loads(line))
        except json.JSONDecodeError as e:
            errors.append(f"  Line {i}: {e}")

    if bugs:
        if errors:
            print(f"Warning: skipped {len(errors)} malformed lines while parsing JSON Lines.")
        return bugs

    raise ValueError(
        f"Could not parse {bugs_file} as JSON array, single object, or JSON Lines.\n"
        + "\n".join(errors[:5])
    )


def generate_all_tests(
    bugs_file: str = "collected_bugs_317_agent1.json",
    output_dir: str = "generated_tests_agent1",
    retry_delay: float = 5.0,
    resume: bool = True,
) -> list:
    bugs = load_bugs(bugs_file)
    print(f"Loaded {len(bugs)} bugs from {bugs_file}")
    output = Path(output_dir)
    output.mkdir(exist_ok=True)

    checkpoint = load_checkpoint(output) if resume else {
        "completed": {}, "failed": {}, "started_at": datetime.now().isoformat()
    }

    already_done = set(checkpoint["completed"].keys())
    previously_failed = set(checkpoint["failed"].keys())

    pending = [b for b in bugs if str(b["issue_number"]) not in already_done]
    skipped = len(bugs) - len(pending)

    print(f"Total bugs : {len(bugs)}")
    print(f"Already done : {skipped}  (loaded from checkpoint)")
    print(f"Previously failed : {len(previously_failed)}")
    print(f"To generate : {len(pending)}")
    print()

    for idx, bug in enumerate(pending, 1):
        issue_num = bug["issue_number"]
        print(f"[{idx}/{len(pending)}] Issue #{issue_num} — {bug.get('issue_title', '')[:60]}")
        try:
            test_code = generate_test(bug, retry_delay=retry_delay)

            suggested_path = get_suggested_path(test_code, issue_num)
            test_file = output / f"test_issue_{issue_num}.py"
            test_file.write_text(test_code)

            result = {
                "issue_number": issue_num,
                "test_file": str(test_file),
                "suggested_path": suggested_path,
                "pre_fix_sha": bug.get("pre_fix_sha"),
                "merge_commit_sha": bug.get("merge_commit_sha"),
                "generated_at": datetime.now().isoformat(),
            }
            mark_done(output, checkpoint, bug, result)
            print(f"  ✓  {test_file}")

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Progress saved — rerun to resume.")
            break
        except Exception as e:
            mark_failed(output, checkpoint, bug, str(e))
            print(f"  ✗  {e}")

    # Write final manifest from checkpoint
    all_results = list(checkpoint["completed"].values())
    (output / "manifest.json").write_text(json.dumps(all_results, indent=2))

    total = len(bugs)
    done = len(checkpoint["completed"])
    failed = len(checkpoint["failed"])
    print(f"\nDone: {done}/{total}  |  Failed: {failed}  |  Remaining: {total - done - failed}")
    return all_results


# ── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate regression tests from collected bugs.")
    parser.add_argument(
        "--bugs-file", default="collected_sherlock-project_sherlock.json",
        help="Path to JSON file with collected bugs (default: collected_sherlock-project_sherlock.json)",
    )
    parser.add_argument(
        "--output-dir", default="generated_tests_sherlock",
        help="Directory to write generated tests (default: generated_tests_sherlock)",
    )
    parser.add_argument(
        "--retry-delay", type=float, default=5.0,
        help="Base delay in seconds between retries (default: 5)",
    )
    parser.add_argument(
        "--no-resume", action="store_true",
        help="Ignore existing checkpoint and start fresh",
    )
    args = parser.parse_args()

    generate_all_tests(
        bugs_file=args.bugs_file,
        output_dir=args.output_dir,
        retry_delay=args.retry_delay,
        resume=not args.no_resume,
    )