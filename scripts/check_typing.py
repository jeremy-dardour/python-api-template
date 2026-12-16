"""Reject comments that turn off basedpyright's reportAny rule for a whole file.

reportAny flags values typed as Any, which the type checker cannot verify. A file-level comment such as
`# pyright: reportAny=false` would also hide every untyped value added to that file later, and no Ruff or
basedpyright rule forbids it. A line-level `# pyright: ignore[reportAny]` is still allowed.
"""

import re
import sys
import tokenize
from pathlib import Path

_REPORT_ANY_DOWNGRADE = re.compile(r"#\s*pyright:.*\breportAny\s*=\s*(false|none|warning|information)\b")


def _check_file(path: Path) -> list[str]:
    with tokenize.open(path) as source:
        return [
            f"{path}:{token.start[0]}: keep reportAny enabled and use a diagnostic-specific ignore if needed"
            for token in tokenize.generate_tokens(source.readline)
            if token.type == tokenize.COMMENT and _REPORT_ANY_DOWNGRADE.match(token.string)
        ]


if __name__ == "__main__":
    problems = [
        problem
        for directory in sys.argv[1:]
        for path in sorted(Path(directory).rglob("*.py"))
        for problem in _check_file(path)
    ]
    if problems:
        sys.exit("\n".join(problems))
