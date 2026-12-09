import unittest

from tools.extreme_crafting_reference_model import (
    craft_extreme_shaped_once,
    matches_extreme_shaped,
    quick_move_stack,
    quick_move_extreme_table_stack,
    shift_craft_extreme_shaped,
    snapshot_extreme_table,
    restore_extreme_table,
)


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



class QuickMoveTransferTests(unittest.TestCase):
    def test_merges_matching_stacks_before_using_empty_slots(self):
        result = quick_move_stack("iron", 70, ["iron", None, "gold"], [60, 0, 3])
        self.assertEqual(result[0], 2)
        self.assertEqual(result[1], ["iron", "iron", "gold"])
        self.assertEqual(result[2], [64, 64, 3])

    def test_spreads_over_multiple_empty_slots(self):
        result = quick_move_stack("dust", 130, [None, None, None], [0, 0, 0])
        self.assertEqual(result[0], 0)
        self.assertEqual(result[2], [64, 64, 2])

    def test_partial_transfer_when_targets_are_nearly_full(self):
        result = quick_move_stack("iron", 10, ["iron", "gold"], [60, 64])
        self.assertEqual(result[0], 6)
        self.assertEqual(result[2], [64, 64])

    def test_returns_none_when_no_capacity(self):
        self.assertIsNone(quick_move_stack("iron", 5, ["iron"], [64]))

    def test_does_not_mutate_target_arrays(self):
        items, counts = [None, "iron"], [0, 2]
        quick_move_stack("iron", 5, items, counts)
        self.assertEqual(items, [None, "iron"])
        self.assertEqual(counts, [0, 2])

    def test_rejects_inconsistent_empty_slot(self):
        with self.assertRaises(ValueError):
            quick_move_stack("iron", 2, [None], [1])

    def test_rejects_mismatched_arrays(self):
        with self.assertRaises(ValueError):
            quick_move_stack("iron", 2, [None], [])



class ExtremeTableRoutingTests(unittest.TestCase):
    def setUp(self):
        self.bench_items = [None] * 81
        self.bench_counts = [0] * 81
        self.player_items = [None] * 36
        self.player_counts = [0] * 36

    def test_player_stack_routes_to_81_slot_bench(self):
        result = quick_move_extreme_table_stack("player", "iron", 70, self.bench_items, self.bench_counts, self.player_items, self.player_counts)
        self.assertEqual(result[0], 0)
        self.assertEqual(result[1][:2], ["iron", "iron"])
        self.assertEqual(result[2][:2], [64, 6])

    def test_bench_stack_routes_to_36_slot_player_inventory(self):
        bi, bc = self.bench_items[:], self.bench_counts[:]
        bi[80], bc[80] = "dust", 12
        result = quick_move_extreme_table_stack("bench", "dust", 12, bi, bc, self.player_items, self.player_counts)
        self.assertEqual(result[0], 0)
        self.assertEqual(result[3][0], "dust")
        self.assertEqual(result[4][0], 12)

    def test_result_routes_to_player_inventory(self):
        result = quick_move_extreme_table_stack("result", "infinity_ingot", 1, self.bench_items, self.bench_counts, self.player_items, self.player_counts)
        self.assertEqual(result[0], 0)
        self.assertEqual(result[3][0], "infinity_ingot")

    def test_full_destination_does_not_move_result(self):
        items, counts = ["cobble"] * 36, [64] * 36
        self.assertIsNone(quick_move_extreme_table_stack("result", "infinity_ingot", 1, self.bench_items, self.bench_counts, items, counts))

    def test_invalid_group_size_is_rejected(self):
        with self.assertRaises(ValueError):
            quick_move_extreme_table_stack("player", "iron", 1, [None] * 80, [0] * 80, self.player_items, self.player_counts)

    def test_invalid_source_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            quick_move_extreme_table_stack("unknown", "iron", 1, self.bench_items, self.bench_counts, self.player_items, self.player_counts)



