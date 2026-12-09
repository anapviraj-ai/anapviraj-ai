"""Check repository documentation, secret hygiene, and basic Python syntax."""

from pathlib import Path
import py_compile
import re
import sys

FORBIDDEN_FILES = {".env", ".env.local", ".env.production", "id_rsa", "id_ed25519"}
FORBIDDEN_EXTENSIONS = {".pem", ".key", ".p12", ".pfx"}
SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"LEETCODE_SESSION\s*=\s*['\"]?[^\s'\"]{10,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
TEXT_EXTENSIONS = {".md", ".py", ".yml", ".yaml", ".json", ".txt", ".c", ".h"}


def check_readme() -> list[str]:
    readme = Path("README.md")
    if not readme.exists():
        return ["README.md is missing."]
    if not readme.read_text(encoding="utf-8").strip():
        return ["README.md is empty."]
    return []


def check_secrets(root: Path) -> list[str]:
    errors: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.name in FORBIDDEN_FILES or path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"Forbidden secret/key file detected: {path}")
            continue
        if path.suffix.lower() in TEXT_EXTENSIONS:
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError as exc:
                errors.append(f"Could not read {path}: {exc}")
                continue
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    errors.append(f"Potential secret pattern in {path}")
    return errors


def check_python_syntax(root: Path) -> list[str]:
    errors: list[str] = []
    for path in root.rglob("*.py"):
        if ".git" in path.parts:
            continue
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Python syntax error in {path}: {exc}")
    return errors


def main() -> int:
    root = Path(".")
    errors = []
    errors.extend(check_readme())
    errors.extend(check_secrets(root))
    errors.extend(check_python_syntax(root))

    if errors:
        print("Repository quality check FAILED:")
        for err in errors:
            print(f" - {err}")
        return 1

    print("Repository quality check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
