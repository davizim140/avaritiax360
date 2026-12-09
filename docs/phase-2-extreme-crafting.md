# Avaritia ConsoleCraft 0.2.0 — Phase 2 boundary

## Delivered in this package
- Native ConsoleCraft baseline manifest and ordinary recipes.
- Source-faithful catalog of the 15 unconditional Extreme Shaped recipes whose outputs belong to Avaritia.
- Original 9x9 (or smaller centered-in-9x9) patterns, keys, results, and source paths retained without downgrading to 3x3.
- Conditional integrations for Blood Magic, Botania, Applied Energistics 2, Refined Storage, Mekanism, Draconic Evolution, and Tinkers' Construct remain excluded from the standalone Avaritia catalog.

## Important runtime limitation
The ConsoleCraft phase-1 README documents only ordinary shaped/shapeless crafting and furnace recipes. It explicitly lists special blocks and GUIs as unsupported. Therefore:
- `experimental/extreme_recipes.json` is a preserved data catalog, not an active recipe registry.
- It must NOT be copied into `mod.json`'s ordinary `recipes` list.
- The Extreme Crafting Table is not playable until the ConsoleCraft engine gains a 9x9 inventory, matching, item consumption/result insertion, and an interaction screen.
- The Neutronium Compressor requires a native machine block, inventory/tick processing, and its own recipe path.
- Infinity equipment and Endest Pearl need native item/entity behavior; their icons/registrations alone do not implement abilities.

## Exact next engine work
1. Add an opt-in `extreme_shaped` recipe type to ConsoleCraft's recipe registry.
2. Add a native Extreme Crafting Table block and 81-slot screen.
3. Match patterns with offsets in the 9x9 grid; support item IDs and tag expansion.
4. Consume ingredients and insert result safely, including output overflow behavior.
5. Add the Neutronium Compressor as a separate machine implementation.
6. Test on console and retain `modloader_log.txt` plus in-game screenshots.

## Validation
A successful GitHub Actions package build validates source extraction, JSON parsing, catalog integrity, and ZIP creation only. It does not prove that the 9x9 catalog is registered or playable on the console.
