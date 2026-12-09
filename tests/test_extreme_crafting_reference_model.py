import unittest

from tools.extreme_crafting_reference_model import matches_extreme_shaped


def empty_grid():
    return [[None for _ in range(9)] for _ in range(9)]


def put(grid, pattern, top, left, mapping):
    for y, row in enumerate(pattern):
        for x, symbol in enumerate(row):
            if symbol != " ":
                grid[top + y][left + x] = mapping[symbol]


class ExtremeCraftingMatcherTests(unittest.TestCase):
    def test_compact_pattern_matches_centered_in_9x9(self):
        grid = empty_grid()
        put(grid, ["AB", "BA"], 3, 3, {"A": "avaritia:a", "B": "avaritia:b"})
        self.assertTrue(matches_extreme_shaped(grid, ["AB", "BA"], {"A": "avaritia:a", "B": "avaritia:b"}))

    def test_pattern_can_match_at_top_left(self):
        grid = empty_grid()
        put(grid, ["ABC"], 0, 0, {"A": "a", "B": "b", "C": "c"})
        self.assertTrue(matches_extreme_shaped(grid, ["ABC"], {"A": "a", "B": "b", "C": "c"}))

    def test_pattern_can_match_at_bottom_right(self):
        grid = empty_grid()
        put(grid, ["AB", "CD"], 7, 7, {"A": "a", "B": "b", "C": "c", "D": "d"})
        self.assertTrue(matches_extreme_shaped(grid, ["AB", "CD"], {"A": "a", "B": "b", "C": "c", "D": "d"}))

    def test_horizontal_mirror_is_supported(self):
        grid = empty_grid()
        put(grid, ["AB"], 4, 2, {"A": "b", "B": "a"})
        self.assertTrue(matches_extreme_shaped(grid, ["AB"], {"A": "a", "B": "b"}))

    def test_mirror_can_be_disabled(self):
        grid = empty_grid()
        put(grid, ["AB"], 4, 2, {"A": "b", "B": "a"})
        self.assertFalse(matches_extreme_shaped(grid, ["AB"], {"A": "a", "B": "b"}, allow_mirror=False))

    def test_tag_ingredient_expansion(self):
        grid = empty_grid()
        grid[2][5] = "minecraft:iron_ingot"
        self.assertTrue(matches_extreme_shaped(
            grid, ["X"], {"X": {"tag": "forge:ingots/iron"}},
            {"forge:ingots/iron": ["minecraft:iron_ingot", "other:iron_ingot"]}))

    def test_alternative_item_ids(self):
        grid = empty_grid()
        grid[2][5] = "other:steel"
        self.assertTrue(matches_extreme_shaped(grid, ["X"], {"X": ["mod:steel", "other:steel"]}))

    def test_extra_item_outside_pattern_rejects_match(self):
        grid = empty_grid()
        grid[4][4] = "a"
        grid[0][0] = "unexpected"
        self.assertFalse(matches_extreme_shaped(grid, ["A"], {"A": "a"}))

    def test_non_empty_cell_in_pattern_space_rejects_match(self):
        grid = empty_grid()
        grid[4][4] = "a"
        grid[4][5] = "unexpected"
        self.assertFalse(matches_extreme_shaped(grid, ["A "], {"A": "a"}))

    def test_missing_key_symbol_is_rejected(self):
        with self.assertRaises(ValueError):
            matches_extreme_shaped(empty_grid(), ["Z"], {})

    def test_invalid_grid_dimensions_are_rejected(self):
        with self.assertRaises(ValueError):
            matches_extreme_shaped([[None] * 8 for _ in range(9)], ["A"], {"A": "a"})

    def test_pattern_larger_than_grid_is_rejected(self):
        with self.assertRaises(ValueError):
            matches_extreme_shaped(empty_grid(), ["A" * 10], {"A": "a"})


if __name__ == "__main__":
    unittest.main()
