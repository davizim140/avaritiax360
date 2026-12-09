"""Pure reference matcher for Avaritia's 9x9 Extreme Shaped recipes.

This is an offline behavioral model, not a ConsoleCraft runtime integration.
Grid cells are item-id strings or None/"" for empty cells. Ingredients may be
an item id, a list of item ids, {"item": id}, or {"tag": tag_id}. Tag values
are expanded by the caller and supplied in the tags mapping.
"""
from __future__ import annotations

from typing import Mapping, Sequence

Cell = str | None
Ingredient = str | Sequence[str] | Mapping[str, str]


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


def _normalize_grid(grid: Sequence[Sequence[Cell]]) -> list[list[Cell]]:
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


def matches_extreme_shaped(
    grid: Sequence[Sequence[Cell]],
    pattern: Sequence[str],
    key: Mapping[str, Ingredient],
    tags: Mapping[str, Sequence[str]] | None = None,
    *,
    allow_mirror: bool = True,
) -> bool:
    """Return whether a compact shaped pattern fits anywhere in a 9x9 grid.

    Empty spaces inside the pattern and all cells outside its footprint must
    also be empty. The compact source pattern is not artificially padded in
    the serialized catalog; padding happens only during matching.
    """
    cells = _normalize_grid(grid)
    rows = _normalize_pattern(pattern)
    tag_map = tags or {}
    height, width = len(rows), len(rows[0])

    for symbol in set("".join(rows)) - {" "}:
        if symbol not in key:
            raise ValueError(f"pattern symbol {symbol!r} has no ingredient in key")

    variants = [rows]
    if allow_mirror:
        mirrored = [row[::-1] for row in rows]
        if mirrored != rows:
            variants.append(mirrored)

    for variant in variants:
        for top in range(10 - height):
            for left in range(10 - width):
                matched = True
                for y in range(9):
                    for x in range(9):
                        py, px = y - top, x - left
                        if 0 <= py < height and 0 <= px < width:
                            symbol = variant[py][px]
                            expected = key.get(symbol) if symbol != " " else None
                            actual = cells[y][x]
                            if symbol == " ":
                                if actual is not None:
                                    matched = False
                            elif not _ingredient_matches(actual, expected, tag_map):
                                matched = False
                        elif cells[y][x] is not None:
                            matched = False
                        if not matched:
                            break
                    if not matched:
                        break
                if matched:
                    return True
    return False
