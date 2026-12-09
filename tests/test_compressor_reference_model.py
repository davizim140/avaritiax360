import unittest

from tools.compressor_reference_model import (
    CompressorMachineState, consume_for_cost, emit_recipe_result,
    eject_retained_input, restore, snapshot,
)


class CompressorSourceModelTests(unittest.TestCase):
    def test_consumption_accumulates_cost_and_resets_progress(self):
        state = CompressorMachineState(input_count=5, progress=12)
        result = consume_for_cost(state, required_cost=3, units=2)
        self.assertEqual(result, CompressorMachineState(
            input_count=3, retained_count=2, cost=2, progress=0
        ))

    def test_consumption_never_exceeds_recipe_cost(self):
        state = CompressorMachineState(input_count=10)
        result = consume_for_cost(state, required_cost=3, units=8)
        self.assertEqual(result.input_count, 7)
        self.assertEqual(result.retained_count, 3)
        self.assertEqual(result.cost, 3)

    def test_no_input_does_not_change_state(self):
        state = CompressorMachineState(progress=4)
        self.assertEqual(consume_for_cost(state, required_cost=4), state)

    def test_result_waits_until_cost_is_met(self):
        state = CompressorMachineState(cost=2, retained_count=2)
        self.assertEqual(emit_recipe_result(state, required_cost=3), state)

    def test_full_output_does_not_consume_accumulated_cost(self):
        state = CompressorMachineState(output_count=64, cost=3, retained_count=3)
        self.assertEqual(emit_recipe_result(state, required_cost=3), state)

    def test_result_consumes_cost_and_clears_retained_item_at_zero(self):
        state = CompressorMachineState(cost=3, retained_count=3, output_count=1)
        result = emit_recipe_result(state, required_cost=3, output_count=2)
        self.assertEqual(result, CompressorMachineState(output_count=3))

    def test_surplus_cost_is_retained_for_next_result(self):
        state = CompressorMachineState(cost=5, retained_count=5)
        result = emit_recipe_result(state, required_cost=3)
        self.assertEqual(result.cost, 2)
        self.assertEqual(result.retained_count, 5)

    def test_ejection_reduces_cost_by_transferred_amount(self):
        state = CompressorMachineState(
            retained_count=5, cost=5, ejecting=True, progress=7
        )
        result, moved = eject_retained_input(state, auxiliary_capacity=2)
        self.assertEqual(moved, 2)
        self.assertEqual(result.cost, 3)
        self.assertEqual(result.retained_count, 3)
        self.assertTrue(result.ejecting)

    def test_ejection_finishes_when_cost_reaches_zero(self):
        state = CompressorMachineState(
            retained_count=2, cost=2, ejecting=True
        )
        result, moved = eject_retained_input(state, auxiliary_capacity=8)
        self.assertEqual(moved, 2)
        self.assertEqual(result, CompressorMachineState())

    def test_ejection_does_nothing_when_disabled(self):
        state = CompressorMachineState(retained_count=2, cost=2)
        result, moved = eject_retained_input(state, auxiliary_capacity=8)
        self.assertEqual((result, moved), (state, 0))

    def test_state_round_trip(self):
        state = CompressorMachineState(4, 1, 3, 3, 9, True)
        self.assertEqual(restore(snapshot(state)), state)


if __name__ == "__main__":
    unittest.main()
