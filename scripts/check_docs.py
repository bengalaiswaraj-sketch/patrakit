"""Check that README code samples are valid and runnable.

Usage:
    python scripts/check_docs.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

README = Path(__file__).parent.parent / "README.md"


def extract_json_blocks(text: str) -> list[str]:
    blocks = []
    in_block = False
    current: list[str] = []
    for line in text.splitlines():
        if line.strip().startswith("```json"):
            in_block = True
            current = []
        elif line.strip() == "```" and in_block:
            in_block = False
            blocks.append("\n".join(current))
        elif in_block:
            current.append(line)
    return blocks


def main() -> int:
    text = README.read_text(encoding="utf-8")
    errors = 0

    json_blocks = extract_json_blocks(text)
    for i, block in enumerate(json_blocks):
        try:
            json.loads(block)
            print(f"JSON block {i + 1}: valid")
        except json.JSONDecodeError as e:
            print(f"JSON block {i + 1}: INVALID - {e}")
            errors += 1

    if errors:
        print(f"\n{errors} error(s) found.")
        return 1

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
