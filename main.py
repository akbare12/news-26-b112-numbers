#!/usr/bin/env python3
"""Entry program for news-image-20261126 (news-26-b112-numbers).

Copies the pre-rendered image entry.png from this repository into the
grader's output directory. Standard library only: the grader runs with
no network and nothing installed, so this file must not import PIL,
numpy or any third-party package.

The image itself is rendered at build time by gen.py (Pillow), which
is committed in this repository alongside the PNG it produces. This
program only moves bytes: it reads entry.png next to this file and
writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default: ./out/entry.png).

Deterministic by construction: the same input bytes are copied to the
same output path on every run, so the grader's two runs agree.
Exit code 0 means the copy succeeded; 1 means entry.png is missing.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        print("entry.png not found next to main.py: %s" % src,
              file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
