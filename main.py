#!/usr/bin/env python3
"""news-image-20261205 v3 shipper.

The graded artifact is the committed entry.png (rendered at build time by
render.py). This stdlib-only program copies it into MAKEFUN_OUTPUT_DIR and
exits 0. No Pillow, no fonts, no network: safe under `python3 -P -s`.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or here
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
