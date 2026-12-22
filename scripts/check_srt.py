#!/usr/bin/env python3
"""Lint SRT structure and Indonesian-oriented readability defaults.

No third-party dependencies. This checks file structure and measurable style
heuristics only; it cannot verify that text matches or is synchronized to audio.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TIME_RE = re.compile(
    r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> "
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})$"
)


@dataclass
class Cue:
    number: int
    start: float
    end: float
    lines: list[str]


def timestamp_seconds(parts: tuple[str, ...]) -> float:
    h, m, s, ms = map(int, parts)
    return h * 3600 + m * 60 + s + ms / 1000


def parse_srt(text: str) -> tuple[list[Cue], list[str]]:
    errors: list[str] = []
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").replace("\r", "\n").strip())
    for block_i, block in enumerate(blocks, start=1):
        lines = block.splitlines()
        if len(lines) < 3:
            errors.append(f"block {block_i}: expected number, timing, and text")
            continue
        if not lines[0].strip().isdigit():
            errors.append(f"block {block_i}: cue number is not an integer")
            continue
        number = int(lines[0].strip())
        match = TIME_RE.match(lines[1].strip())
        if not match:
            errors.append(f"cue {number}: malformed timestamp line")
            continue
        start = timestamp_seconds(match.groups()[:4])
        end = timestamp_seconds(match.groups()[4:])
        if end <= start:
            errors.append(f"cue {number}: end time must be after start time")
        cues.append(Cue(number, start, end, lines[2:]))
    if not cues:
        errors.append("no valid cues found")
    return cues, errors


def lint_srt(
    text: str,
    max_cps: float = 17.0,
    max_line: int = 42,
    min_duration: float = 0.833,
    max_duration: float = 7.0,
) -> tuple[list[str], list[str]]:
    cues, errors = parse_srt(text)
    warnings: list[str] = []
    previous_start = -1.0
    previous_end = -1.0
    for cue in cues:
        if cue.start <= previous_start:
            errors.append(f"cue {cue.number}: start times are not strictly increasing")
        if cue.end <= cue.start:
            continue
        duration = cue.end - cue.start
        if duration < min_duration:
            warnings.append(f"cue {cue.number}: lasts {duration:.3f}s (minimum {min_duration:g})")
        if duration > max_duration:
            warnings.append(f"cue {cue.number}: lasts {duration:.3f}s (maximum {max_duration:g})")
        if cue.start < previous_end:
            warnings.append(f"cue {cue.number}: overlaps previous cue")
        if len(cue.lines) > 2:
            warnings.append(f"cue {cue.number}: has {len(cue.lines)} lines (maximum 2)")
        for line_no, line in enumerate(cue.lines, start=1):
            if len(line) > max_line:
                warnings.append(f"cue {cue.number}: line {line_no} has {len(line)} characters (limit {max_line})")
        chars = sum(len(line) for line in cue.lines)
        cps = chars / duration
        if cps > max_cps:
            warnings.append(f"cue {cue.number}: reading speed {cps:.1f} CPS (limit {max_cps:g})")
        previous_start = cue.start
        previous_end = cue.end
    return errors, warnings


def self_test() -> None:
    good = "1\n00:00:01,000 --> 00:00:03,000\nHalo, dunia.\n"
    bad = "1\n00:00:02,000 --> 00:00:01,000\nRusak.\n"
    errors, warnings = lint_srt(good)
    assert not errors and not warnings, (errors, warnings)
    errors, _ = lint_srt(bad)
    assert errors, "expected reversed timestamps to fail"
    print("self-test: ok")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--max-cps", type=float, default=17.0)
    parser.add_argument("--max-line", type=int, default=42)
    parser.add_argument("--min-duration", type=float, default=0.833)
    parser.add_argument("--max-duration", type=float, default=7.0)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if args.file is None:
        parser.error("provide an SRT file or use --self-test")
    try:
        text = args.file.read_text(encoding="utf-8-sig")
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 1
    errors, warnings = lint_srt(
        text,
        max_cps=args.max_cps,
        max_line=args.max_line,
        min_duration=args.min_duration,
        max_duration=args.max_duration,
    )
    for error in errors:
        print(f"ERROR: {error}")
    for warning in warnings:
        print(f"WARN: {warning}")
    if errors:
        print(f"{len(errors)} structural error(s)")
        return 1
    if warnings:
        print(f"{len(warnings)} warning(s); review against playback")
        return 2
    print("SRT structure/readability checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
