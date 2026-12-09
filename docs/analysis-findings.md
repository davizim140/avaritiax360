# Avaritia 4.0.5 — findings from automated JAR inspection

Inspection run: https://github.com/davizim140/avaritiax360/actions/runs/48350959481

## Verified input
- Release asset: `Avaritia-1.16.5-4.0.5-universal.jar`
- Size: 545,843 bytes
- SHA-256: `600738683adf602fffcdbc213fbacc1d1a02db2800191d63803bd29fb3b5cada`
- ZIP integrity: PASS
- Archive entries: 511

## Resource inventory
- PNG textures: 88
- JSON models: 62
- JSON blockstates: 13
- JSON recipes: 57
- JSON language files: 9

## Recipe compatibility split
- `crafting_shaped`: 10 (candidate for native conversion; ingredient identifiers still need validation)
- `crafting_shapeless`: 10 (candidate for native conversion; ingredient identifiers still need validation)
- `avaritia:extreme_shaped`: 35 (requires native Extreme Crafting implementation; do not silently downgrade)
- `bloodmagic:altar`: 1 (external mod integration; unsupported without Blood Magic)
- `botania:runic_altar`: 1 (external mod integration; unsupported without Botania)

## Resource-backed content found
- 13 blockstate definitions, including Infinity, Neutronium, Crystal Matrix, compressed crafting tables, Extreme Crafting Table, Neutronium Compressor, Neutron Collector, and flower/potato blocks.
- Item models include Infinity tools/armor, Infinity Ingot, Singularity, Neutronium materials, Crystal Matrix Ingot, Endest Pearl, and other content.
- Animated textures and special model parents exist. These require checking ConsoleCraft rendering support before being used.

## Porting constraints
- This archive inspection is not a Java-to-native conversion.
- Java-only registries, machine logic, tile entities, containers/screens, custom renderers, entity behavior, mixins, and item abilities need native implementations.
- A resource file existing in the JAR does not prove the corresponding object can be registered by ConsoleCraft.
- External integration recipes must be excluded unless the required companion mod is present.

## Recommended implementation order
1. Extract and normalize static item/block textures; enforce ConsoleCraft texture size limits.
2. Recover actual registry IDs and names from the JAR's Java bytecode/Forge registration.
3. Generate a ConsoleCraft-native baseline for simple resources and supported shaped/shapeless recipes only.
4. Implement Extreme Crafting and the Neutronium Compressor as native mechanics.
5. Implement Infinity equipment abilities and special rendering only after the baseline loads.
6. Validate in-game and record the loader log; no playable build is claimed until this test passes.

## Artifact
The complete machine-generated Markdown/JSON reports and extracted source assets are attached to the successful Actions run as `avaritia-analysis`.
