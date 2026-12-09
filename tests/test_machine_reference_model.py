import unittest

from tools.machine_reference_model import (
    CollectorState, CompressorState, collector_tick,
    compressor_complete, restore, snapshot,
)


class CollectorTests(unittest.TestCase):
    def test_output_capacity_pauses_collection(self):
        state = CollectorState(stored=10, progress=7)
        self.assertEqual(
            collector_tick(state, rate_units=3, output_capacity=10),
            state,
        )

    def test_collection_never_exceeds_capacity(self):
        result = collector_tick(
            CollectorState(stored=8), rate_units=5, output_capacity=10
        )
        self.assertEqual(result.stored, 10)

    def test_rate_must_be_explicit_and_positive(self):
        with self.assertRaises(ValueError):
            collector_tick(CollectorState(), rate_units=0, output_capacity=10)


class CompressorTests(unittest.TestCase):
    def test_insufficient_input_changes_nothing(self):
        state = CompressorState(input_count=2, output_count=1, progress=4)
        result = compressor_complete(
            state, input_required=3, output_produced=1, output_capacity=8
        )
        self.assertEqual(result, state)

    def test_full_output_changes_nothing(self):
        state = CompressorState(input_count=3, output_count=8, progress=9)
        result = compressor_complete(
            state, input_required=3, output_produced=1, output_capacity=8
        )
        self.assertEqual(result, state)

    def test_recipe_consumption_and_output_are_atomic(self):
        result = compressor_complete(
            CompressorState(input_count=5, output_count=2, progress=9),
            input_required=3, output_produced=1, output_capacity=8,
        )
        self.assertEqual(result, CompressorState(2, 3, 0))


class PersistenceContractTests(unittest.TestCase):
    def test_state_round_trip(self):
        original = CompressorState(input_count=6, output_count=2, progress=17)
        restored = restore(CompressorState, snapshot(original))
        self.assertEqual(restored, original)


if __name__ == "__main__":
    unittest.main()
