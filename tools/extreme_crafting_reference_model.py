"""Offline reference model for Avaritia's 9x9 Extreme Crafting.

This module is not connected to the ConsoleCraft runtime. It models recipe
matching and an atomic one-craft inventory transaction for unit-count cells.
"""
from __future__ import annotations

from typing import Mapping, Sequence

Cell = str | None
Ingredient = str | Sequence[str] | Mapping[str, str]
Grid = Sequence[Sequence[Cell]]


def _ingredient_matches(cell: Cell, ingredient: Ingredient, tags: Mapping[str, Sequence[str]]) -> bool:
    if not cell:
        return False
    if isinstance(ingredient, str):
        return cell == ingredient
    if isinstance(ingredient, Mapping):
        if "item" in ingredient:
            return cell == ingredient["item"]
        if "tag" in ingredient:
            return cell in tags.get(ingredient["tag"], ())
        return False
    return cell in ingredient


def _normalize_grid(grid: Grid) -> list[list[Cell]]:
    if len(grid) != 9 or any(len(row) != 9 for row in grid):
        raise ValueError("Extreme Crafting grid must be exactly 9x9")
    return [[cell or None for cell in row] for row in grid]


def _normalize_pattern(pattern: Sequence[str]) -> list[str]:
    if not pattern or len(pattern) > 9:
        raise ValueError("pattern height must be between 1 and 9")
    if any(not isinstance(row, str) or not row or len(row) > 9 for row in pattern):
        raise ValueError("pattern rows must be non-empty strings up to 9 cells wide")
    width = max(map(len, pattern))
    return [row.ljust(width) for row in pattern]


def find_extreme_shaped_match(
    grid: Grid,
    pattern: Sequence[str],
    key: Mapping[str, Ingredient],
    tags: Mapping[str, Sequence[str]] | None = None,
    *,
    allow_mirror: bool = True,
) -> tuple[int, int, bool] | None:
    """Return (top, left, mirrored) for the first exact match, or None."""
    cells = _normalize_grid(grid)
    rows = _normalize_pattern(pattern)
    tag_map = tags or {}
    height, width = len(rows), len(rows[0])
    for symbol in set("".join(rows)) - {" "}:
        if symbol not in key:
            raise ValueError(f"pattern symbol {symbol!r} has no ingredient in key")

    variants = [(rows, False)]
    mirrored = [row[::-1] for row in rows]
    if allow_mirror and mirrored != rows:
        variants.append((mirrored, True))

    for variant, is_mirrored in variants:
        for top in range(10 - height):
            for left in range(10 - width):
                valid = True
                for y in range(9):
                    for x in range(9):
                        py, px = y - top, x - left
                        if 0 <= py < height and 0 <= px < width:
                            symbol = variant[py][px]
                            actual = cells[y][x]
                            if symbol == " ":
                                valid = actual is None
                            else:
                                valid = _ingredient_matches(actual, key[symbol], tag_map)
                        else:
                            valid = cells[y][x] is None
                        if not valid:
                            break
                    if not valid:
                        break
                if valid:
                    return top, left, is_mirrored
    return None


def matches_extreme_shaped(
    grid: Grid,
    pattern: Sequence[str],
    key: Mapping[str, Ingredient],
    tags: Mapping[str, Sequence[str]] | None = None,
    *,
    allow_mirror: bool = True,
) -> bool:
    """Return whether a compact shaped pattern fits exactly in the 9x9 grid."""
    return find_extreme_shaped_match(
        grid, pattern, key, tags, allow_mirror=allow_mirror
    ) is not None


def craft_extreme_shaped_once(
    grid: Grid,
    counts: Sequence[Sequence[int]],
    pattern: Sequence[str],
    key: Mapping[str, Ingredient],
    result_item: str,
    result_count: int,
    output_item: str | None = None,
    output_count: int = 0,
    *,
    output_capacity: int = 64,
    tags: Mapping[str, Sequence[str]] | None = None,
    allow_mirror: bool = True,
) -> tuple[list[list[Cell]], list[list[int]], str | None, int] | None:
    """Plan one atomic craft; return new grid/output or None if it cannot craft.

    Each occupied pattern cell consumes one item. The output is a single stack.
    No caller-owned input is mutated. A full/incompatible output leaves all
    81 input cells untouched. This models one craft only, not shift-click.
    """
    cells = _normalize_grid(grid)
    if len(counts) != 9 or any(len(row) != 9 for row in counts):
        raise ValueError("count grid must be exactly 9x9")
    qty = [list(row) for row in counts]
    if any(not isinstance(n, int) or n < 0 for row in qty for n in row):
        raise ValueError("item counts must be non-negative integers")
    for y in range(9):
        for x in range(9):
            if (cells[y][x] is None) != (qty[y][x] == 0):
                raise ValueError("empty item IDs and zero counts must agree")
    if not result_item or result_count <= 0 or output_capacity <= 0:
        raise ValueError("result and output capacity must be positive")
    if output_count < 0 or output_count > output_capacity:
        raise ValueError("invalid existing output count")
    if output_count and output_item != result_item:
        return None
    if output_count + result_count > output_capacity:
        return None

    match = find_extreme_shaped_match(
        cells, pattern, key, tags, allow_mirror=allow_mirror
    )
    if match is None:
        return None
    top, left, is_mirrored = match
    rows = _normalize_pattern(pattern)
    if is_mirrored:
        rows = [row[::-1] for row in rows]

    for py, row in enumerate(rows):
        for px, symbol in enumerate(row):
            if symbol == " ":
                continue
            y, x = top + py, left + px
            qty[y][x] -= 1
            if qty[y][x] == 0:
                cells[y][x] = None

    return cells, qty, result_item, output_count + result_count


