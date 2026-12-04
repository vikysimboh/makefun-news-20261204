#!/usr/bin/env python3
"""Entry program for the 4 December 2026 news image.

Copies the front page built by build_image.py into the grader's output
directory. Standard library only; no network; deterministic.
"""
import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    digest = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    print("copied entry.png sha256=%s" % digest)


if __name__ == "__main__":
    main()
