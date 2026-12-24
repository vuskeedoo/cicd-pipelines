"""Keep the two existing AWS commit hooks separate from the portable CI checks."""

import subprocess
import sys
from pathlib import Path

COMMANDS = {"fast": ["tools/check.py", "fast"], "staged": ["tools/staged.py"]}


def main(task: str) -> int:
    """Delegate to the AWS toolchain when present, and fail on incomplete installs."""
    if not any(Path(p).exists() for p in ("tools/providers.json", "tools/staged.py")):
        print("Standalone project. No AWS repository hooks selected.")
        return 0
    command = COMMANDS[task]
    if not Path(command[0]).is_file():
        print(f"Missing required repository check: {command[0]}", file=sys.stderr)
        return 1
    return subprocess.run([sys.executable, *command], check=False).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
