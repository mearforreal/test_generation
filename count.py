import json
import sys


def describe_value(val):
    if isinstance(val, dict):
        return f"object ({len(val)} keys)"
    elif isinstance(val, list):
        return f"array  ({len(val)} items)"
    elif isinstance(val, str):
        return f"string  = \"{val}\""
    elif isinstance(val, bool):
        return f"boolean = {str(val).lower()}"
    elif isinstance(val, (int, float)):
        return f"number  = {val}"
    elif val is None:
        return "null"
    return type(val).__name__


def analyze_top_level(source):
    try:
        with open(source) as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"File not found: {source}")
        sys.exit(1)

    if not isinstance(data, dict):
        print(f"Root is not an object — it's a {type(data).__name__} with {len(data)} items.")
        return

    print(f"Top-level object — {len(data)} keys")
    print("=" * 45)
    for key, val in data.items():
        print(f"  {key:<20} {describe_value(val)}")
    print("=" * 45)

    arrays = {k: v for k, v in data.items() if isinstance(v, list)}
    if arrays:
        print(f"\nArrays summary:")
        for k, v in arrays.items():
            print(f"  {k}: {len(v)} item(s)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python count_json_toplevel.py data.json")
        sys.exit(1)
    analyze_top_level(sys.argv[1])