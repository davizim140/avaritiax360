# Machine reference model (offline validation)

**Status: abstract test model only — not implemented in ConsoleCraft or Xbox 360.**

This model checks invariants that any eventual native implementation should
preserve:

- Collector output must not exceed capacity; a full output pauses production.
- Compressor input consumption and output insertion are atomic.
- Insufficient input or output space must not partially consume ingredients.
- Machine state must survive a serialize/restore round trip.

## Important limits

The model deliberately does not claim to reproduce Avaritia's exact machine
timing, recipes, energy use, inventory layout, block interaction, or NBT format.
The Collector rate and Compressor recipes must be recovered from the original
JAR's bytecode/configuration or confirmed in a running Forge instance. The
one-progress-unit/one-output-unit relationship in the collector helper is only
an abstract test convention, not a claim about the original mod.

Run locally or in CI with:

```sh
python -m unittest discover -s tests -v
```

Passing these tests validates the reference model only. It does not establish
that either machine works in Minecraft or on ConsoleCraft.
