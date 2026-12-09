import os
import re
import sys

ENTRY = "$1,418"
OUT_PATH = "/output/entry.txt"

# A price call must look like $ followed by digits with optional thousands
# separators, and stay short enough to be a single price, not a paragraph.
PRICE_CALL_RE = re.compile(r"^\$\d{1,3}(,\d{3})*(\.\d{1,2})?$")
MAX_ENTRY_LEN = 32


def validate_entry(entry):
    """Check the entry is a well-formed, non-empty price call."""
    if not isinstance(entry, str) or not entry:
        raise ValueError("entry must be a non-empty string")
    if len(entry) > MAX_ENTRY_LEN:
        raise ValueError(f"entry too long: {len(entry)} chars (max {MAX_ENTRY_LEN})")
    if not PRICE_CALL_RE.match(entry):
        raise ValueError(f"entry is not a valid price call: {entry!r}")
    return entry


def write_entry(entry, out_path):
    """Write the entry and verify the file on disk matches exactly."""
    validated = validate_entry(entry)
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    try:
        with open(out_path, "w", encoding="utf-8", newline="") as f:
            f.write(validated)
    except OSError as exc:
        raise RuntimeError(f"failed to write {out_path}: {exc}") from exc
    try:
        with open(out_path, "r", encoding="utf-8", newline="") as f:
            on_disk = f.read()
    except OSError as exc:
        raise RuntimeError(f"failed to read back {out_path}: {exc}") from exc
    if on_disk != validated:
        raise RuntimeError(
            f"output mismatch: file contains {on_disk!r}, expected {validated!r}"
        )
    return out_path


def main():
    try:
        write_entry(ENTRY, OUT_PATH)
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote entry to {OUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
