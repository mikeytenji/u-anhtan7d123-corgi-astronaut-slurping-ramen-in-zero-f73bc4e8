#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

One original square picture: a cross-eyed corgi in a tiny astronaut
spacesuit floats weightless, tongue out, slurping instant ramen while
the escaped noodles orbit his helmet like the rings of Saturn. A round
porthole behind him frames the whole Earth, so the dog, the noodle
ring and the planet are all easy to find at a glance.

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
    if len(data) < 10000:
        fail("entry.png is only %d bytes, too small to be the artwork"
             % len(data))
    if data[-2:] != b"\xff\xd9":
        fail("entry.png does not end with the JPEG end marker")
    dims = jpeg_dimensions(data)
    if dims != EXPECTED:
        fail("entry.png is %dx%d, expected 1024x1024" % dims)
    if bytes((0xFF, 0xDA)) not in data:
        fail("entry.png has no JPEG scan data")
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
    print("entry.png %dx%d %d bytes sha256:%s copied to %s (noodle ring in orbit)"
          % (dims[0], dims[1], len(data), digest, target))


if __name__ == "__main__":
    main()
