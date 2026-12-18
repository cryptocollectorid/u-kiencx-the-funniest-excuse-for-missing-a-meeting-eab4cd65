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
MAX_WORD_LEN = 24
DEFAULT_OUTPUT = "/output/entry.txt"
QUOTE_PAIRS = (("'", "'"), ('"', '"'), ("(", ")"), ("[", "]"))


def _unbalanced_quotes(sentence):
    """Return quote/bracket characters whose counts do not balance."""
    unbalanced = []
    for opening, closing in QUOTE_PAIRS:
        if opening == closing:
            # Symmetric quotes ('accept', "accept") must come in pairs;
            # an odd count means one was opened and never closed.
            if sentence.count(opening) % 2:
                unbalanced.append(opening)
        elif sentence.count(opening) != sentence.count(closing):
            unbalanced.append(f"{opening}{closing}")
    return unbalanced


def check(sentence):
    """Return a list of problems with the sentence (empty means fine).

    Every competition limit is checked explicitly and separately, so a
    failure message names the exact rule that was broken instead of
    leaving a rejected entry to guesswork.
    """
    problems = []
    if not sentence.strip():
        problems.append("sentence is empty or only whitespace")
        return problems
    if sentence != sentence.strip():
        problems.append("sentence has leading or trailing whitespace")
    if "  " in sentence:
        problems.append("sentence contains a double space")
    if len(sentence) > MAX_CHARS:
        problems.append(f"{len(sentence)} characters exceeds {MAX_CHARS}")
    words = sentence.split()
    if len(words) > MAX_WORDS:
        problems.append(f"{len(words)} words exceeds {MAX_WORDS}")
    # Per-word sanity, spelled out word by word: a single absurdly long
    # token (or a word repeated back to back) reads as a typo, not wit.
    for word in words:
        bare = word.strip(".,!?;:'\"()[]")
        if len(bare) > MAX_WORD_LEN:
            problems.append(f"word {bare!r} exceeds {MAX_WORD_LEN} characters")
        if len(bare) > 1 and bare.isupper():
            problems.append(f"word {bare!r} is shouted in all caps")
    for previous, current in zip(words, words[1:]):
        if previous.strip(".,!?;:").lower() == current.strip(".,!?;:").lower():
            problems.append(f"word {current!r} is repeated back to back")
    if not sentence[0].isupper():
        problems.append("sentence does not start with a capital letter")
    unbalanced = _unbalanced_quotes(sentence)
    if unbalanced:
        problems.append(f"unbalanced quote/bracket characters: {unbalanced}")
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
    # locally; the harness run uses the default path. An empty override
    # is a configuration mistake, not a request for the current directory.
    raw_output = os.environ.get("ENTRY_OUTPUT_PATH", DEFAULT_OUTPUT)
    if not raw_output.strip():
        print("ENTRY_OUTPUT_PATH is set but empty", file=sys.stderr)
        return 1
    output = Path(raw_output)
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(EXCUSE, encoding="utf-8")
        written = output.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"could not write {output}: {exc}", file=sys.stderr)
        return 1

    # Read-back verify both the text and its exact byte length, so a
    # truncated write or a stray trailing newline cannot slip through.
    if written != EXCUSE or len(written.encode("utf-8")) != len(
        EXCUSE.encode("utf-8")
    ):
        print("read-back mismatch: file content differs", file=sys.stderr)
        return 1

    print(f"wrote {len(EXCUSE)} characters, {len(EXCUSE.split())} words")
    print(f"output: {output}")
    print(EXCUSE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
