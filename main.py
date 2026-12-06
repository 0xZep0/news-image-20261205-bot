#!/usr/bin/env python3
"""news-image-20261205 v2 shipper (Python standard library only).

Copies the committed entry.png beside this file into $MAKEFUN_OUTPUT_DIR
(default /output), creating the directory if needed, then reports the
picture's size and dimensions on stderr. Always exits 0 on a successful
copy; the image itself is rendered at build time by render.py.
"""
import os
import shutil
import struct
import sys


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) == 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = png_size(src)
    dims = f"{size[0]}x{size[1]}" if size else "unknown size"
    print(f"main.py: shipped entry.png ({os.path.getsize(src):,} bytes, {dims}) -> {dst}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
