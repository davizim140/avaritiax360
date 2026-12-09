#!/usr/bin/env python3
"""Package the native baseline plus explicitly experimental Extreme recipe catalog."""
import zipfile
from pathlib import Path

root = Path("output/avaritia-consolecraft")
if not (root / "mod.json").is_file() or not (root / "experimental/extreme_recipes.json").is_file():
    raise SystemExit("Missing generated mod.json or experimental Extreme catalog")
target = Path("output/avaritia-consolecraft-0.2.0.zip")
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
    for p in root.rglob("*"):
        if p.is_file():
            z.write(p, p.relative_to(root.parent))
print(f"Packaged {target} ({target.stat().st_size} bytes)")
