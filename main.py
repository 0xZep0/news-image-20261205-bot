#!/usr/bin/env python3
"""news-image-20261205 entry shipper (Python standard library only).

Copies the committed entry.png beside this file to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), exactly as the
kit starter does, and names on stderr any gate limit the picture is past
(max 1048576 bytes, max 1024x1024, PNG or JPEG by magic bytes).
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_W = 1024
MAX_H = 1024


def picture_size(head):
    """(width, height) from a PNG IHDR or JPEG frame header, else None."""
    if (len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n"
            and head[12:16] == b"IHDR"):
        return struct.unpack(">II", head[16:24])
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        m = head[at + 1]
        if m == 0xFF:
            at += 1
        elif m == 0x01 or 0xD0 <= m <= 0xD8:
            at += 2
        elif 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", head[at + 5:at + 9])
            return (w, h)
        elif m in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    with open(src, "rb") as fh:
        head = fh.read(4 * 1024 * 1024)
    nbytes = os.path.getsize(src)
    size = picture_size(head)
    found = []
    if nbytes > MAX_BYTES:
        found.append(f"picture cap: entry.png is {nbytes:,} bytes (max {MAX_BYTES:,})")
    if size is None:
        found.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read")
    elif size[0] > MAX_W or size[1] > MAX_H:
        found.append(f"picture cap: entry.png is {size[0]}x{size[1]} pixels (max {MAX_W}x{MAX_H})")
    elif size[0] < 1 or size[1] < 1:
        found.append(f"picture cap: entry.png is {size[0]}x{size[1]} pixels (min 1x1)")
    if found:
        facts = f"{nbytes:,} bytes" if size is None else f"{nbytes:,} bytes, {size[0]}x{size[1]} pixels"
        print(f"main.py: copied entry.png ({facts}), but the gate refuses it "
              f"({len(found)} reason{'s' if len(found) != 1 else ''}):", file=sys.stderr)
        for line in found:
            print(f"  {line}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
