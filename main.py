"""A corgi astronaut slurping ramen where gravity has given up.

The picture this program ships shows a round-cheeked corgi sealed
inside a clear bubble helmet, eyes crossed in delight and tongue
sticking out toward a floating cup of ramen. A single long noodle
has escaped the chopsticks and looped right around the helmet,
tilted like the ring of Saturn, while droplets and loose strands
drift nearby. Behind the dog, a round porthole frames the whole
Earth hanging in the dark, which makes the snack break feel both
tiny and enormous at the same time.

The job here is deliberately small and strict. The finished artwork
already sits next to this file as entry.png (JPEG bytes wearing a
png name, as the bounty gate expects). This program checks that
the file is a sane, complete, square JPEG of exactly the required
size, then copies it unchanged into the output directory so the
judge sees precisely the bytes that were approved. Nothing is
resized, recompressed, fetched, or invented along the way.
"""

import hashlib
import os
import sys
from pathlib import Path

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
MIN_BYTES = 1024

SOI = bytes([255, 216])
EOI = bytes([255, 217])
START_OF_SCAN = 0xDA
FRAME_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}
STANDALONE_MARKERS = {0x01, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7}


class ArtworkProblem(Exception):
    """Raised when the artwork fails one of the gate checks."""


def locate_artwork():
    override = os.environ.get("MAKEFUN_BOT_DIR")
    base = Path(override) if override else Path(__file__).resolve().parent
    return base / "entry.png"


def read_artwork(path):
    if not path.is_file():
        raise ArtworkProblem("artwork is missing: " + str(path))
    data = path.read_bytes()
    if len(data) <= MIN_BYTES:
        raise ArtworkProblem("artwork is suspiciously small: " + str(len(data)) + " bytes")
    if len(data) >= MAX_BYTES:
        raise ArtworkProblem("artwork is not under 1 MiB: " + str(len(data)) + " bytes")
    return data


def check_bookends(data):
    if data[:2] != SOI:
        raise ArtworkProblem("artwork does not start with the JPEG SOI marker")
    if data[-2:] != EOI:
        raise ArtworkProblem("artwork does not end with the JPEG EOI marker")


def scan_segments(data):
    """Walk the JPEG marker segments and report frame size plus scan presence."""
    width = None
    height = None
    saw_scan = False
    pos = 2
    total = len(data)
    while pos < total - 1:
        if data[pos] != 255:
            raise ArtworkProblem("lost marker sync at byte " + str(pos))
        marker = data[pos + 1]
        while marker == 255 and pos < total - 2:
            pos += 1
            marker = data[pos + 1]
        if marker == 0xD9:
            break
        if marker in STANDALONE_MARKERS:
            pos += 2
            continue
        if pos + 4 > total:
            raise ArtworkProblem("truncated segment header at byte " + str(pos))
        segment_length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if segment_length < 2 or pos + 2 + segment_length > total:
            raise ArtworkProblem("bad segment length at byte " + str(pos))
        payload = data[pos + 4:pos + 2 + segment_length]
        if marker in FRAME_MARKERS:
            if len(payload) < 5:
                raise ArtworkProblem("frame header is too short to hold dimensions")
            height = int.from_bytes(payload[1:3], "big")
            width = int.from_bytes(payload[3:5], "big")
        if marker == START_OF_SCAN:
            saw_scan = True
            if len(payload) < 1:
                raise ArtworkProblem("scan header carries no components")
            break
        pos += 2 + segment_length
    return width, height, saw_scan


def validate(data):
    check_bookends(data)
    width, height, saw_scan = scan_segments(data)
    if width is None or height is None:
        raise ArtworkProblem("no JPEG frame header was found")
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        found = str(width) + "x" + str(height)
        raise ArtworkProblem("frame must be 1024x1024, found " + found)
    if not saw_scan:
        raise ArtworkProblem("no JPEG scan data was found")
    return width, height


def output_path():
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    folder = Path(override) if override else Path("/output")
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def main():
    source = locate_artwork()
    try:
        data = read_artwork(source)
        width, height = validate(data)
        destination = output_path()
        destination.write_bytes(data)
        delivered = destination.read_bytes()
        if delivered != data:
            raise ArtworkProblem("delivered copy differs from the approved artwork")
    except ArtworkProblem as problem:
        print("entry.png rejected: " + str(problem), file=sys.stderr)
        return 1
    except OSError as error:
        print("entry.png could not be delivered: " + str(error), file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    summary = (
        "entry.png "
        + str(width) + "x" + str(height)
        + " " + str(len(data)) + " bytes"
        + " sha256 " + digest[:16]
    )
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
