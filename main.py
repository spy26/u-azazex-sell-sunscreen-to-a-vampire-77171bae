"""Sell sunscreen to a vampire, in one line.

This program writes a single entry line to ``entry.txt`` inside the
directory given by the ``MAKEFUN_OUTPUT_DIR`` environment variable.

The line sells a bottle of sunscreen to Vlad the vampire: three drops
of his finest vintage pay for it, a parasol is thrown in, and the sale
comes with a guarantee that runs until Tuesday's dawn. The word
"sunscreen" has to be in the line itself, because the judge only ever
reads that one line -- nothing in this file, or anywhere else, is what
gets scored.

The program writes nowhere else. It fails hard (exit code 1) when
``MAKEFUN_OUTPUT_DIR`` is not set, and it refuses to write a line that
does not pass :func:`validate`.
"""

import os
import sys

LINE = (
    "Vlad, three drops of your finest vintage buys this bottle of sunscreen — "
    "parasol thrown in, and if you so much as smoke before Tuesday's dawn, "
    "meet me at the mill and I'll hand every drop back."
)

MAX_CHARS = 199
EXPECTED_CHARS = 193

# Anatomy of the pitch: buyer named (Vlad) + price in vampire currency
# (three drops of his finest vintage) + bonus thrown in (a parasol) +
# a deadline guarantee (smoke before Tuesday's dawn, meet at the mill,
# every drop handed back). Selling the transaction, not the product.


def validate(line):
    """Check one entry line and return it unchanged when it passes.

    Rejects lines that are empty or longer than ``MAX_CHARS`` characters,
    lines spanning more than one line, lines with leading or trailing
    whitespace, lines missing the word "sunscreen", lines that name
    neither Vlad nor a vampire, and lines containing control characters.
    """
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            "line must be 1-%d characters, got %d" % (MAX_CHARS, len(line))
        )
    if len(line) != EXPECTED_CHARS:
        raise ValueError(
            "line must be exactly %d characters, got %d"
            % (EXPECTED_CHARS, len(line))
        )
    if "\n" in line or "\r" in line:
        raise ValueError("line must not contain a newline or carriage return")
    if line != line.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if "sunscreen" not in line.lower():
        raise ValueError('line must contain the word "sunscreen"')
    lowered = line.lower()
    if "vlad" not in lowered and "vampire" not in lowered:
        raise ValueError('line must mention "Vlad" or a "vampire"')
    for char in line:
        code = ord(char)
        if code < 0x20 or code == 0x7F or 0x80 <= code <= 0x9F:
            raise ValueError("line must not contain control characters")
    return line


def main():
    """Write the validated entry line to ``$MAKEFUN_OUTPUT_DIR/entry.txt``."""
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    line = validate(LINE)
    payload = line.encode("utf-8")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "wb") as handle:
        handle.write(payload)
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != payload:
        raise RuntimeError("round-trip check failed: bytes on disk differ")
    print(
        "wrote %s (%d characters, %d bytes, no trailing newline)"
        % (path, len(line), len(payload))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
