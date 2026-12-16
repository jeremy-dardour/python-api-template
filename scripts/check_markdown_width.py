"""Check line widths in tracked Markdown files."""

import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Report Markdown lines longer than 120 characters."""
    git = shutil.which("git")
    if git is None:
        sys.stderr.write("git executable not found\n")
        return 1
    # The executable comes from PATH and all arguments are fixed.
    result = subprocess.run(  # noqa: S603
        [git, "ls-files", "-z", "--", "*.md"], check=True, capture_output=True
    )
    violations = 0
    for name in result.stdout.split(b"\0"):
        if not name:
            continue
        path = Path(name.decode())
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if len(line) > 120:
                sys.stderr.write(f"{path}:{number}: {len(line)} characters (maximum 120)\n")
                violations += 1
    return int(violations > 0)


if __name__ == "__main__":
    sys.exit(main())
