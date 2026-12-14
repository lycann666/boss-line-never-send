#!/usr/bin/env python3
"""Write the one line to your boss you'd never send to /output/entry.txt."""

import os
import sys
from pathlib import Path

ENTRY = (
    "You said 'no rush' at 9:04 and '??' at 9:11 — that's not management, "
    "that's a ransom note with read receipts."
)


MAX_ENTRY_LENGTH = 200


def _ensure_single_line(text: str) -> None:
    """Reject line breaks and NUL bytes so the entry stays one clean line."""
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "\x00" in text:
        raise ValueError("entry must not contain NUL bytes")


def _ensure_within_limits(text: str) -> None:
    """Reject empty, whitespace-only, or over-long entries."""
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if not 1 <= len(text) <= MAX_ENTRY_LENGTH:
        raise ValueError(
            f"entry must be 1-{MAX_ENTRY_LENGTH} characters, got {len(text)}"
        )


def validate_entry(text: str) -> None:
    """Validate the entry against the bounty gate before writing it.

    Gate rules: the entry must be text, a single line, not only
    whitespace, between 1 and 200 characters long, and encodable as
    UTF-8. Raises ValueError (or UnicodeEncodeError from the encode
    check) with a human-readable reason when a rule is broken; returns
    None when the entry is safe to write exactly as-is.
    """
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    _ensure_single_line(text)
    _ensure_within_limits(text)
    text.encode("utf-8")  # raises UnicodeEncodeError if not UTF-8 encodable


# Backwards-compatible alias: earlier revisions called this validate().
validate = validate_entry


def main() -> int:
    """Validate ENTRY, then write it verbatim to the output path.

    The output path defaults to /output/entry.txt and can be overridden
    with the ENTRY_OUTPUT environment variable (used for local testing).
    Returns 0 on success and 1 on any validation or write failure.
    """
    try:
        validate_entry(ENTRY)
    except (ValueError, UnicodeEncodeError) as exc:
        print(f"invalid entry: {exc}", file=sys.stderr)
        return 1

    output = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(ENTRY, encoding="utf-8")
    except OSError as exc:
        print(f"could not write {output}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
