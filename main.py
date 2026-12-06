#!/usr/bin/env python3
"""news-image-20261206 entry: copy the poster to /output/entry.png.

The image (entry.png beside this file) sums up the world news of Sunday
6 December 2026: Gaza, Reko Diq, the Strait of Hormuz, the first US
military firing-squad execution since 1961, Bitcoin's slide, and Schumer's
retirement. It was drawn with PIL by draw_poster.py in this repository.

The program runs with no network, so it only copies the shipped image.
Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def png_size(path):
    """(width, height) of a PNG from its IHDR chunk, or None."""
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def check_limits(path):
    """Gate-limit complaints for the picture, as plain lines (empty = OK)."""
    size = os.path.getsize(path)
    dims = png_size(path)
    found = []
    if size > MAX_BYTES:
        found.append(f"picture cap: entry.png is {size:,} bytes "
                     f"(max {MAX_BYTES:,})")
    if dims is None:
        found.append("picture: entry.png is not a PNG whose size can be "
                     "read (by its first bytes, whatever its name says)")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
                     f"(max {MAX_WIDTH}x{MAX_HEIGHT})")
    elif dims[0] < 1 or dims[1] < 1:
        found.append(f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
                     "(min 1x1)")
    return found


def sha256_file(path):
    """SHA-256 of a file, read in chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)

    # The grader runs the program twice and both runs must write the same
    # bytes, so confirm the copy is byte-identical to the shipped image.
    if sha256_file(SRC) != sha256_file(dst):
        print("main.py: copy mismatch: /output/entry.png differs from "
              "entry.png", file=sys.stderr)
        return 1

    complaints = check_limits(dst)
    if complaints:
        print(f"main.py: copied entry.png, but the gate refuses it "
              f"({len(complaints)} reason{'s' if len(complaints) != 1 else ''}):",
              file=sys.stderr)
        for line in complaints:
            print(f"  {line}", file=sys.stderr)
        return 1
    dims = png_size(dst)
    print(f"main.py: wrote {dst} "
          f"({os.path.getsize(dst):,} bytes, {dims[0]}x{dims[1]} pixels)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
