import unittest

from tools.extreme_crafting_reference_model import craft_extreme_shaped_once, matches_extreme_shaped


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



class ExtremeCraftingTransactionTests(unittest.TestCase):
    def make_inventory(self, pattern, mapping, stack_count=1, top=3, left=3):
        grid = empty_grid()
        counts = [[0 for _ in range(9)] for _ in range(9)]
        for y, row in enumerate(pattern):
            for x, symbol in enumerate(row):
                if symbol != " ":
                    grid[top + y][left + x] = mapping[symbol]
                    counts[top + y][left + x] = stack_count
        return grid, counts

    def test_success_consumes_one_per_occupied_cell_and_adds_result(self):
        pattern = ["AB", " A"]
        key = {"A": "item:a", "B": "item:b"}
        grid, counts = self.make_inventory(pattern, {"A": "item:a", "B": "item:b"}, 3)
        result = craft_extreme_shaped_once(grid, counts, pattern, key, "avaritia:infinity_ingot", 1)
        self.assertIsNotNone(result)
        new_grid, new_counts, output_item, output_count = result
        self.assertEqual((output_item, output_count), ("avaritia:infinity_ingot", 1))
        self.assertEqual([new_counts[3][3], new_counts[3][4], new_counts[4][4]], [2, 2, 2])
        self.assertEqual(new_grid[3][3], "item:a")

    def test_last_item_clears_cell(self):
        grid, counts = self.make_inventory(["AB"], {"A": "a", "B": "b"})
        result = craft_extreme_shaped_once(grid, counts, ["AB"], {"A": "a", "B": "b"}, "out", 1)
        self.assertIsNone(result[0][3][3])
        self.assertEqual(result[1][3][3], 0)

    def test_compatible_output_stack_merges(self):
        grid, counts = self.make_inventory(["A"], {"A": "a"})
        result = craft_extreme_shaped_once(grid, counts, ["A"], {"A": "a"}, "out", 4,
                                           output_item="out", output_count=5)
        self.assertEqual((result[2], result[3]), ("out", 9))

    def test_incompatible_output_does_not_consume(self):
        grid, counts = self.make_inventory(["A"], {"A": "a"})
        self.assertIsNone(craft_extreme_shaped_once(
            grid, counts, ["A"], {"A": "a"}, "out", 1,
            output_item="other", output_count=1))
        self.assertEqual((grid[3][3], counts[3][3]), ("a", 1))

    def test_overflow_does_not_consume(self):
        grid, counts = self.make_inventory(["A"], {"A": "a"})
        self.assertIsNone(craft_extreme_shaped_once(
            grid, counts, ["A"], {"A": "a"}, "out", 2,
            output_item="out", output_count=63, output_capacity=64))
        self.assertEqual(counts[3][3], 1)

    def test_no_match_does_not_consume(self):
        grid, counts = self.make_inventory(["A"], {"A": "wrong"})
        self.assertIsNone(craft_extreme_shaped_once(
            grid, counts, ["A"], {"A": "expected"}, "out", 1))
        self.assertEqual((grid[3][3], counts[3][3]), ("wrong", 1))

    def test_inputs_are_not_mutated(self):
        grid, counts = self.make_inventory(["A"], {"A": "a"}, 2)
        original_grid = [row[:] for row in grid]
        original_counts = [row[:] for row in counts]
        craft_extreme_shaped_once(grid, counts, ["A"], {"A": "a"}, "out", 1)
        self.assertEqual(grid, original_grid)
        self.assertEqual(counts, original_counts)

    def test_bad_count_grid_is_rejected(self):
        with self.assertRaises(ValueError):
            craft_extreme_shaped_once(empty_grid(), [[0] * 8 for _ in range(9)],
                                      ["A"], {"A": "a"}, "out", 1)


if __name__ == "__main__":
    unittest.main()
