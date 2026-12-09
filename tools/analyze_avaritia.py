#!/usr/bin/env python3
import sys, zipfile, json, hashlib, struct, re
from pathlib import Path
from collections import Counter

jar = Path(sys.argv[1])
out = Path("output")
out.mkdir(exist_ok=True)

def class_utf8(data):
    """Read CONSTANT_Utf8 entries from a JVM .class constant pool without loading Java."""
    if len(data) < 10 or data[:4] != bytes((202, 254, 186, 190)):
        return []
    pos = 8
    count = struct.unpack_from(">H", data, pos)[0]
    pos += 2
    values = []
    i = 1
    while i < count:
        tag = data[pos]
        pos += 1
        if tag == 1:
            n = struct.unpack_from(">H", data, pos)[0]
            pos += 2
            raw = data[pos:pos+n]
            pos += n
            values.append(raw.decode("utf-8", "replace"))
        elif tag in (3, 4):
            pos += 4
        elif tag in (5, 6):
            pos += 8
            i += 1
        elif tag in (7, 8, 16, 19, 20):
            pos += 2
        elif tag in (9, 10, 11, 12, 17, 18):
            pos += 4
        elif tag == 15:
            pos += 3
        else:
            raise ValueError(f"unknown constant-pool tag {tag} at index {i}")
        if pos > len(data):
            raise ValueError("truncated constant pool")
        i += 1
    return values

raw = jar.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
with zipfile.ZipFile(jar) as z:
    names = z.namelist()
    bad = z.testzip()
    if bad:
        raise SystemExit(f"Corrupt ZIP entry: {bad}")
    assets = [n for n in names if n.startswith("assets/")]
    data = [n for n in names if n.startswith("data/")]
    classes = [n for n in names if n.endswith(".class")]
    textures = [n for n in assets if "/textures/" in n.lower() and n.lower().endswith(".png")]
    models = [n for n in assets if "/models/" in n.lower() and n.lower().endswith(".json")]
    blockstates = [n for n in assets if "/blockstates/" in n.lower() and n.lower().endswith(".json")]
    recipes = [n for n in data if "/recipes/" in n.lower() and n.lower().endswith(".json")]
    langs = [n for n in assets if "/lang/" in n.lower() and n.lower().endswith(".json")]
    mods = [n for n in names if n.endswith("mods.toml")]
    manifests = [n for n in names if n.endswith("MANIFEST.MF")]

    extracted = out / "source-assets"
    for n in assets + data:
        if n.endswith("/") or not n.lower().endswith((".png",".json",".mcmeta",".ogg",".lang")):
            continue
        target = extracted / n
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(z.read(n))

    # Recover class names and constant-pool strings as evidence for native registry reconstruction.
    class_records = []
    all_strings = []
    for n in classes:
        try:
            strings = class_utf8(z.read(n))
            class_records.append({"class": n, "utf8_count": len(strings)})
            for s in strings:
                if len(s) <= 240 and not s.startswith(("net/minecraft/", "com/mojang/")):
                    all_strings.append({"class": n, "value": s})
        except Exception as e:
            class_records.append({"class": n, "parse_error": str(e)})

    # Keep only high-signal strings likely to expose registry names, translation keys,
    # resource locations, item/block names, and machine identifiers.
    candidates = []
    for row in all_strings:
        s = row["value"]
        if any(k in s.lower() for k in ("avaritia:", "item.", "block.", "tile.", "infinity", "neutron", "singularity", "compressor", "collector", "extreme", "skullfire", "endest", "crystal_matrix")):
            candidates.append(row)

    recipe_summary=[]
    for n in recipes:
        try:
            obj=json.loads(z.read(n).decode("utf-8"))
            recipe_summary.append({"path":n,"type":obj.get("type"),"result":obj.get("result"),"keys":list(obj.keys())})
        except Exception as e:
            recipe_summary.append({"path":n,"parse_error":str(e)})

    report = {
      "jar":jar.name,"bytes":len(raw),"sha256":sha,"zip_integrity":"PASS",
      "entry_count":len(names),"class_count":len(classes),"asset_count":len(assets),"data_count":len(data),
      "texture_png_count":len(textures),"model_json_count":len(models),
      "blockstate_json_count":len(blockstates),"recipe_json_count":len(recipes),
      "language_json_count":len(langs),"mods_toml":mods,"manifest":manifests,
      "classes":class_records,"class_string_candidates":candidates,
      "recipes":recipe_summary,"textures":textures,"models":models,
      "blockstates":blockstates,"languages":langs
    }
    (out/"avaritia-report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
    (out/"avaritia-class-strings.json").write_text(json.dumps({"class_count":len(classes),"candidates":candidates},indent=2,ensure_ascii=False))
    lines=[
      "# Avaritia JAR inspection",
      "",
      f"- File: `{jar.name}`",
      f"- Size: {len(raw)} bytes",
      f"- SHA-256: `{sha}`",
      "- ZIP integrity: PASS",
      f"- Entries: {len(names)}",
      f"- Java classes: {len(classes)}",
      f"- Class constant-pool candidates: {len(candidates)}",
      f"- Textures: {len(textures)} PNG",
      f"- Models: {len(models)} JSON",
      f"- Blockstates: {len(blockstates)} JSON",
      f"- Recipes: {len(recipes)} JSON",
      f"- Language files: {len(langs)} JSON",
      "",
      "## Bytecode string candidates",
      "These are constant-pool strings, not proof that a registry entry is active. Confirm each candidate against registration methods before generating a native mod.",
    ]
    for row in candidates:
        lines.append(f"- `{row['class']}` → `{row['value']}`")
    lines += ["","## Recipe inventory"]
    for r in recipe_summary:
        lines.append(f"- `{r['path']}` — type: `{r.get('type','?')}`, result: `{r.get('result','?')}`")
    (out/"avaritia-report.md").write_text("\\n".join(lines)+"\\n")

with zipfile.ZipFile(out/"avaritia-source-assets.zip","w",zipfile.ZIP_DEFLATED) as z:
    for p in (out/"source-assets").rglob("*"):
        if p.is_file():
            z.write(p,p.relative_to(out/"source-assets"))
print((out/"avaritia-report.md").read_text())
