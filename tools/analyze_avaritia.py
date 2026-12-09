#!/usr/bin/env python3
import sys, zipfile, json, hashlib, os, re
from pathlib import Path
from collections import Counter

jar = Path(sys.argv[1])
out = Path("output")
out.mkdir(exist_ok=True)
raw = jar.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
with zipfile.ZipFile(jar) as z:
    names = z.namelist()
    bad = z.testzip()
    if bad:
        raise SystemExit(f"Corrupt ZIP entry: {bad}")
    lower = [n.lower() for n in names]
    assets = [n for n in names if n.startswith("assets/")]
    data = [n for n in names if n.startswith("data/")]
    textures = [n for n in assets if "/textures/" in n.lower() and n.lower().endswith(".png")]
    models = [n for n in assets if "/models/" in n.lower() and n.lower().endswith(".json")]
    blockstates = [n for n in assets if "/blockstates/" in n.lower() and n.lower().endswith(".json")]
    recipes = [n for n in data if "/recipes/" in n.lower() and n.lower().endswith(".json")]
    langs = [n for n in assets if "/lang/" in n.lower() and n.lower().endswith(".json")]
    mods = [n for n in names if n.endswith("mods.toml")]
    manifests = [n for n in names if n.endswith("MANIFEST.MF")]
    interesting = [n for n in names if any(k in n.lower() for k in ("avaritia", "singularity", "infinity", "neutron", "compressor", "extreme"))]
    extracted = out / "source-assets"
    for n in assets + data:
        if n.endswith("/") or not (n.lower().endswith((".png",".json",".mcmeta",".ogg",".lang"))):
            continue
        target = extracted / n
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(z.read(n))
    # summarize recipe JSON, without assuming all are valid vanilla recipes
    recipe_summary=[]
    for n in recipes:
        try:
            obj=json.loads(z.read(n).decode("utf-8"))
            recipe_summary.append({"path":n,"type":obj.get("type"),"result":obj.get("result"),"keys":list(obj.keys())})
        except Exception as e:
            recipe_summary.append({"path":n,"parse_error":str(e)})
    report = {
      "jar":jar.name,"bytes":len(raw),"sha256":sha,"zip_integrity":"PASS",
      "entry_count":len(names),"asset_count":len(assets),"data_count":len(data),
      "texture_png_count":len(textures),"model_json_count":len(models),
      "blockstate_json_count":len(blockstates),"recipe_json_count":len(recipes),
      "language_json_count":len(langs),"mods_toml":mods,"manifest":manifests,
      "top_level":sorted(set(n.split("/")[0] for n in names if "/" in n)),
      "interesting_paths":interesting[:500],"recipes":recipe_summary,
      "textures":textures,"models":models,"blockstates":blockstates,"languages":langs
    }
    (out/"avaritia-report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
    lines=[
      "# Avaritia JAR inspection",
      "",
      f"- File: `{jar.name}`",
      f"- Size: {len(raw)} bytes",
      f"- SHA-256: `{sha}`",
      "- ZIP integrity: PASS",
      f"- Entries: {len(names)}",
      f"- Textures: {len(textures)} PNG",
      f"- Models: {len(models)} JSON",
      f"- Blockstates: {len(blockstates)} JSON",
      f"- Recipes: {len(recipes)} JSON",
      f"- Language files: {len(langs)} JSON",
      "",
      "## Conversion notes",
      "- This report inventories files inside the JAR; it does not claim that Java gameplay code has been ported.",
      "- Registry entries declared only in Java must be recovered from bytecode/source analysis or Forge runtime registration.",
      "- Models requiring custom renderers, tile entities, capabilities, or Java logic need native ConsoleCraft implementations.",
      "",
      "## Recipe inventory"
    ]
    for r in recipe_summary:
        lines.append(f"- `{r['path']}` — type: `{r.get('type','?')}`, result: `{r.get('result','?')}`")
    lines += ["","## Paths requiring manual/native implementation"]
    lines += [f"- `{n}`" for n in interesting[:250]]
    (out/"avaritia-report.md").write_text("\n".join(lines)+"\n")
with zipfile.ZipFile(out/"avaritia-source-assets.zip","w",zipfile.ZIP_DEFLATED) as z:
    for p in (out/"source-assets").rglob("*"):
        if p.is_file(): z.write(p,p.relative_to(out/"source-assets"))
print((out/"avaritia-report.md").read_text())
