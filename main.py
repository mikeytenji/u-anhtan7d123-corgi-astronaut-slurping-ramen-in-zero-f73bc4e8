#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

One original square picture: a cheerful corgi in a tiny astronaut
spacesuit floats weightless beside a round porthole window over Earth,
slurping instant ramen with chopsticks while a noodle spiral, a halved
egg, a spoon and a notebook drift around him.

The program ships the artwork as entry.png beside itself (JPEG bytes,
which the gate accepts), validates the JPEG structure and the
1024x1024 dimensions, then copies it byte-for-byte to
/output/entry.png. No network, no re-encoding: the picture the judges
see is the picture that was made.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def fail(message):
    print("entry check failed: " + message, file=sys.stderr)
    raise SystemExit(1)


def jpeg_dimensions(data):
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        fail("entry.png does not start with the JPEG signature")
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            fail("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    fail("no JPEG frame header found")


def main():
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    source = os.path.join(bot_dir, "entry.png")
    if not os.path.isfile(source):
        fail("entry.png not found beside main.py")
    with open(source, "rb") as fh:
        data = fh.read()
    if len(data) >= MAX_BYTES:
        fail("entry.png is %d bytes, at or over the 1 MiB limit" % len(data))
    if data[-2:] != b"\xff\xd9":
        fail("entry.png does not end with the JPEG end marker")
    dims = jpeg_dimensions(data)
    if dims != EXPECTED:
        fail("entry.png is %dx%d, expected 1024x1024" % dims)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(bot_dir, out_dir)
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    with open(target, "rb") as fh:
        if fh.read() != data:
            fail("copied entry.png does not match the source bytes")
    digest = hashlib.sha256(data).hexdigest()[:16]
    print("entry.png %dx%d %d bytes sha256:%s copied to %s (zero-g slurp achieved)"
          % (dims[0], dims[1], len(data), digest, target))


if __name__ == "__main__":
    main()
