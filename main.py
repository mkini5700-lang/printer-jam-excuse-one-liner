"""Printer-jam excuse entry for make.fun.

Writes exactly one first-person line (<= 160 characters) to
/output/entry.txt. The line is fixed after an internal blind
tournament (see TOURNAMENT.md); this program only validates and
publishes it, so the judged text can never drift at runtime.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

OUTPUT_PATH = Path("/output/entry.txt")
MAX_CHARS = 160
WRAPPING_QUOTES = {'"', "'", "\u201c", "\u201d", "\u2018", "\u2019"}

# Tournament winner, revised: worst-moment time (8:57), the petty
# provocation (duplex on legal paper), a concrete jam image
# (page 12 folded into an accordion, orange blink), and the
# punchline held to the final words (signature page hostage).
ENTRY = (
    "I jammed at 8:57 because you asked for duplex on legal paper: "
    "I folded page 12 into an accordion, blinked orange, and kept "
    "the signature page hostage."
)


def validate_entry(text: str) -> str:
    """Return ``text`` unchanged, or raise ValueError if it breaks a rule."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not text:
        raise ValueError("entry must not be empty or whitespace only")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"entry must be at most {MAX_CHARS} characters, got {len(text)}"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    if text[0] in WRAPPING_QUOTES and text[-1] in WRAPPING_QUOTES:
        raise ValueError("entry must not be wrapped in quotation marks")
    # First-person printer voice is a judging gate, so guard it too:
    # the excuse must speak as the machine, not about it.
    if not (text.startswith("I ") or " I " in text):
        raise ValueError("entry must be in the printer's first-person voice")
    return text


def write_entry(text: str, path: Path = OUTPUT_PATH) -> Path:
    """Write the validated line plus one trailing newline, mode 0644."""
    line = validate_entry(text)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write via a same-directory temp file, then replace, so a
    # half-written entry.txt is never visible to the scorer.
    tmp_path = path.with_name(path.name + ".tmp")
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, path)
    os.chmod(path, 0o644)
    return path


def main() -> int:
    try:
        written = write_entry(ENTRY)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(ENTRY)} characters to {written}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
