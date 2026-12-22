#!/usr/bin/env python3
"""Lint SRT structure and Indonesian-oriented readability defaults (stdlib only)."""
import argparse
import re
import sys
from pathlib import Path

STAMP = re.compile(r"^(\d{2,}:\d{2}:\d{2})[,.](\d{3})$")
TIME = re.compile(r"^(\d{2,}:\d{2}:\d{2}[,.]\d{3})\s+-->\s+(\d{2,}:\d{2}:\d{2}[,.]\d{3})(?:\s+.*)?$")


def millis(value):
    m = STAMP.fullmatch(value.strip())
    if not m:
        raise ValueError(f"invalid timestamp: {value!r}")
    h, minute, second = map(int, m.group(1).split(":"))
    if minute > 59 or second > 59:
        raise ValueError(f"invalid timestamp: {value!r}")
    return ((h * 60 + minute) * 60 + second) * 1000 + int(m.group(2))


def parse(text):
    blocks = re.split(r"\r?\n\s*\r?\n", text.strip())
    cues = []
    cue_ids = set()
    for n, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].strip().isdigit():
            raise ValueError(f"block {n}: expected numeric cue ID, timestamp, and text")
        cue_id = int(lines[0].strip())
        if cue_id in cue_ids:
            raise ValueError(f"block {n}: duplicate cue ID {cue_id}")
        cue_ids.add(cue_id)
        match = TIME.fullmatch(lines[1].strip())
        if not match:
            raise ValueError(f"block {n}: invalid timing line")
        start, end = millis(match.group(1)), millis(match.group(2))
        if end <= start:
            raise ValueError(f"block {n}: end must be after start")
        body = [line.rstrip() for line in lines[2:]]
        if not any(line.strip() for line in body):
            raise ValueError(f"block {n}: empty subtitle")
        cues.append((start, end, body))
    return cues


def check(text, max_cps=17.0, max_line=42, min_duration=0.833, max_duration=7.0):
    cues = parse(text)
    errors, warnings = [], []
    previous_start = previous_end = -1
    for i, (start, end, lines) in enumerate(cues, 1):
        if start < previous_start:
            errors.append(f"cue {i}: start time is out of order")
        if start < previous_end:
            warnings.append(f"cue {i}: overlaps previous cue by {previous_end-start} ms")
        duration = (end - start) / 1000
        if duration < min_duration:
            warnings.append(f"cue {i}: lasts {duration:.3f} seconds (minimum {min_duration:g})")
        if duration > max_duration:
            warnings.append(f"cue {i}: lasts {duration:.3f} seconds (maximum {max_duration:g})")
        if len(lines) > 2:
            warnings.append(f"cue {i}: more than 2 text lines")
        longest = max(map(len, lines))
        if longest > max_line:
            warnings.append(f"cue {i}: line has {longest} characters (limit {max_line})")
        cps = sum(len(line.strip()) for line in lines) * 1000 / (end - start)
        if cps > max_cps:
            warnings.append(f"cue {i}: reading speed {cps:.1f} chars/s (limit {max_cps:g})")
        previous_start, previous_end = start, end
    return errors, warnings


def self_test():
    good = "1\n00:00:01,000 --> 00:00:03,000\nHello.\n\n2\n00:00:04,000 --> 00:00:06,000\nWorld.\n"
    assert check(good) == ([], [])
    try:
        parse("1\n00:00:02,000 --> 00:00:01,000\nNope\n")
    except ValueError:
        pass
    else:
        raise AssertionError("invalid duration accepted")
    noisy = "1\n00:00:01,000 --> 00:00:03,000\n" + "x"*45 + "\n\n2\n00:00:02,000 --> 00:00:04,000\nOverlap\n"
    _, warnings = check(noisy)
    assert any("overlaps" in x for x in warnings) and any("characters" in x for x in warnings)
    _, duration_warnings = check("1\n00:00:00,000 --> 00:00:00,300\nHi\n")
    assert any("minimum" in x for x in duration_warnings)
    _, long_warnings = check("1\n00:00:00,000 --> 00:00:08,000\nHi\n")
    assert any("maximum" in x for x in long_warnings)
    print("self-test: ok")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?", type=Path)
    p.add_argument("--max-cps", type=float, default=17.0)
    p.add_argument("--max-line", type=int, default=42)
    p.add_argument("--min-duration", type=float, default=0.833)
    p.add_argument("--max-duration", type=float, default=7.0)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        self_test()
        return 0
    if a.max_cps <= 0 or a.max_line <= 0 or a.min_duration < 0 or a.max_duration <= a.min_duration:
        p.error("limits must be positive; max-duration must exceed min-duration")
    if a.file is None:
        p.error("provide an SRT file or --self-test")
    try:
        errors, warnings = check(a.file.read_text(encoding="utf-8-sig"), a.max_cps, a.max_line, a.min_duration, a.max_duration)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for item in errors:
        print(f"ERROR: {item}")
    for item in warnings:
        print(f"WARN: {item}")
    if errors:
        return 1
    if warnings:
        print(f"{len(warnings)} warning(s); review against playback")
        return 2
    print("SRT structure and configured checks: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())