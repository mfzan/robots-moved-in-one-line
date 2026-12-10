#!/usr/bin/env python3
"""Write one single-line joke about robots taking over everyday life.

The joke is a fixed string: the program is deterministic, so every run
produces byte-identical output. It writes the line to /output/entry.txt
and leaves the file world-readable (mode 0644) so the grader, running as
another user, can collect it.
"""

import os
import sys

JOKE = (
    "My toaster got its life-coach certification and now charges me "
    "$40 a session to explain why my bread keeps underachieving."
)

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def main() -> int:
    # A plain, tight one-liner: exactly one line, no trailing newline.
    line = JOKE.strip()
    if not line or "\n" in line or "\r" in line:
        print("error: joke must be exactly one non-empty line", file=sys.stderr)
        return 1
    if not 1 <= len(line) <= 240:
        print(f"error: joke is {len(line)} chars, must be 1-240", file=sys.stderr)
        return 1

    os.umask(0o022)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    data = line.encode("utf-8")
    # Atomic write: temp file in the same directory, then rename, so a
    # reader never sees a half-written joke. The temp file starts 0600
    # under mkstemp-style creation, so chmod the final file to 0644.
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)
    os.chmod(OUTPUT_PATH, 0o644)

    # Read the file back and confirm what landed on disk is exactly the
    # joke we meant to write; fail loudly instead of exiting 0 on a
    # truncated or corrupted write.
    with open(OUTPUT_PATH, "rb") as handle:
        if handle.read() != data:
            print("error: written file does not match the joke", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
