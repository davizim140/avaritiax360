#!/usr/bin/env python3
"""Build a conservative ConsoleCraft-native Avaritia content pack from the pinned Forge JAR.
Only simple item icons, cube_all blocks, and ordinary shaped/shapeless recipes are emitted.
No Java gameplay or special machine behavior is claimed.
"""
import sys, zipfile, json, hashlib, shutil
from pathlib import Path

jar = Path(sys.argv[1])
out = Path("output/avaritia-consolecraft")
if out.exists():
    shutil.rmtree(out)
(out / "textures").mkdir(parents=True)
(out / "recipes").mkdir()

with zipfile.ZipFile(jar) as z:
    names = set(z.namelist())
    def read_json(path):
        return json.loads(z.read(path).decode("utf-8"))
    lang_path = "assets/avaritia/lang/en_us.json"
    lang = read_json(lang_path) if lang_path in names else {}

    registered_items = {
        "neutron_pile":"neutron_pile", "neutron_nugget":"neutron_nugget",
        "neutronium_ingot":"neutronium_ingot", "neutronium_gear":"neutronium_gear",
        "infinity_catalyst":"infinity_catalyst", "infinity_ingot":"infinity_ingot",
        "singularity":"singularity", "infinity_sword":"infinity_sword",
        "infinity_bow":"infinity_bow", "infinity_pickaxe":"infinity_pickaxe",
        "infinity_shovel":"infinity_shovel", "infinity_axe":"infinity_axe",
        "infinity_hoe":"infinity_hoe", "infinity_helmet":"infinity_helmet",
        "infinity_chestplate":"infinity_chest", "infinity_leggings":"infinity_pants",
        "infinity_boots":"infinity_boots", "endest_pearl":"endest_pearl",
        "crystal_matrix_ingot":"crystal_matrix_ingot", "skullfire_sword":"skullfire_sword",
        "diamond_lattice":"diamond_lattice", "record_fragment":"record_fragment"
    }
    items=[]
    skipped_items=[]
    for model_name, item_id in registered_items.items():
        model_path=f"assets/avaritia/models/item/{model_name}.json"
        if model_path not in names:
            skipped_items.append({"id":item_id,"reason":"item model missing"})
            continue
        model=read_json(model_path)
        parent=model.get("parent","")
        tex=(model.get("textures") or {}).get("layer0")
        if parent not in ("item/generated","item/handheld") or not tex or not tex.startswith("avaritia:item/"):
            skipped_items.append({"id":item_id,"reason":"not a simple generated/handheld item model"})
            continue
        texture_path="assets/avaritia/textures/"+tex.split(":",1)[1]+".png"
        if texture_path not in names:
            skipped_items.append({"id":item_id,"reason":"texture missing"})
            continue
        blob=z.read(texture_path)
        if len(blob)>262144:
            skipped_items.append({"id":item_id,"reason":f"texture exceeds 256 KiB ({len(blob)} bytes)"})
            continue
        target=f"textures/{item_id}.png"
        (out/target).write_bytes(blob)
        key=f"item.avaritia.{item_id}"
        display=lang.get(key, item_id.replace("_"," ").title())
        items.append({"id":item_id,"name":{"en_us":display},"texture":target})

    block_specs=[
        ("neutronium_block","neutronium","metal",10),
        ("crystal_matrix_block","crystal_matrix","metal",5),
        ("infinity_block","infinity","metal",10),
        ("compressed_crafting_table","compressed","wood",5),
        ("double_compressed_crafting_table","double_compressed","wood",5),
    ]
    blocks=[]
    skipped_blocks=[]
    for block_id,model_name,material,hardness in block_specs:
        model_path=f"assets/avaritia/models/block/{model_name}.json"
        if model_path not in names:
            skipped_blocks.append({"id":block_id,"reason":"block model missing"}); continue
        model=read_json(model_path)
        tex=(model.get("textures") or {}).get("all")
        if model.get("parent")!="block/cube_all" or not tex or not tex.startswith("avaritia:block/"):
            skipped_blocks.append({"id":block_id,"reason":"not a cube_all model"}); continue
        texture_path="assets/avaritia/textures/"+tex.split(":",1)[1]+".png"
        if texture_path not in names:
            skipped_blocks.append({"id":block_id,"reason":"texture missing"}); continue
        blob=z.read(texture_path)
        if len(blob)>262144:
            skipped_blocks.append({"id":block_id,"reason":f"texture exceeds 256 KiB ({len(blob)} bytes)"}); continue
        target=f"textures/{block_id}.png"
        (out/target).write_bytes(blob)
        key=f"block.avaritia.{block_id}"
        display=lang.get(key, block_id.replace("_"," ").title())
        blocks.append({"id":block_id,"name":{"en_us":display},"texture":target,"material":material,"hardness":hardness})

    # Experimental placeable placeholder: reuse the supported compressed-table cube texture.
    # The actual 9x9 screen and crafting engine are not registered by ConsoleCraft phase 1.
    compressed_texture = out / "textures/double_compressed_crafting_table.png"
    if compressed_texture.is_file():
        target = "textures/extreme_crafting_table_experimental.png"
        shutil.copyfile(compressed_texture, out / target)
        blocks.append({
            "id": "extreme_crafting_table_experimental",
            "name": {"en_us": "Extreme Crafting Table (Experimental)"},
            "texture": target,
            "material": "wood",
            "hardness": 5
        })

    own_ids={x["id"] for x in items}|{x["id"] for x in blocks}
    recipes=[]
    skipped_recipes=[]
    for path in sorted(n for n in names if n.startswith("data/avaritia/recipes/") and n.endswith(".json")):
        try: obj=read_json(path)
        except Exception: skipped_recipes.append({"path":path,"reason":"invalid JSON"}); continue
        typ=obj.get("type")
        result=obj.get("result")
        result_id=result.get("item") if isinstance(result,dict) else None
        if typ not in ("minecraft:crafting_shaped","minecraft:crafting_shapeless","crafting_shaped","crafting_shapeless") or not result_id or not result_id.startswith("avaritia:"):
            skipped_recipes.append({"path":path,"reason":"not an ordinary recipe producing an Avaritia item"}); continue
        if obj.get("conditions"):
            skipped_recipes.append({"path":path,"reason":"conditional recipe requires runtime mod-condition evaluation"}); continue
        def ingredient_ok(v):
            if isinstance(v,dict) and "item" in v:
                iid=v["item"]
                return iid.startswith("minecraft:") or iid.startswith("avaritia:") and iid.split(":",1)[1] in own_ids
            if isinstance(v,dict) and "tag" in v:
                return v["tag"].startswith("minecraft:")
            return False
        if typ=="minecraft:crafting_shaped":
            valid=all(ingredient_ok(v) for v in (obj.get("key") or {}).values())
        else:
            valid=all(ingredient_ok(v) for v in obj.get("ingredients",[]))
        if not valid or result_id.split(":",1)[1] not in own_ids:
            skipped_recipes.append({"path":path,"reason":"ingredient/result not available in this native pack or base-game namespace"}); continue
        recipes.append(obj)
        (out/"recipes"/(Path(path).stem+".json")).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")

manifest={"id":"avaritia","name":"Avaritia — ConsoleCraft Native","version":"0.2.1","blocks":blocks,"items":items,"recipes":recipes}
(out/"mod.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
report={
 "source_jar":jar.name,"source_sha256":hashlib.sha256(jar.read_bytes()).hexdigest(),
 "native_pack_version":"0.2.1","blocks_emitted":len(blocks),"items_emitted":len(items),
 "recipes_emitted":len(recipes),"skipped_items":skipped_items,"skipped_blocks":skipped_blocks,
 "skipped_recipe_count":len(skipped_recipes),"skipped_recipes":skipped_recipes,
 "limitations":["Extreme Crafting recipes are preserved separately as experimental data and are not registered by ConsoleCraft phase 1","Extreme Crafting Table block is only a placeable visual placeholder; no 9x9 engine/screen","No Neutronium Compressor behavior","No Infinity tool/armor abilities","No Endest Pearl projectile","No custom renderers or GUIs"]
}
(out/"PORT-REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(json.dumps({k:report[k] for k in ("blocks_emitted","items_emitted","recipes_emitted","skipped_recipe_count","skipped_items","skipped_blocks")},indent=2))
