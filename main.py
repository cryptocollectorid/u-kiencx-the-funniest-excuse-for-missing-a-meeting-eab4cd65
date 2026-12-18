#!/usr/bin/env python3
"""Write one excuse for missing a meeting to the harness output file.

The whole entry is a single English sentence: the kind of thing an
employee could actually say to a boss after genuinely forgetting an
important meeting. It is checked against the competition limits
(at most 20 words, at most 150 characters, exactly one sentence)
before anything is written, and the file is read back afterwards to
prove the bytes on disk match the sentence exactly.
"""

import os
import sys
from pathlib import Path

EXCUSE = (
    "Sorry, my brain treated the meeting reminder like a cookie banner "
    "and clicked 'accept' without reading anything."
)

MAX_WORDS = 20
MAX_CHARS = 150
DEFAULT_OUTPUT = "/output/entry.txt"


def check(sentence):
    """Return a list of problems with the sentence (empty means fine)."""
    problems = []
    if not sentence.strip():
        problems.append("sentence is empty or only whitespace")
    if len(sentence) > MAX_CHARS:
        problems.append(f"{len(sentence)} characters exceeds {MAX_CHARS}")
    words = sentence.split()
    if len(words) > MAX_WORDS:
        problems.append(f"{len(words)} words exceeds {MAX_WORDS}")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in sentence):
        problems.append("sentence contains a newline or control character")
    # One sentence: a single terminal punctuation mark, at the very end,
    # and no other sentence-ending punctuation anywhere before it.
    if not sentence.endswith((".", "!", "?")):
        problems.append("sentence does not end with terminal punctuation")
    elif any(ch in sentence[:-1] for ch in ".!?"):
        problems.append("sentence contains more than one sentence")
    return problems


def main():
    problems = check(EXCUSE)
    if problems:
        for problem in problems:
            print(f"invalid excuse: {problem}", file=sys.stderr)
        return 1

    # ENTRY_OUTPUT_PATH exists only so the program can be smoke-tested
    # locally; the harness run uses the default path.
    output = Path(os.environ.get("ENTRY_OUTPUT_PATH", DEFAULT_OUTPUT))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(EXCUSE, encoding="utf-8")

    written = output.read_text(encoding="utf-8")
    if written != EXCUSE:
        print("read-back mismatch: file content differs", file=sys.stderr)
        return 1

    print(f"wrote {len(EXCUSE)} characters, {len(EXCUSE.split())} words")
    print(f"output: {output}")
    print(EXCUSE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
