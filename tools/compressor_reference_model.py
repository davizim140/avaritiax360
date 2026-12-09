"""Source-oriented offline model of the original Avaritia Compressor.

This module deliberately models individual verified state transitions, not a
ConsoleCraft callback/tick implementation. It does not invent engine APIs.
"""
from dataclasses import dataclass, asdict


@dataclass
class CompressorMachineState:
    input_count: int = 0
    output_count: int = 0
    retained_count: int = 0
    cost: int = 0
    progress: int = 0
    ejecting: bool = False


def validate(state: CompressorMachineState, *, output_capacity: int = 64):
    values = (state.input_count, state.output_count, state.retained_count,
              state.cost, state.progress, output_capacity)
    if any(value < 0 for value in values):
        raise ValueError("machine state and capacity must be non-negative")
    if state.output_count > output_capacity:
        raise ValueError("output exceeds slot capacity")


def consume_for_cost(state: CompressorMachineState, *, required_cost: int,
                     units: int = 1) -> CompressorMachineState:
    """Consume available input into the retained-item/cost state.

    The original CompressorTile accumulates one cost unit per consumed input
    item while cost is below the recipe's required cost. Progress is reset
    when input is consumed. This helper represents that verified transition.
    """
    if required_cost <= 0 or units < 0:
        raise ValueError("required_cost must be positive and units non-negative")
    validate(state)
    if state.cost >= required_cost or units == 0 or state.input_count == 0:
        return state
    consumed = min(units, state.input_count, required_cost - state.cost)
    return CompressorMachineState(
        input_count=state.input_count - consumed,
        output_count=state.output_count,
        retained_count=state.retained_count + consumed,
        cost=state.cost + consumed,
        progress=0,
        ejecting=state.ejecting,
    )


def emit_recipe_result(state: CompressorMachineState, *, required_cost: int,
                       output_count: int = 1,
                       output_capacity: int = 64) -> CompressorMachineState:
    """Insert a completed result only when cost and output capacity allow it."""
    if required_cost <= 0 or output_count <= 0:
        raise ValueError("recipe cost and output count must be positive")
    validate(state, output_capacity=output_capacity)
    if state.cost < required_cost:
        return state
    if state.output_count + output_count > output_capacity:
        return state
    remaining_cost = state.cost - required_cost
    retained = state.retained_count
    if remaining_cost == 0:
        retained = 0
    return CompressorMachineState(
        input_count=state.input_count,
        output_count=state.output_count + output_count,
        retained_count=retained,
        cost=remaining_cost,
        progress=0,
        ejecting=state.ejecting,
    )


def eject_retained_input(state: CompressorMachineState, *,
                         auxiliary_capacity: int,
                         units: int | None = None) -> tuple[CompressorMachineState, int]:
    """Transfer retained input to the auxiliary handler while ejecting.

    Returns (new_state, transferred_count). The caller supplies available
    auxiliary capacity; actual item identity/handler rules belong to the game.
    """
    validate(state)
    if auxiliary_capacity < 0 or (units is not None and units < 0):
        raise ValueError("ejection capacity/units must be non-negative")
    if not state.ejecting or state.cost == 0 or state.retained_count == 0:
        return state, 0
    requested = state.retained_count if units is None else min(units, state.retained_count)
    moved = min(requested, auxiliary_capacity, state.cost)
    remaining_cost = state.cost - moved
    remaining_retained = state.retained_count - moved
    still_ejecting = remaining_cost > 0
    if remaining_cost == 0:
        remaining_retained = 0
    return CompressorMachineState(
        input_count=state.input_count,
        output_count=state.output_count,
        retained_count=remaining_retained,
        cost=remaining_cost,
        progress=state.progress,
        ejecting=still_ejecting,
    ), moved


def snapshot(state: CompressorMachineState) -> dict:
    return asdict(state)


def restore(payload: dict) -> CompressorMachineState:
    return CompressorMachineState(**payload)
