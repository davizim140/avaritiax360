import unittest

from tools.machine_reference_model import (
    CollectorState, CompressorState, collector_tick,
    compressor_complete, restore, snapshot,
)


class CollectorTests(unittest.TestCase):
    def test_default_cycle_matches_verified_source_limit(self):
        state = CollectorState()
        for _ in range(7110):
            state = collector_tick(state)
        self.assertEqual(state, CollectorState(stored=0, progress=7110))
        state = collector_tick(state)
        self.assertEqual(state, CollectorState(stored=1, progress=0))

    def test_speed_setting_uses_integer_division(self):
        state = CollectorState()
        for _ in range(3555):
            state = collector_tick(state, speed=2)
        self.assertEqual(state, CollectorState(stored=1, progress=0))

    def test_full_output_pauses_without_losing_progress(self):
        state = CollectorState(stored=64, progress=7100)
        self.assertEqual(collector_tick(state), state)

    def test_output_never_exceeds_slot_capacity(self):
        state = CollectorState(stored=63, progress=7110)
        result = collector_tick(state)
        self.assertEqual(result, CollectorState(stored=64, progress=0))

    def test_invalid_speed_is_rejected(self):
        with self.assertRaises(ValueError):
            collector_tick(CollectorState(), speed=0)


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