def quick_move_stack(
    source_item: str,
    source_count: int,
    target_items: Sequence[str | None],
    target_counts: Sequence[int],
    *,
    max_stack: int = 64,
) -> tuple[int, list[str | None], list[int]] | None:
    """Offline shift-transfer primitive: merge compatible stacks, then fill empties.

    Returns remaining source count and copied target arrays. Returns None when
    no item can move or inputs are invalid. The source is considered consumed
    by the caller only after this returned plan is committed.
    """
    if not source_item or source_count <= 0 or max_stack <= 0:
        raise ValueError("source item, count and stack limit must be positive")
    if len(target_items) != len(target_counts):
        raise ValueError("target item/count arrays must have equal length")
    items = list(target_items)
    counts = list(target_counts)
    for item, count in zip(items, counts):
        if not isinstance(count, int) or count < 0 or count > max_stack:
            raise ValueError("target stack count is outside valid limits")
        if (item is None) != (count == 0):
            raise ValueError("empty target item IDs and zero counts must agree")

    remaining = source_count
    # First merge into existing stacks of the same item.
    for index, item in enumerate(items):
        if item == source_item and remaining:
            moved = min(remaining, max_stack - counts[index])
            counts[index] += moved
            remaining -= moved
    # Then place into empty slots.
    for index, item in enumerate(items):
        if item is None and remaining:
            moved = min(remaining, max_stack)
            items[index] = source_item
            counts[index] = moved
            remaining -= moved
    if remaining == source_count:
        return None
    return remaining, items, counts


def quick_move_extreme_table_stack(
    source_kind: str,
    source_item: str,
    source_count: int,
    bench_items: Sequence[str | None],
    bench_counts: Sequence[int],
    player_items: Sequence[str | None],
    player_counts: Sequence[int],
    *,
    max_stack: int = 64,
) -> tuple[int, list[str | None], list[int], list[str | None], list[int]] | None:
    """Plan one directional Extreme Table transfer across its documented slot groups.

    source_kind is 'player', 'bench', or 'result'. Player items route to the
    81-cell bench; bench and result items route to the 36 player slots.
    This is a deterministic safe reference policy, not a bytecode-exact
    reproduction of Forge's transfer ordering.
    """
    if len(bench_items) != 81 or len(bench_counts) != 81:
        raise ValueError("Extreme Table bench must contain exactly 81 slots")
    if len(player_items) != 36 or len(player_counts) != 36:
        raise ValueError("player inventory must contain exactly 36 slots")
    if source_kind == "player":
        destination_items, destination_counts = bench_items, bench_counts
        destination = "bench"
    elif source_kind in ("bench", "result"):
        destination_items, destination_counts = player_items, player_counts
        destination = "player"
    else:
        raise ValueError("source_kind must be 'player', 'bench', or 'result'")

    moved = quick_move_stack(
        source_item, source_count, destination_items, destination_counts,
        max_stack=max_stack,
    )
    if moved is None:
        return None
    remaining, new_items, new_counts = moved
    if destination == "bench":
        return remaining, new_items, new_counts, list(player_items), list(player_counts)
    return remaining, list(bench_items), list(bench_counts), new_items, new_counts


