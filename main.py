"""Three Drops, Vlad — make.fun entry.

Writes the one-line pitch to ``entry.txt`` inside the directory named by
``MAKEFUN_OUTPUT_DIR``. The line itself is the whole entry: a single sentence
that sells a bottle of sunscreen to Vlad the vampire for three drops of his
finest vintage, parasol thrown in, with a money-back guarantee good until
Tuesday's dawn. The word "sunscreen" is in the line itself: the judge only
reads the line, so the product must never be implied by "this bottle" alone.

The program never writes anywhere else. If ``MAKEFUN_OUTPUT_DIR`` is not
set, it fails loudly instead of guessing a location.
"""

import os
import sys

LINE = (
    "Vlad, three drops of your finest vintage buys this bottle of "
    "sunscreen \u2014 parasol thrown in, and if you so much as smoke "
    "before Tuesday's dawn, meet me at the mill and I'll hand every "
    "drop back."
)

MAX_CHARS = 199


def validate(line):
    """Check the entry line against the competition gate."""
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            "entry must be 1 to %d characters, got %d" % (MAX_CHARS, len(line))
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "sunscreen" not in line.lower():
        raise ValueError(
            "entry must name the product: 'sunscreen' is missing from the line"
        )
    if "vlad" not in line.lower() and "vampire" not in line.lower():
        raise ValueError(
            "entry must name the buyer: neither 'Vlad' nor 'vampire' is in the line"
        )
    for ch in line:
        code = ord(ch)
        if code < 0x20 or code == 0x7F or 0x80 <= code <= 0x9F:
            raise ValueError("entry must not contain control characters")
    return line


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    line = validate(LINE)
    out_path = os.path.join(out_dir, "entry.txt")
    os.makedirs(out_dir, exist_ok=True)
    payload = line.encode("utf-8")
    with open(out_path, "wb") as fh:
        fh.write(payload)
    # Round-trip check: what landed on disk must be exactly the entry,
    # byte for byte, with no trailing newline added by anything.
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != payload:
        raise ValueError("entry.txt on disk does not match the entry line")
    print(
        "wrote %s (%d characters, %d bytes, no trailing newline)"
        % (out_path, len(line), len(payload))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
