#!/usr/bin/env python3
"""Build a source-faithful catalog of Avaritia's native Extreme Crafting recipes.

The phase-1 ConsoleCraft loader does NOT document a 9x9 crafting API. This file
is therefore kept under experimental/ and is NOT inserted into mod.json's
ordinary recipes array. It preserves the original pattern/key/result without
downgrading the recipes to 3x3.
"""
import json, sys, zipfile, hashlib
from pathlib import Path

jar = Path(sys.argv[1])
out = Path("output/avaritia-consolecraft/experimental")
out.mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(jar) as z:
    candidates = []
    excluded = []
    for path in sorted(n for n in z.namelist()
                       if n.startswith("data/avaritia/recipes/") and n.endswith(".json")):
        try:
            obj = json.loads(z.read(path).decode("utf-8"))
        except Exception as exc:
            excluded.append({"source": path, "reason": f"invalid JSON: {exc}"})
            continue
        if obj.get("type") != "avaritia:extreme_shaped":
            continue
        result = obj.get("result") or {}
        result_id = result.get("item") or result.get("id")
        if not result_id or not result_id.startswith("avaritia:"):
            excluded.append({"source": path, "reason": "result belongs to another mod"})
            continue
        if obj.get("conditions"):
            excluded.append({"source": path, "result": result_id,
                             "reason": "conditional integration recipe; companion mod required"})
            continue
        pattern = obj.get("pattern") or []
        if not pattern or any(not isinstance(row, str) for row in pattern):
            excluded.append({"source": path, "result": result_id, "reason": "invalid pattern"})
            continue
        if len(pattern) > 9 or max(map(len, pattern)) > 9:
            excluded.append({"source": path, "result": result_id, "reason": "pattern exceeds 9x9"})
            continue
        candidates.append({
            "source": path,
            "type": "avaritia:extreme_shaped",
            "grid": {"width": 9, "height": 9},
            "pattern": pattern,
            "key": obj.get("key", {}),
            "result": result,
            "conditions": [],
            "conversion": "source-faithful; requires ConsoleCraft Extreme Crafting engine support"
        })

payload = {
    "format": "avaritia-consolecraft-extreme-catalog",
    "format_version": 1,
    "source_jar": jar.name,
    "source_sha256": hashlib.sha256(jar.read_bytes()).hexdigest(),
    "recipe_count": len(candidates),
    "recipes": candidates,
    "excluded_integrations": excluded,
    "runtime_status": "DATA_ONLY_NOT_REGISTERED",
    "required_engine_features": [
        "9x9 crafting grid and recipe matcher",
        "custom Extreme Crafting Table block and interaction screen",
        "recipe ingredient matching for item IDs and tags",
        "result insertion and consumption across 81 slots"
    ],
    "important": "Do not copy this file into mod.json recipes. The phase-1 loader only documents ordinary shaped/shapeless recipes; it will not activate this catalog."
}
(out / "extreme_recipes.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({
    "extreme_native_recipes_preserved": len(candidates),
    "external_or_conditional_recipes_excluded": len(excluded),
    "runtime_status": payload["runtime_status"]
}, indent=2))
