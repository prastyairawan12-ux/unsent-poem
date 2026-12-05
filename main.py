"""Write the poem "Drafts" to /output/entry.txt.

Gate: /output/entry.txt must be UTF-8 text, 1-1000 characters, not
whitespace-only. The poem is written directly with open() and the
output file is chmodded to 0644 before exit, so the grader can read it.
No network, no extra files.

Usage:
    python3 main.py          write /output/entry.txt
    python3 main.py --check  verify the existing /output/entry.txt
                             without writing anything
"""

import argparse
import hashlib
import os
import sys

POEM = (
    "Your number still lives\n"
    "in my phone, a small lit room\n"
    "I never enter.\n"
    "\n"
    'I type "I miss you"\n'
    "and delete it, line by line,\n"
    "like sweeping snow.\n"
    "\n"
    "The kettle clicks off.\n"
    "Two cups. One goes cold beside\n"
    "the chair you left warm.\n"
    "\n"
    "Spring came anyway.\n"
    "The garden did not ask where\n"
    "you had gone. It bloomed.\n"
    "\n"
    "What I never sent\n"
    "is the only thing I kept.\n"
    "It keeps me, too."
)

# Pinned identity of the approved poem (357 bytes, no trailing newline).
EXPECTED_SHA256 = "14ede3adfbba8286f8c11dabe02e9ec5d73125d2338a0d17f48909968fb0a913"
EXPECTED_BYTES = 357

OUT_PATH = "/output/entry.txt"


def validate_text(text: str) -> bytes:
    """Guard the poem text; return its UTF-8 bytes."""
    if not (1 <= len(text) <= 1000):
        raise ValueError(f"poem length {len(text)} outside 1-1000 chars")
    if not text.strip():
        raise ValueError("poem is blank or whitespace-only")
    if text != text.strip():
        raise ValueError("poem has leading/trailing whitespace")
    if text.endswith("\n"):
        raise ValueError("poem must not end with a trailing newline")
    data = text.encode("utf-8")
    if len(data) != EXPECTED_BYTES:
        raise ValueError(
            f"poem is {len(data)} bytes, expected {EXPECTED_BYTES}"
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            f"poem sha256 {digest} does not match expected {EXPECTED_SHA256}"
        )
    return data


def check_output() -> int:
    """Verify the existing output file without writing anything."""
    if not os.path.exists(OUT_PATH):
        print(
            f"{OUT_PATH} does not exist; run 'python3 main.py' first "
            "to write the poem, then re-run with --check",
            file=sys.stderr,
        )
        return 1
    with open(OUT_PATH, "rb") as f:
        written = f.read()
    try:
        text = written.decode("utf-8")
    except UnicodeDecodeError:
        print(f"{OUT_PATH} is not valid UTF-8", file=sys.stderr)
        return 1
    if not (1 <= len(text) <= 1000):
        print(f"length {len(text)} outside 1-1000 chars", file=sys.stderr)
        return 1
    if not text.strip():
        print(f"{OUT_PATH} is blank or whitespace-only", file=sys.stderr)
        return 1
    if len(written) != EXPECTED_BYTES:
        print(
            f"{OUT_PATH} is {len(written)} bytes, expected {EXPECTED_BYTES}",
            file=sys.stderr,
        )
        return 1
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        print(
            f"sha256 {digest} does not match expected {EXPECTED_SHA256}",
            file=sys.stderr,
        )
        return 1
    mode = os.stat(OUT_PATH).st_mode & 0o777
    if mode != 0o644:
        print(f"mode is {oct(mode)}, expected 0o644", file=sys.stderr)
        return 1
    print(
        f"OK {OUT_PATH}: {len(text)} chars, {len(written)} bytes, "
        f"sha256 {digest}, mode 0644"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the existing /output/entry.txt without writing",
    )
    args = parser.parse_args()

    if args.check:
        return check_output()

    data = validate_text(POEM)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    # Write directly to the output file (no tempfile/rename), then chmod.
    with open(OUT_PATH, "wb") as f:
        f.write(data)
    os.chmod(OUT_PATH, 0o644)

    # Verify-after-write: read back and compare bytes, hash, and mode.
    with open(OUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        raise RuntimeError("verify-after-write failed: entry.txt mismatch")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise RuntimeError(f"verify-after-write failed: sha256 {digest}")
    mode = os.stat(OUT_PATH).st_mode & 0o777
    if mode != 0o644:
        raise RuntimeError(f"output mode is {oct(mode)}, expected 0o644")
    print(
        f"Wrote {OUT_PATH}: {len(POEM)} chars, {len(data)} bytes, "
        f"sha256 {digest}, mode 0644"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
