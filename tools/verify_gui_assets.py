#!/usr/bin/env python3
"""Verify that the original Avaritia machine GUI textures were extracted intact."""
from pathlib import Path
import struct
import sys

ROOT = Path("output/gui-assets/assets/avaritia/textures/gui")
EXPECTED = {
    "compressor_gui.png": (256, 256),
    "collector_gui.png": (176, 166),
    "extreme_gui.png": (256, 256),
}

def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError(f"Invalid PNG: {path}")
    return struct.unpack(">II", data[16:24])

def main() -> int:
    errors = []
    for name, expected in EXPECTED.items():
        path = ROOT / name
        if not path.is_file():
            errors.append(f"MISSING {path}")
            continue
        actual = png_size(path)
        if actual != expected:
            errors.append(f"SIZE {name}: expected {expected}, got {actual}")
        else:
            print(f"PASS {name}: {actual[0]}x{actual[1]} ({path.stat().st_size} bytes)")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("PASS: all three original GUI textures recovered and verified")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
