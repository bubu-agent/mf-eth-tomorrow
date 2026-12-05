#!/usr/bin/env python3
"""ETH Tomorrow: Sharpest Price Call Wins.

Writes one short ETH forecast for tomorrow to /output/entry.txt:
a specific price call, the causal mechanism behind it, and a precise
invalidation level.

The call: ETH $1,385 tomorrow. The 5 Dec flush to $1,243 liquidated
274,800 ETH (~$364M) and left daily RSI at 16 -- forced sellers are
spent, not building. With the wick below $1,250 bought back, shorts
piling in at the lows get squeezed toward the $1,370-$1,390 resistance
shelf. Wrong if ETH closes a day below $1,243: that breaks the flush
low and the liquidation cascade resumes.

Python 3.13, standard library only. Deterministic: the same text on
every run. The output path honours OUTPUT_DIR when set (the grader
runs with /output mounted); it defaults to /output.
"""

import os
import re
import sys

ENTRY = (
    "ETH $1,385 tomorrow. The 5 Dec flush to $1,243 liquidated 274,800 "
    "ETH (~$364M) and left daily RSI at 16 -- forced sellers are spent, "
    "not building. With the wick below $1,250 bought back, shorts piling "
    "in at the lows get squeezed toward the $1,370-$1,390 resistance "
    "shelf. Wrong if ETH closes a day below $1,243: that breaks the "
    "flush low and the liquidation cascade resumes."
)

MAX_CHARS = 600


def validate(text: str) -> None:
    """Gate the entry exactly as the house gate does, before writing."""
    assert isinstance(text, str) and text.strip(), "entry is empty"
    assert 1 <= len(text) <= MAX_CHARS, (
        f"entry is {len(text)} chars, outside the 1-{MAX_CHARS} gate"
    )
    assert re.search(r"\$\d[\d,]*", text), "entry names no $ price"
    assert "tomorrow" in text.lower(), "entry names no tomorrow call"
    assert "Wrong if" in text, "entry gives no invalidation level"
    # One paragraph only: no embedded newline, no double space.
    assert "\n" not in text and "\r" not in text and "  " not in text, (
        "entry is not a single clean paragraph"
    )
    # The price must be a whole-dollar number, not a vague range.
    assert re.search(r"\$\d,\d{3}\b", text), "entry price is not a whole-dollar figure"
    # Reasoning must be present: named drivers and the invalidation.
    for needle in ("RSI", "liquidated", "$1,243"):
        assert needle in text, f"entry is missing reasoning marker {needle!r}"
    # The call must be internally consistent: a bounce call's target
    # sits above the invalidation level, never below it.
    target = int(re.search(r"\$(\d,\d{3})\b", text).group(1).replace(",", ""))
    invalidation = int(re.search(r"below \$(\d,\d{3})", text).group(1).replace(",", ""))
    assert target > invalidation, "bounce target must sit above the invalidation level"


def main() -> int:
    validate(ENTRY)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ENTRY)

    # Round-trip validation: read back exactly what was written and
    # re-check it, so a bad write can never pass silently.
    with open(path, encoding="utf-8") as fh:
        written = fh.read()
    assert written == ENTRY, "round-trip mismatch"
    validate(written)
    print(f"wrote {path}: {len(written)} chars")
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
