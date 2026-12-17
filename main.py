"""Night Shift Operator: a retro-futuristic mission patch.

``render.py`` draws the emblem from scratch — a cream crescent moon
cradling a robot operator whose single eye is a radar dial, an orange
orbit ring with its satellite, stitched double ring, and arched
lettering (NIGHT SHIFT / OPERATOR / AUTONOMOUS 00-06) set letter by
letter so the spelling is exact. The rendered 1024x1024 patch ships
as ``picture.png``; this program validates it against the gate
(whole PNG, 1024x1024, at most 1 MiB) and writes ``/output/entry.png``.

Standard library only at run time, no network, deterministic.
"""

import os
import shutil
import struct
from pathlib import Path

MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a PNG IHDR chunk."""
    if data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise ValueError("picture.png is not a PNG with an IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def resolve_output() -> Path:
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    return Path(raw) if raw else Path("/output")


def main() -> None:
    source = Path(__file__).resolve().parent / "picture.png"
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"patch is {len(data)} bytes, gate is {MAX_BYTES}")
    size = png_size(data)
    if size != EXPECTED:
        raise ValueError(f"patch is {size[0]}x{size[1]}, gate is 1024x1024")
    folder = resolve_output()
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, folder / "entry.png")
    print(f"wrote entry.png ({size[0]}x{size[1]}, {len(data)} bytes)")


if __name__ == "__main__":
    main()
