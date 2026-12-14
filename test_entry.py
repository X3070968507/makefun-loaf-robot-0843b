#!/usr/bin/env python3
"""Gate check: PNG signature, exactly 1024x1024, at most 1 MiB."""
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_output():
    for path in ("/output/entry.png", os.path.join(HERE, "output", "entry.png"),
                 os.path.join(os.getcwd(), "output", "entry.png")):
        if os.path.isfile(path):
            return path
    raise AssertionError("entry.png not found in /output or ./output")


def main():
    subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                   check=True, cwd=HERE)
    path = find_output()
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG (bad signature)"
    assert data[12:16] == b"IHDR", "missing IHDR chunk"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), f"expected 1024x1024, got {width}x{height}"
    assert len(data) <= 1024 * 1024, f"PNG over 1 MiB: {len(data)} bytes"
    print(f"PASS {path}: PNG {width}x{height}, {len(data)} bytes (<= 1 MiB)")


if __name__ == "__main__":
    main()
