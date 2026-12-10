"""Validate structure, required sections, and link hygiene of the profile README."""

from pathlib import Path
import re
import sys

REQUIRED_SECTIONS = [
    "## About Me",
    "## Tech Stack",
    "## Coding Profiles",
    "## GitHub Statistics",
    "## Current Learning",
    "## Projects",
]

REQUIRED_LINKS = [
    "https://github.com/anapviraj-ai",
    "https://leetcode.com/u/Vrj_07/",
    "https://www.hackerrank.com/profile/anapviraj",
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

    for url in REQUIRED_LINKS:
        if url not in content:
            print(f"ERROR: Expected profile URL not found: {url}")
            return 1

    for pattern in DISALLOWED_PATTERNS:
        if re.search(pattern, content):
            print(f"ERROR: Disallowed placeholder or secret pattern found: {pattern}")
            return 1

    print("Profile README health check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
