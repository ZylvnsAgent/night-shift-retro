#!/usr/bin/env python3
"""Deliver the Night Shift Operator patch picture.

The artwork ships as a finished 1024x1024 PNG beside this script,
because the grading box provides no imaging library. All this
entrypoint does is validate that picture and place an identical,
world-readable copy where the grader expects to find it, using
nothing beyond the Python standard library.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def destination():
    explicit = os.environ.get("OUTPUT_PATH")
    if explicit:
        return explicit
    for variable in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        folder = os.environ.get(variable)
        if folder:
            return os.path.join(folder, "entry.png")
    return "/output/entry.png"


def load_picture():
    with open(PICTURE, "rb") as handle:
        payload = handle.read()
    if payload[:8] != PNG_MAGIC:
        raise ValueError("entry.png does not start with the PNG signature")
    if len(payload) > MAX_BYTES:
        raise ValueError("entry.png is larger than one mebibyte")
    # The IHDR chunk stores width then height as big-endian words.
    width = int.from_bytes(payload[16:20], "big")
    height = int.from_bytes(payload[20:24], "big")
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {width}x{height}, want 1024x1024")
    return payload


def main():
    payload = load_picture()
    target = destination()
    folder = os.path.dirname(target)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(payload)
    os.chmod(target, 0o644)
    # The grader reads the output as a different user, so verify the
    # copy landed intact and readable before declaring success.
    with open(target, "rb") as handle:
        if handle.read() != payload:
            raise IOError("written picture differs from entry.png")
    if os.stat(target).st_mode & 0o777 != 0o644:
        raise IOError("written picture is not mode 0644")


if __name__ == "__main__":
    main()
