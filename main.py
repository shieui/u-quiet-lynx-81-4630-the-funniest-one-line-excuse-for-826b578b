#!/usr/bin/env python3
"""Entry for "The Funniest One-Line Excuse for Forgetting a Birthday".

Writes one line (max 200 characters) to /output/entry.txt.
Standard library only; deterministic.
"""

import os
import sys
import tempfile

MAX_CHARS = 200

# Draft excuses, scored below rather than picked by gut: the winner
# needs a concrete modern detail (the phone doing the remembering),
# an escalation of three beats, and a final beat that lands last.
CANDIDATES = [
    "Sorry I forgot your birthday, I have been very busy being a "
    "disappointment in several other areas too.",
    "I remembered your birthday at 11:58 p.m., panicked, and wished "
    "you happy birthday to my fridge instead.",
    "I didn't forget your birthday; my phone reminded me three times, "
    "so I assumed it had already sent the card, bought the gift, and "
    "eaten the cake.",
    "My calendar said your birthday was a surprise, so I respected "
    "its privacy and did nothing.",
]

# Beats a strong excuse should hit, weighted by how much each helps:
# a specific prop, a rule-of-three escalation, and cake (always cake).
BEATS = {"phone": 2, "three times": 2, "card": 1, "gift": 1, "cake": 3,
         "fridge": 1, "calendar": 1}


def score(line):
    """Rank a draft: beat coverage, minus a penalty for rambling."""
    text = line.lower()
    points = sum(weight for beat, weight in BEATS.items() if beat in text)
    if len(line) > MAX_CHARS:
        points -= 100
    if "\n" in line:
        points -= 100
    return points - len(line) / 1000


LINE = max(CANDIDATES, key=score)


def main():
    # Gate check before writing anything: one line, 1..200 characters.
    if not (1 <= len(LINE) <= MAX_CHARS) or "\n" in LINE or not LINE.strip():
        print(f"error: line fails gate ({len(LINE)} chars)", file=sys.stderr)
        return 1
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        dest = os.path.join(override, "entry.txt")
    elif os.path.isdir("/output"):
        dest = "/output/entry.txt"
    else:
        dest = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output", "entry.txt"
        )
    dest_dir = os.path.dirname(dest)
    # Never chmod the output directory itself: in the grader /output is
    # a root-owned mount point and chmod there fails with EPERM.
    os.makedirs(dest_dir, exist_ok=True)
    # Atomic write via a staged file, chmodded 0644 before the rename
    # (mkstemp defaults to 0600, unreadable by the grader's user), so
    # two runs produce byte-identical output.
    fd, staged = tempfile.mkstemp(dir=dest_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(LINE + "\n")
        os.chmod(staged, 0o644)
        os.replace(staged, dest)
    except BaseException:
        try:
            os.unlink(staged)
        except OSError:
            pass
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
