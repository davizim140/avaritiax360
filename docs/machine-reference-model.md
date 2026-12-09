# Machine reference model (offline validation)

**Status: abstract test model only — not implemented in ConsoleCraft or Xbox 360.**

The offline model now encodes the verified Neutron Collector production rule
from the Avaritia 1.16.5 bytecode:

- `PRODUCTION_TICKS = 7111 / speed` using integer division.
- Default speed is 1, so one neutron pile is produced after 7,111 calls to
  `work()`.
- Speed 2 produces after 3,555 calls because the original uses integer division.
- The one-slot output accepts up to 64 neutron piles; a full output pauses work
  without clearing the stored progress.
- On a completed cycle, exactly one output item is inserted and progress resets.

The Compressor reference model now covers the source-observed state transitions separately:

- Consuming input increments retained-item count and cost one-for-one, up to the recipe cost, and resets progress.
- A result is emitted only when accumulated cost reaches the recipe requirement and the output has capacity.
- Emitting a result subtracts the recipe cost; retained input is cleared when cost reaches zero.
- Ejection transfers retained units to an auxiliary destination and reduces cost by the amount actually transferred.
- Compressor state round-trips through a serialization-shaped payload.

These are offline transition tests, not a claim that the ConsoleCraft engine invokes them.

## Important limits

The Collector timing rule is recovered from the original JAR, but the number of
calls per second made by ConsoleCraft is unknown. Therefore 7,111 calls cannot
yet be converted into a reliable real-world duration on Xbox 360. This Python
model is a reference for tests only; it is not a ConsoleCraft block, menu,
inventory, or executable Xbox mod.

The Compressor model remains an abstract atomicity check, not a full replica of
the original cost/retained-item/ejection state machine.

Run in CI or locally with:

```sh
python -m unittest discover -s tests -v
```

Passing these tests validates the offline reference model only. It does not
establish that either machine works in Minecraft or on ConsoleCraft.
