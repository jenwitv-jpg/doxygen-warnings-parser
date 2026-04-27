"""Parse a doxygen warnings log into CSV.

Doxygen prints each warning as a single line in the form

    <file>:<line>: warning: <message>

(some configurations also emit `error:` instead of `warning:`).
Anything that does not match that shape - blank lines, banners,
multi-line continuation text - is treated as noise and skipped.

Usage:
    python parser.py <warnings.log> [-o output.csv]
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path
from typing import Iterable, Iterator, Tuple

# colon is the separator doxygen uses between file, line and message.
# capture the three parts; tolerate whitespace around the marker so we match
# both "warning:" and " warning :".
WARNING_RE = re.compile(
    r"^(?P<file>.+?):(?P<line>\d+):\s*(?:warning|error)\s*:\s*(?P<message>.*)$"
)

CSV_HEADER = ("Line", "File", "Message")

Row = Tuple[str, str, str]


def parse_warnings(log_path: Path) -> Iterator[Row]:
    """Yield (line, file, message) tuples for each standard warning line."""
    with log_path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            m = WARNING_RE.match(raw.rstrip("\r\n"))
            if m is None:
                continue
            yield m.group("line"), m.group("file"), m.group("message").strip()


def write_csv(rows: Iterable[Row], output_path: Path) -> int:
    """Write rows to CSV. Returns the number of data rows written."""
    count = 0
    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(CSV_HEADER)
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Parse a doxygen warnings log file into CSV "
        "(columns: Line, File, Message).",
    )
    p.add_argument("log", type=Path, help="doxygen warnings log file to read")
    p.add_argument(
        "-o", "--output",
        type=Path,
        default=Path("warnings.csv"),
        help="output CSV path (default: warnings.csv)",
    )
    args = p.parse_args(argv)

    if not args.log.is_file():
        print(f"error: log file not found: {args.log}", file=sys.stderr)
        return 1

    n = write_csv(parse_warnings(args.log), args.output)
    print(f"parsed {n} warning(s) -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