def shift_craft_extreme_shaped(
    grid: Grid,
    counts: Sequence[Sequence[int]],
    player_items: Sequence[str | None],
    player_counts: Sequence[int],
    pattern: Sequence[str],
    key: Mapping[str, Ingredient],
    result_item: str,
    result_count: int,
    *,
    output_capacity: int = 64,
    tags: Mapping[str, Sequence[str]] | None = None,
    allow_mirror: bool = True,
    max_crafts: int = 4096,
) -> tuple[int, list[list[Cell]], list[list[int]], list[str | None], list[int]]:
    """Plan repeated shift-crafting, delivering each full result before consuming.

    Stops when the recipe no longer matches, the player inventory cannot accept
    the complete next result stack, or max_crafts is reached. All inputs are
    copied; each craft and its delivery are committed together in the returned
    plan. This is an offline policy model, not the game's native container.
    """
    cells = _normalize_grid(grid)
    if len(counts) != 9 or any(len(row) != 9 for row in counts):
        raise ValueError("count grid must be exactly 9x9")
    qty = [list(row) for row in counts]
    for y in range(9):
        for x in range(9):
            if not isinstance(qty[y][x], int) or qty[y][x] < 0:
                raise ValueError("item counts must be non-negative integers")
            if (cells[y][x] is None) != (qty[y][x] == 0):
                raise ValueError("empty item IDs and zero counts must agree")
    if len(player_items) != 36 or len(player_counts) != 36:
        raise ValueError("player inventory must contain exactly 36 slots")
    if result_count <= 0 or output_capacity <= 0 or max_crafts <= 0:
        raise ValueError("result count, capacity and max_crafts must be positive")

    p_items = list(player_items)
    p_counts = list(player_counts)
    # Validate player inventory even when no recipe can be crafted.
    for item, count in zip(p_items, p_counts):
        if not isinstance(count, int) or count < 0 or count > output_capacity:
            raise ValueError("player stack count is outside valid limits")
        if (item is None) != (count == 0):
            raise ValueError("empty player item IDs and zero counts must agree")

    crafted = 0
    while crafted < max_crafts:
        match = find_extreme_shaped_match(
            cells, pattern, key, tags, allow_mirror=allow_mirror
        )
        if match is None:
            break
        delivery = quick_move_stack(
            result_item, result_count, p_items, p_counts,
            max_stack=output_capacity,
        )
        if delivery is None or delivery[0] != 0:
            break
        # Craft and delivery are both possible: commit both to local copies.
        next_state = craft_extreme_shaped_once(
            cells, qty, pattern, key, result_item, result_count,
            output_capacity=output_capacity, tags=tags,
            allow_mirror=allow_mirror,
        )
        if next_state is None:
            break
        cells, qty, _, _ = next_state
        _, p_items, p_counts = delivery
        crafted += 1

    return crafted, cells, qty, p_items, p_counts


EXTREME_TABLE_STATE_VERSION = 1


def snapshot_extreme_table(grid: Grid, counts: Sequence[Sequence[int]]) -> dict:
    """Create a versioned JSON-safe snapshot of the 81-cell bench state."""
    cells = _normalize_grid(grid)
    if len(counts) != 9 or any(len(row) != 9 for row in counts):
        raise ValueError("count grid must be exactly 9x9")
    qty = [list(row) for row in counts]
    for y in range(9):
        for x in range(9):
            count = qty[y][x]
            item = cells[y][x]
            if not isinstance(count, int) or count < 0:
                raise ValueError("item counts must be non-negative integers")
            if (item is None) != (count == 0):
                raise ValueError("empty item IDs and zero counts must agree")
    return {
        "schema_version": EXTREME_TABLE_STATE_VERSION,
        "width": 9,
        "height": 9,
        "items": cells,
        "counts": qty,
    }


def restore_extreme_table(payload: Mapping[str, object]) -> tuple[list[list[Cell]], list[list[int]]]:
    """Restore a validated snapshot; rejects unknown versions and malformed data."""
    if not isinstance(payload, Mapping):
        raise ValueError("snapshot must be an object")
    if payload.get("schema_version") != EXTREME_TABLE_STATE_VERSION:
        raise ValueError("unsupported Extreme Table snapshot version")
    if payload.get("width") != 9 or payload.get("height") != 9:
        raise ValueError("snapshot dimensions must be 9x9")
    raw_items = payload.get("items")
    raw_counts = payload.get("counts")
    if not isinstance(raw_items, list) or not isinstance(raw_counts, list):
        raise ValueError("snapshot items and counts must be arrays")
    cells = _normalize_grid(raw_items)
    if len(raw_counts) != 9 or any(not isinstance(row, list) or len(row) != 9 for row in raw_counts):
        raise ValueError("snapshot counts must be a 9x9 array")
    qty = [list(row) for row in raw_counts]
    for y in range(9):
        for x in range(9):
            count = qty[y][x]
            item = cells[y][x]
            if not isinstance(count, int) or count < 0:
                raise ValueError("snapshot counts must be non-negative integers")
            if (item is None) != (count == 0):
                raise ValueError("snapshot item IDs and counts are inconsistent")
    return cells, qty
