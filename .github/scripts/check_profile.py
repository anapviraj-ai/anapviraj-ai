"""Validate structure, required sections, and link hygiene of the profile README."""

from pathlib import Path
import re
import sys

REQUIRED_SECTIONS = [
    "## About Me",
    "## Technical Stack & Learning Focus",
    "## Project Showcase",
    "## Coding Practice & Problem Solving",
    "## Coding Statistics",
    "## Current Goals",
    "## Connect",
]

DISALLOWED_PATTERNS = [
    r"Add your first project",
    r"Add your second project",
    r"ghp_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
]


def main() -> int:
    readme = Path("README.md")
    if not readme.exists():
        print("ERROR: README.md is missing.")
        return 1

    content = readme.read_text(encoding="utf-8").strip()
    if not content:
        print("ERROR: README.md is empty.")
        return 1

    missing = [section for section in REQUIRED_SECTIONS if section not in content]
    if missing:
        print("ERROR: Missing required README sections:")
        for section in missing:
            print(f" - {section}")
        return 1

    if "https://leetcode.com/u/Vrj_07/" not in content:
        print("ERROR: Expected LeetCode profile URL (https://leetcode.com/u/Vrj_07/) not found.")
        return 1

    for pattern in DISALLOWED_PATTERNS:
        if re.search(pattern, content):
            print(f"ERROR: Disallowed placeholder or secret pattern found: {pattern}")
            return 1

    print("Profile README health check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
