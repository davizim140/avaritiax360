# Avaritia 4.0.5 — bytecode registry reconstruction

Source: successful GitHub Actions run 48351931399
Artifact: `avaritia-analysis` (includes `avaritia-class-strings.json`)
Input JAR SHA-256: `600738683adf602fffcdbc213fbacc1d1a02db2800191d63803bd29fb3b5cada`

## What the bytecode scan established

The JAR contains 142 Java class files. The scanner recovered constant-pool UTF-8 strings from those classes. This is static evidence only: a string in a constant pool is a registration candidate, not by itself proof that Forge successfully registers an object at runtime.

High-value registration class:
- `remby/avaritia/init/ModTypes.class`

Other useful classes:
- `remby/avaritia/Avaritia.class` — menu/screen wiring and feature references.
- `remby/avaritia/block/BaseBlock.class` — machine block-to-tile associations.
- `remby/avaritia/tile/CollectorTile.class`, `CompressorTile.class`, `ExtremeTableTile.class` — machine implementations.
- `remby/avaritia/item/ResourceItem.class` — singularity and Endest Pearl item behavior.
- `remby/avaritia/init/SingularityRegistry.class` — singularity registry and persistence/network synchronization.

## Item registry-name candidates

Strings recovered from `ModTypes.class`:
- `neutron_pile`
- `neutron_nugget`
- `neutronium_ingot`
- `neutronium_gear`
- `infinity_catalyst`
- `infinity_ingot`
- `singularity`
- `infinity_sword`
- `infinity_bow`
- `infinity_pickaxe`
- `infinity_shovel`
- `infinity_axe`
- `infinity_hoe`
- `infinity_helmet`
- `infinity_chest`
- `infinity_pants`
- `infinity_boots`
- `endest_pearl`
- `crystal_matrix_ingot`
- `skullfire_sword`

## Block and machine candidates

Recovered block/machine identifiers and associations:
- `extreme_crafting_table`
- `crystal_matrix_block`
- `neutron_collector`
- `neutronium_compressor`
- `compressor` → `CompressorTile`
- `collector` → `CollectorTile`
- `extreme_table` → `ExtremeTableTile`

The three machine tile classes are paired with their own containers and menu/screen registrations:
- `compressor_menu` / `CompressorContainer` / `CompressorScreen`
- `collector_menu` / `CollectorContainer` / `CollectorScreen`
- `extreme_table_menu` / `ExtremeTableContainer` / `ExtremeTableScreen`

## Important mechanics confirmed by class structure

- The Neutron Collector has a dedicated tile class and references `neutron_pile` plus a configurable collection speed.
- The Neutronium Compressor has a dedicated tile class and custom `CompressorRecipe` processing.
- The Extreme Crafting Table has a dedicated tile/container and custom shaped/shapeless extreme recipe serializers.
- Singularities are not a single static item variant list only: `SingularityRegistry` maintains a registry, maps item stacks to singularities, and has network/persistence methods.
- Infinity armor uses a custom armor model and references dedicated armor textures, eyes, and wings.
- Infinity tools/weapons use dedicated Java item classes and cannot be represented faithfully by simple item JSON alone.
- Endest Pearl has a dedicated projectile entity class.

## Porting decision

The first ConsoleCraft-native milestone should be a resource-only catalog plus simple items/blocks and supported ordinary recipes. The machines, singularity registry, Extreme Crafting, Infinity equipment abilities/rendering, and Endest Pearl projectile require explicit native gameplay implementations.

Do not import the original Forge JAR as if it were a ConsoleCraft mod. Do not advertise machine recipes or advanced items as functional until implemented and tested in the target loader.
