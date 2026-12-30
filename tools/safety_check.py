"""Block a commit if anything risky is about to go to GitHub.

Checks every file git would commit (tracked + new, minus .gitignore) for:
  - secret-looking files (.env, keys, credentials)
  - API keys, tokens, passwords and private keys in the text
  - personal machine paths (C:\\Users\\<you>, /home/<you>)
  - files over 5 MB (data dumps belong outside the repo)

Run by hand:      python tools/safety_check.py
Or install it as a pre-commit hook (runs on every commit, see README).
Exit code 1 = something risky found, commit blocked.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 5 * 1024 * 1024

RISKY_NAMES = re.compile(
    r"(^|/)(\.env(\..*)?|.*\.(key|pem|p12|pfx)|credentials.*\.json|service-account.*\.json|token.*\.json|id_rsa.*)$",
    re.IGNORECASE,
)
RISKY_TEXT = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "GitHub token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "OpenAI/Anthropic-style key": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    "Google API key": re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    "hard-coded secret": re.compile(
        r"(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]", re.IGNORECASE
    ),
    "personal Windows path": re.compile(r"[A-Za-z]:\\+Users\\+[^\\\s\"']+", re.IGNORECASE),
    "personal Linux/Mac path": re.compile(r"/(home|Users)/[a-z0-9_.-]+/", re.IGNORECASE),
}
ALLOW_IN = {"tools/safety_check.py", ".env.example"}  # this file holds the patterns themselves


def files_to_commit() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return [line for line in out.stdout.splitlines() if line]


def main() -> int:
    problems = []
    for rel in files_to_commit():
        path = ROOT / rel
        if not path.is_file():
            continue
        if RISKY_NAMES.search(rel):
            problems.append(f"{rel}: secret-looking file name")
        if path.stat().st_size > MAX_BYTES:
            problems.append(f"{rel}: larger than 5 MB")
            continue
        if rel in ALLOW_IN:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # binary file
        for label, pattern in RISKY_TEXT.items():
            if pattern.search(text):
                problems.append(f"{rel}: contains a {label}")

    if problems:
        print("SAFETY CHECK FAILED — nothing was committed:")
        for p in problems:
            print(f"  - {p}")
        print("Fix these (or add the file to .gitignore), then try again.")
        return 1
    print("Safety check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
