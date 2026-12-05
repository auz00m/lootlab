import tempfile
import unittest
from pathlib import Path

from lootlab import (
    RARITIES,
    save_csv,
    simulate_drops,
    summarize_drops,
    validate_probabilities,
)


class LootLabTests(unittest.TestCase):
    def test_probabilities_total_100(self):
        validate_probabilities(RARITIES)

    def test_rejects_invalid_probability_total(self):
        with self.assertRaises(ValueError):
            validate_probabilities({"Common": 80, "Rare": 10})

    def test_rejects_negative_probability(self):
        with self.assertRaises(ValueError):
            validate_probabilities({"Common": 110, "Rare": -10})

    def test_seed_makes_simulation_repeatable(self):
        self.assertEqual(simulate_drops(50, seed=7), simulate_drops(50, seed=7))

    def test_simulation_returns_requested_number(self):
        self.assertEqual(len(simulate_drops(125, seed=1)), 125)

    def test_rejects_zero_drops(self):
        with self.assertRaises(ValueError):
            simulate_drops(0)

    def test_summary_counts_and_expected_values(self):
        rows = summarize_drops(["Common", "Common", "Rare"])
        common = next(row for row in rows if row["rarity"] == "Common")
        self.assertEqual(common["observed_count"], 2)
        self.assertEqual(common["expected_count"], 1.8)

    def test_csv_export(self):
        rows = summarize_drops(["Common", "Rare"])
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "summary.csv"
            save_csv(rows, output)
            self.assertTrue(output.exists())
            self.assertIn("rarity", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
