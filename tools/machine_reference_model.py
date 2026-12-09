"""Reference model for validating machine invariants outside Minecraft.

This is NOT an Xbox 360/ConsoleCraft implementation. Machine-specific rates and
recipes must be supplied from verified source/runtime evidence; no defaults are
invented here.
"""
from dataclasses import dataclass, asdict
from typing import Dict, Optional


@dataclass
class CollectorState:
    stored: int = 0
    progress: int = 0


def collector_progress_limit(speed: int = 1) -> int:
    """Mirror CollectorTile.PRODUCTION_TICKS = 7111 / configured speed."""
    if speed < 1:
        raise ValueError("collector speed must be at least 1")
    return 7111 // speed


def collector_tick(state: CollectorState, *, speed: int = 1,
                   output_capacity: int = 64) -> CollectorState:
    """Apply one verified CollectorTile work() call.

    The original one-slot output accepts neutron piles up to stack capacity.
    A full output prevents work; production consumes the accumulated progress
    and inserts exactly one item when the threshold is reached.
    """
    if output_capacity < 0 or state.stored < 0 or state.progress < 0:
        raise ValueError("negative machine state/capacity")
    if state.stored > output_capacity:
        raise ValueError("stored output exceeds slot capacity")
    limit = collector_progress_limit(speed)
    if state.stored >= output_capacity:
        return CollectorState(state.stored, state.progress)
    progress = state.progress + 1
    if progress >= limit:
        return CollectorState(state.stored + 1, 0)
    return CollectorState(state.stored, progress)


@dataclass
class CompressorState:
    input_count: int = 0
    output_count: int = 0
    progress: int = 0


def compressor_complete(state: CompressorState, *,
                        input_required: int,
                        output_produced: int,
                        output_capacity: int) -> CompressorState:
    """Complete one recipe atomically after all preconditions are satisfied."""
    if min(input_required, output_produced, output_capacity,
           state.input_count, state.output_count, state.progress) < 0:
        raise ValueError("negative recipe/state value")
    if input_required == 0 or output_produced == 0:
        raise ValueError("recipe quantities must be positive")
    if state.input_count < input_required:
        return state
    if state.output_count + output_produced > output_capacity:
        return state
    return CompressorState(
        input_count=state.input_count - input_required,
        output_count=state.output_count + output_produced,
        progress=0,
    )


def snapshot(state):
    """Serializable state payload for persistence-contract tests."""
    return asdict(state)


def restore(state_type, payload):
    """Restore only known dataclass fields; engine serialization is separate."""
    return state_type(**payload)
