#!/usr/bin/env python3
"""Noodle Orbit: one picture for the make.fun corgi competition.

The entry image is a flat risograph-style poster of a corgi
astronaut on an outdoor spacewalk, eyes closed in bliss, slurping
one very long ramen noodle. In zero gravity the noodle has looped
all the way around the corgi into a tilted orbit ring, with the
egg, narutomaki, chili and spring-onion toppings travelling along
it like little moons, while the open ramen bowl drifts nearby.
This program validates that picture against the competition gate
and writes it to the output directory.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1_048_576  # 1 MiB gate cap
EXPECTED = (1024, 1024)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from the PNG IHDR chunk."""
    if len(data) < 24 or not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk first")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate(path: Path) -> list[str]:
    """Return every way the picture would fail the sealed gate."""
    problems = []
    if not path.is_file():
        return [f"missing picture: {path}"]
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        problems.append(f"{len(data)} bytes is over the 1 MiB cap")
    try:
        width, height = png_dimensions(data)
    except ValueError as exc:
        problems.append(str(exc))
    else:
        if (width, height) != EXPECTED:
            problems.append(
                f"{width}x{height} is not the required 1024x1024"
            )
    return problems


def output_dir() -> Path:
    """Where the grader expects entry.png to land."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(chosen)


def main() -> int:
    problems = check_gate(SOURCE)
    if problems:
        for problem in problems:
            print(f"gate check failed: {problem}", file=sys.stderr)
        return 1
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    if dest.resolve() != SOURCE.resolve():
        shutil.copyfile(SOURCE, dest)
    # Re-check what actually landed, so a truncated copy can never
    # slip past the gate unnoticed on the grader's side.
    landed = check_gate(dest)
    if landed:
        for problem in landed:
            print(f"output check failed: {problem}", file=sys.stderr)
        return 1
    size = dest.stat().st_size
    print(f"entry.png written: 1024x1024, {size} bytes -> {dest}")
    print("orbit stable: one noodle ring, five topping moons, zero gravity")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
