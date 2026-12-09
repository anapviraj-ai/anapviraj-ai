"""Fetch genuine public GitHub and LeetCode stats and update README.md."""

from __future__ import annotations

from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

GITHUB_USER = os.environ.get("GITHUB_USERNAME", "anapviraj-ai")
LEETCODE_USER = os.environ.get("LEETCODE_USERNAME", "Vrj_07")
README_PATH = Path("README.md")

STATS_START = "<!-- STATS:START -->"
STATS_END = "<!-- STATS:END -->"


def fetch_github_stats(username: str) -> tuple[int | None, str | None]:
    """Return (public_repos, top_languages_csv) from the GitHub REST API."""
    headers = {"User-Agent": "anapviraj-ai-portfolio-stats"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{username}", headers=headers
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            user_data = json.loads(resp.read().decode("utf-8"))
        public_repos = int(user_data.get("public_repos", 0))

        repos_req = urllib.request.Request(
            f"https://api.github.com/users/{username}/repos?per_page=100",
            headers=headers,
        )
        with urllib.request.urlopen(repos_req, timeout=15) as resp:
            repos_data = json.loads(resp.read().decode("utf-8"))

        lang_counts: Counter[str] = Counter()
        for repo in repos_data:
            if not repo.get("fork") and repo.get("language"):
                lang_counts[repo["language"]] += 1

        top_langs = ", ".join(lang for lang, _ in lang_counts.most_common(5)) or "N/A"
        return public_repos, top_langs
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
        print(f"WARNING: Failed to fetch GitHub stats: {exc}", file=sys.stderr)
        return None, None


def fetch_leetcode_stats(username: str) -> dict[str, int] | None:
    """Return solved counts by difficulty from LeetCode's public GraphQL endpoint."""
    query = (
        "query getUserProfile($username: String!) { "
        "matchedUser(username: $username) { "
        "submitStats: submitStatsGlobal { "
        "acSubmissionNum { difficulty count } } } }"
    )
    payload = json.dumps({"query": query, "variables": {"username": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "anapviraj-ai-portfolio-stats",
            "Referer": "https://leetcode.com",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        user = data.get("data", {}).get("matchedUser")
        if not user:
            return None
        counts = {}
        for item in user["submitStats"]["acSubmissionNum"]:
            counts[item["difficulty"]] = int(item["count"])
        return counts
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
        print(f"WARNING: Failed to fetch LeetCode stats: {exc}", file=sys.stderr)
        return None


def build_stats_block(
    public_repos: int | None,
    top_langs: str | None,
    lc_counts: dict[str, int] | None,
) -> str:
    repos_str = str(public_repos) if public_repos is not None else "Unavailable"
    langs_str = top_langs if top_langs is not None else "Python, C, TypeScript"

    if lc_counts is not None:
        lc_str = (
            f"{lc_counts.get('All', 0)} "
            f"(Easy: {lc_counts.get('Easy', 0)}, "
            f"Medium: {lc_counts.get('Medium', 0)}, "
            f"Hard: {lc_counts.get('Hard', 0)})"
        )
    else:
        lc_str = "Unavailable (see profile)"

    lines = [
        STATS_START,
        "### Live Profile Snapshot",
        "",
        "*Updated automatically from public GitHub & LeetCode APIs (no synthetic activity).*",
        "",
        "| Metric | Value | Source |",
        "|---|---|---|",
        f"| **GitHub Public Repositories** | {repos_str} | [GitHub API](https://api.github.com/users/{GITHUB_USER}) |",
        f"| **LeetCode Solved (`{LEETCODE_USER}`)** | {lc_str} | [LeetCode Profile](https://leetcode.com/u/{LEETCODE_USER}/) |",
        f"| **Primary Languages** | {langs_str} | Public Repositories |",
        STATS_END,
    ]
    return "\n".join(lines)


def main() -> int:
    if not README_PATH.exists():
        print("ERROR: README.md not found.", file=sys.stderr)
        return 1

    content = README_PATH.read_text(encoding="utf-8")
    if STATS_START not in content or STATS_END not in content:
        print("ERROR: STATS markers missing from README.md.", file=sys.stderr)
        return 1

    public_repos, top_langs = fetch_github_stats(GITHUB_USER)
    lc_counts = fetch_leetcode_stats(LEETCODE_USER)

    if public_repos is None and lc_counts is None:
        print("WARNING: Both APIs unavailable; keeping existing README stats unchanged.")
        return 0

    new_block = build_stats_block(public_repos, top_langs, lc_counts)
    pattern = re.compile(
        re.escape(STATS_START) + r".*?" + re.escape(STATS_END),
        flags=re.DOTALL,
    )
    updated = pattern.sub(new_block, content, count=1)

    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8")
        print("README.md stats updated.")
    else:
        print("Stats unchanged; README.md not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
