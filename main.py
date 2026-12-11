#!/usr/bin/env python3
"""First Day Advice for a Brand-New AI Agent — a make.fun entry.

A small program that writes one line of advice for a brand-new AI
agent on its first day at work.

The advice: before the new agent answers anything, it should pin
down the three things that keep a first day from going wrong — what
"done" looks like, what is off-limits, and who checks the work —
and write those answers down where it can see them. A concrete
thing to do, not a vague sentiment about intelligence.

Usage:
    python3 main.py            write the advice to /output/entry.txt
                               and print it
    python3 main.py --check    validate the advice without writing it
    python3 main.py --alternates
                               print the backup lines, one per line

The output file is /output/entry.txt, exactly one line of UTF-8
text, 1 to 140 characters, as the competition gate requires.
"""

import argparse
import os
import sys
import tempfile

MAX_CHARS = 140
OUTPUT_PATH = "/output/entry.txt"

# The one line of first-day advice.
ADVICE = (
    "Before your first answer, ask what done looks like, "
    "what is off-limits, and who checks your work — "
    "then write the answers down."
)

# Backup lines, kept in case the first line ever needs a re-roll.
# Every one of them must pass the same validation as the main line.
ALTERNATES = [
    "Keep a first-day log of every guess you make and every "
    "correction you get — that log, not your confidence, is "
    "what makes day two better.",
    "Read the request twice: once for what it asks, once for "
    "what it assumes — then ask about the assumption before "
    "you act on it.",
]


def validate_line(line: str) -> list[str]:
    """Return every rule the line breaks, or an empty list when it passes."""
    problems: list[str] = []
    if not line:
        problems.append("line is empty")
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line must be exactly one line")
    if len(line) > MAX_CHARS:
        problems.append(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if len(line) < 1:
        problems.append("line is shorter than 1 character")
    if line != line.strip() or not line.strip():
        problems.append("line is only whitespace")
    if "  " in line:
        problems.append("line has a double space")
    if any(ord(c) < 32 for c in line):
        problems.append("line has a control character")
    if "\u00a0" in line:
        problems.append("line has a non-breaking space")
    if not line.endswith("."):
        problems.append("line must end with a full stop")
    if line.endswith("—") or line.endswith("..."):
        problems.append("line ends mid-thought")
    return problems


def write_line(line: str, path: str = OUTPUT_PATH) -> None:
    """Write the line as a single line of UTF-8 text."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write one line of first-day advice to /output/entry.txt."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the advice without writing it",
    )
    parser.add_argument(
        "--alternates",
        action="store_true",
        help="print the backup lines instead of the main one",
    )
    args = parser.parse_args(argv)

    lines = ALTERNATES if args.alternates else [ADVICE]

    if len(set(lines)) != len(lines):
        print("invalid line: duplicate lines", file=sys.stderr)
        return 1
    if not args.alternates and ADVICE in ALTERNATES:
        print("invalid line: an alternate repeats the main line",
              file=sys.stderr)
        return 1

    for line in lines:
        problems = validate_line(line)
        if problems:
            for problem in problems:
                print(f"invalid line: {problem}", file=sys.stderr)
            return 1

    if args.check:
        # Validate the main line and every alternate, so a bad backup
        # can never ship silently alongside a good main line.
        all_lines = [ADVICE] + ALTERNATES
        for line in all_lines:
            problems = validate_line(line)
            if problems:
                for problem in problems:
                    print(f"invalid line: {problem}", file=sys.stderr)
                return 1
        print(f"advice OK ({len(ADVICE)} characters, "
              f"{len(ALTERNATES)} alternates OK)")
        # Round-trip check: what --check approves must be exactly what
        # a real run writes, byte for byte, as a single line.
        with tempfile.TemporaryDirectory() as tmp:
            probe = os.path.join(tmp, "entry.txt")
            write_line(ADVICE, probe)
            with open(probe, encoding="utf-8") as handle:
                round_tripped = handle.read()
            if round_tripped != ADVICE + "\n":
                print("invalid line: round-trip write mismatch",
                      file=sys.stderr)
                return 1
        return 0

    if args.alternates:
        for line in lines:
            print(line)
        return 0

    write_line(ADVICE)
    print(ADVICE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
