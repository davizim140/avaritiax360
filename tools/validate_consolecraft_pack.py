#!/usr/bin/env python3
"""Validate the generated ConsoleCraft pack and preserved Extreme recipe catalog."""
import json
import sys
from pathlib import Path

ROOT = Path("output/avaritia-consolecraft")

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    errors = []
    manifest_path = ROOT / "mod.json"
    report_path = ROOT / "PORT-REPORT.json"
    extreme_path = ROOT / "experimental/extreme_recipes.json"
    for path in (manifest_path, report_path, extreme_path):
        if not path.is_file():
            errors.append(f"missing required file: {path}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    manifest, report, extreme = map(load, (manifest_path, report_path, extreme_path))
    blocks, items, recipes = manifest["blocks"], manifest["items"], manifest["recipes"]
    if manifest.get("version") != "0.2.1":
        errors.append("package version must be 0.2.1, got " + repr(manifest.get("version")))
    if report.get("native_pack_version") != manifest.get("version"):
        errors.append("manifest version differs from PORT-REPORT native_pack_version")
    if not any(b.get("id") == "extreme_crafting_table_experimental" for b in blocks):
        errors.append("experimental Extreme Crafting Table placeholder is missing")
    ids = {x["id"] for x in blocks + items}
    if len(ids) != len(blocks) + len(items):
        errors.append("duplicate block/item identifiers")
    for entry in blocks + items:
        texture = ROOT / entry["texture"]
        if not texture.is_file():
            errors.append(f"missing texture for {entry['id']}: {entry['texture']}")
        elif texture.stat().st_size > 262144:
            errors.append(f"texture exceeds 256 KiB: {entry['texture']}")
    for recipe in recipes:
        result = recipe.get("result", {}).get("item", "")
        if not result.startswith("avaritia:") or result.split(":", 1)[1] not in ids:
            errors.append(f"ordinary recipe result is not registered: {result}")
    if len(blocks) != report["blocks_emitted"]:
        errors.append("block count differs from PORT-REPORT")
    if len(items) != report["items_emitted"]:
        errors.append("item count differs from PORT-REPORT")
    if len(recipes) != report["recipes_emitted"]:
        errors.append("recipe count differs from PORT-REPORT")
    if extreme.get("runtime_status") != "DATA_ONLY_NOT_REGISTERED":
        errors.append("Extreme recipe catalog must remain explicitly data-only")
    if extreme.get("recipe_count") != len(extreme.get("recipes", [])):
        errors.append("Extreme recipe_count does not match catalog length")
    if len(extreme.get("recipes", [])) != 15:
        errors.append("expected 15 unconditional Avaritia Extreme recipes")
    for recipe in extreme.get("recipes", []):
        grid = recipe.get("grid", {})
        if grid != {"width": 9, "height": 9}:
            errors.append(f"non-9x9 Extreme recipe: {recipe.get('source')}")
        pattern = recipe.get("pattern", [])
        # Shaped recipes may use a compact pattern (for example 3x3 or 5x5)
        # while being matched on the 9x9 Extreme Crafting grid. Do not require
        # artificial padding: preserve and validate the original dimensions.
        if (not pattern or len(pattern) > 9 or
                any(not isinstance(row, str) or not row or len(row) > 9 for row in pattern)):
            errors.append(f"invalid pattern dimensions for 9x9 grid: {recipe.get('source')}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"PASS: {len(blocks)} blocks, {len(items)} items, {len(recipes)} ordinary recipes")
    print(f"PASS: {len(extreme['recipes'])} source-faithful 9x9 recipes preserved as data-only")
    print("NOTE: Extreme outputs requiring machines/special items are not claimed as registered.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
