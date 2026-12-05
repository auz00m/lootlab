
import tempfile
import unittest
from pathlib import Path

from lootlab import (
    RARITIES,
    load_probability_table,
    probability_at_least_one,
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

    def test_loads_custom_probability_table(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "custom.csv"
            table.write_text(
                "rarity,probability\nBasic,70\nAdvanced,20\nExpert,8\nMaster,2\n",
                encoding="utf-8",
            )
            result = load_probability_table(table)
            self.assertEqual(result, {
                "Basic": 70,
                "Advanced": 20,
                "Expert": 8,
                "Master": 2,
            })

    def test_rejects_duplicate_rarity_names(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "duplicate.csv"
            table.write_text(
                "rarity,probability\nBasic,50\nBasic,50\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_probability_table(table)

    def test_rejects_invalid_csv_probability(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "invalid.csv"
            table.write_text(
                "rarity,probability\nBasic,abc\nMaster,100\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_probability_table(table)

    def test_rejects_custom_table_not_totaling_100(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "wrong_total.csv"
            table.write_text(
                "rarity,probability\nBasic,70\nMaster,20\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_probability_table(table)

    def test_rejects_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "wrong_header.csv"
            table.write_text(
                "name,chance\nBasic,100\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_probability_table(table)

    # Probability analysis tests

    def test_probability_at_least_one(self):
        result = probability_at_least_one(2, 100)
        self.assertAlmostEqual(result, 86.7380, places=3)

    def test_probability_100_percent(self):
        self.assertEqual(probability_at_least_one(100, 10), 100)

    def test_probability_zero_percent(self):
        self.assertEqual(probability_at_least_one(0, 100), 0)

    def test_rejects_invalid_probability_for_analysis(self):
        with self.assertRaises(ValueError):
            probability_at_least_one(120, 10)

    def test_rejects_zero_attempts_for_analysis(self):
        with self.assertRaises(ValueError):
            probability_at_least_one(2, 0)


if __name__ == "__main__":
    unittest.main()
