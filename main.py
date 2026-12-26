#!/usr/bin/env python3
"""Deliver the High Noon on the Rug picture to the grader.

entry.jpg, sitting next to this script, holds the whole scene: a
round robot vacuum in a tiny cowboy hat, sweating, locked in a
wordless western standoff with one furious striped sock in a red
bandana on a living-room rug. The sock's shadow looms over the wall
like a gunslinger and a dust-bunny tumbleweed crosses between them.

Before anything is delivered the picture is inspected: it must be a
complete 1024 by 1024 JPEG no larger than one mebibyte. A picture
that passes is copied, byte for byte, to /output/entry.png, so the
grader receives exactly the image that was entered, every run.
Only the standard library is used and the network is never touched.
"""

import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
DESTINATION = Path("/output/entry.png")
MAX_BYTES = 1_048_576
WANTED = (1024, 1024)


def frame_size(data):
    """Return (width, height) from the JPEG start-of-frame segment."""
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise ValueError("expected a marker at byte %d" % offset)
        marker = data[offset + 1]
        if marker == 0xDA:
            break
        length = struct.unpack(">H", data[offset + 2:offset + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(
                ">HH", data[offset + 5:offset + 9])
            return width, height
        offset += 2 + length
    raise ValueError("no start-of-frame segment found")


def inspect(data):
    """Raise ValueError unless data is the entered picture, whole."""
    if not data:
        raise ValueError("entry.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError("entry.jpg exceeds the one-mebibyte cap")
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg is not a complete JPEG")
    if frame_size(data) != WANTED:
        raise ValueError("entry.jpg is not 1024 by 1024")


def deliver(data):
    """Place the picture at the destination in a single rename.

    Writing to a staging name first means the destination only ever
    holds the complete picture, never a half-written one.
    """
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    staging = DESTINATION.with_suffix(".png.part")
    staging.write_bytes(data)
    staging.replace(DESTINATION)


def main():
    try:
        data = SOURCE.read_bytes()
        inspect(data)
    except (OSError, ValueError) as problem:
        print("refusing to deliver: %s" % problem, file=sys.stderr)
        return 1
    deliver(data)
    print("delivered %d bytes to %s" % (len(data), DESTINATION))
    return 0


if __name__ == "__main__":
    sys.exit(main())
