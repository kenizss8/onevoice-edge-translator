from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def project_python() -> str:
    windows_python = ROOT / ".venv" / "Scripts" / "python.exe"
    posix_python = ROOT / ".venv" / "bin" / "python"
    if windows_python.exists():
        return str(windows_python)
    if posix_python.exists():
        return str(posix_python)
    return sys.executable


PYTHON = project_python()

COMMANDS = [
    ("generate demo audio", [PYTHON, "scripts/make_demo_audio.py"]),
    ("check runtime engines", [PYTHON, "scripts/check_runtime.py"]),
    (
        "run evaluation",
        [PYTHON, "scripts/evaluate.py", "--report", "reports/onevoice_evaluation.md"],
    ),
    ("run tests", [PYTHON, "-m", "pytest"]),
]


def main() -> int:
    print(f"Using Python: {PYTHON}", flush=True)
    for label, command in COMMANDS:
        print(f"\n== {label} ==", flush=True)
        completed = subprocess.run(command, cwd=ROOT)
        if completed.returncode != 0:
            print(f"\nRelease check failed during: {label}", file=sys.stderr)
            return completed.returncode

    print("\nRelease check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