class RepeatedShiftCraftTests(unittest.TestCase):
    def make_state(self, ingredient_count):
        grid = empty_grid()
        counts = [[0] * 9 for _ in range(9)]
        grid[4][4] = "gem"
        counts[4][4] = ingredient_count
        return grid, counts

    def test_repeats_until_ingredients_are_exhausted(self):
        grid, counts = self.make_state(3)
        result = shift_craft_extreme_shaped(
            grid, counts, [None] * 36, [0] * 36,
            ["A"], {"A": "gem"}, "infinity_ingot", 1)
        crafted, new_grid, new_counts, player_items, player_counts = result
        self.assertEqual(crafted, 3)
        self.assertIsNone(new_grid[4][4])
        self.assertEqual(new_counts[4][4], 0)
        self.assertEqual(player_items[0], "infinity_ingot")
        self.assertEqual(player_counts[0], 3)

    def test_full_player_inventory_does_not_consume_ingredients(self):
        grid, counts = self.make_state(2)
        items, qty = ["stone"] * 36, [64] * 36
        result = shift_craft_extreme_shaped(
            grid, counts, items, qty, ["A"], {"A": "gem"},
            "infinity_ingot", 1)
        self.assertEqual(result[0], 0)
        self.assertEqual(result[1], grid)
        self.assertEqual(result[2], counts)
        self.assertEqual(result[3], items)
        self.assertEqual(result[4], qty)

    def test_stops_before_next_result_would_overflow(self):
        grid, counts = self.make_state(3)
        items, qty = ["infinity_ingot"] + ["stone"] * 35, [63] + [64] * 35
        result = shift_craft_extreme_shaped(
            grid, counts, items, qty, ["A"], {"A": "gem"},
            "infinity_ingot", 2)
        self.assertEqual(result[0], 0)
        self.assertEqual(result[2][4][4], 3)

    def test_respects_max_crafts_limit(self):
        grid, counts = self.make_state(5)
        result = shift_craft_extreme_shaped(
            grid, counts, [None] * 36, [0] * 36,
            ["A"], {"A": "gem"}, "out", 1, max_crafts=2)
        self.assertEqual(result[0], 2)
        self.assertEqual(result[2][4][4], 3)
        self.assertEqual(result[4][0], 2)

    def test_does_not_mutate_input_inventories(self):
        grid, counts = self.make_state(2)
        original_grid = [row[:] for row in grid]
        original_counts = [row[:] for row in counts]
        player_items, player_counts = [None] * 36, [0] * 36
        shift_craft_extreme_shaped(
            grid, counts, player_items, player_counts,
            ["A"], {"A": "gem"}, "out", 1)
        self.assertEqual(grid, original_grid)
        self.assertEqual(counts, original_counts)
        self.assertEqual(player_items, [None] * 36)
        self.assertEqual(player_counts, [0] * 36)



class ExtremeTablePersistenceTests(unittest.TestCase):
    def test_snapshot_round_trip_preserves_all_81_cells(self):
        grid = empty_grid()
        counts = [[0] * 9 for _ in range(9)]
        grid[0][0], counts[0][0] = "avaritia:infinity_ingot", 2
        grid[8][8], counts[8][8] = "minecraft:diamond", 64
        payload = snapshot_extreme_table(grid, counts)
        restored_grid, restored_counts = restore_extreme_table(payload)
        self.assertEqual(restored_grid, grid)
        self.assertEqual(restored_counts, counts)
        self.assertEqual(payload["schema_version"], 1)

    def test_snapshot_is_independent_from_source_arrays(self):
        grid = empty_grid()
        counts = [[0] * 9 for _ in range(9)]
        grid[3][3], counts[3][3] = "gem", 4
        payload = snapshot_extreme_table(grid, counts)
        grid[3][3], counts[3][3] = None, 0
        self.assertEqual(payload["items"][3][3], "gem")
        self.assertEqual(payload["counts"][3][3], 4)

    def test_restore_rejects_unknown_schema_version(self):
        payload = snapshot_extreme_table(empty_grid(), [[0] * 9 for _ in range(9)])
        payload["schema_version"] = 99
        with self.assertRaises(ValueError):
            restore_extreme_table(payload)

    def test_restore_rejects_wrong_dimensions(self):
        payload = snapshot_extreme_table(empty_grid(), [[0] * 9 for _ in range(9)])
        payload["width"] = 8
        with self.assertRaises(ValueError):
            restore_extreme_table(payload)

    def test_restore_rejects_inconsistent_item_count(self):
        payload = snapshot_extreme_table(empty_grid(), [[0] * 9 for _ in range(9)])
        payload["items"][1][1] = "gem"
        with self.assertRaises(ValueError):
            restore_extreme_table(payload)

    def test_snapshot_rejects_invalid_count_grid(self):
        with self.assertRaises(ValueError):
            snapshot_extreme_table(empty_grid(), [[0] * 8 for _ in range(9)])

if __name__ == "__main__":
    unittest.main()
