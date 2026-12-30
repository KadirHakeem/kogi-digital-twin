"""Install tools/safety_check.py as a git pre-commit hook (run once after `git init`).

    python tools/install_hook.py

After this, every `git commit` runs the safety check first and is blocked if it fails.
The hook lives in .git/hooks, which is never pushed to GitHub.
"""
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
hooks = ROOT / ".git" / "hooks"
if not hooks.is_dir():
    sys.exit("No .git folder yet: run `git init` first.")

hook = hooks / "pre-commit"
hook.write_text(
    "#!/bin/sh\n"
    "if command -v python >/dev/null 2>&1; then exec python tools/safety_check.py; fi\n"
    "exec py tools/safety_check.py\n",
    encoding="utf-8",
    newline="\n",
)
hook.chmod(hook.stat().st_mode | stat.S_IEXEC)
print(f"Installed pre-commit safety check at {hook.relative_to(ROOT)}")
