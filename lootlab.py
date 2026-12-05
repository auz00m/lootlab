#!/usr/bin/env python3
"""LootLab: a small, educational loot-drop probability simulator."""

from __future__ import annotations

import argparse
import csv
import math
import random
from collections import Counter
from pathlib import Path

RARITIES = {
    "Common": 60.0,
    "Uncommon": 25.0,
    "Rare": 10.0,
    "Epic": 4.0,
    "Legendary": 1.0,
}
def validate_probabilities(probabilities: dict[str, float]) -> None:
    if not probabilities:
        raise ValueError("At least one rarity is required.")

    if any(not math.isfinite(value) for value in probabilities.values()):
        raise ValueError("Probabilities must be finite numbers.")

    if any(value < 0 for value in probabilities.values()):
        raise ValueError("Probabilities cannot be negative.")

    total = sum(probabilities.values())

    if abs(total - 100.0) > 1e-9:
        raise ValueError(
            f"Probabilities must total 100%; current total is {total:g}%."
        )

def load_probability_table(source: Path) -> dict[str, float]:
    """Load rarity probabilities from a CSV file."""
    probabilities = {}

    with source.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames or not {"rarity", "probability"}.issubset(reader.fieldnames):
            raise ValueError(
                "CSV must contain 'rarity' and 'probability' columns."
            )

        for line_number, row in enumerate(reader, start=2):
            rarity = (row.get("rarity") or "").strip()
            raw_probability = (row.get("probability") or "").strip()

            if not rarity:
                raise ValueError(f"Missing rarity name on line {line_number}.")

            if rarity in probabilities:
                raise ValueError(f"Duplicate rarity '{rarity}'.")

            try:
                probability = float(raw_probability)
            except ValueError:
                raise ValueError(f"Invalid probability on line {line_number}.")

            if not math.isfinite(probability):
                raise ValueError(f"Probability on line {line_number} must be finite.")

            probabilities[rarity] = probability

    validate_probabilities(probabilities)
    return probabilities
def probability_at_least_one(
    probability: float,
    attempts: int,
) -> float:
    """Calculate the probability of at least one success."""
    if not 0 <= probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")

    if attempts < 1:
        raise ValueError("Attempts must be at least 1.")

    p = probability / 100
    return (1 - (1 - p) ** attempts) * 100

def simulate_drops(
    count: int,
    probabilities: dict[str, float] | None = None,
    seed: int | None = None,
) -> list[str]:
    """Return a list of simulated rarity outcomes."""
    if count < 1:
        raise ValueError("Number of drops must be at least 1.")

    weights = probabilities or RARITIES
    validate_probabilities(weights)

    rng = random.Random(seed)
    names = list(weights)
    values = list(weights.values())
    return rng.choices(names, weights=values, k=count)


def summarize_drops(
    outcomes: list[str],
    probabilities: dict[str, float] | None = None,
) -> list[dict[str, float | int | str]]:
    """Build observed and theoretical results for each rarity."""
    weights = probabilities or RARITIES
    validate_probabilities(weights)
    if not outcomes:
        raise ValueError("Cannot summarize an empty set of drops.")

    counts = Counter(outcomes)
    total = len(outcomes)
    rows = []
    for rarity, chance in weights.items():
        observed = counts[rarity]
        rows.append({
            "rarity": rarity,
            "chance_percent": chance,
            "observed_count": observed,
            "observed_percent": observed / total * 100,
            "expected_count": total * chance / 100,
        })
    return rows


def save_csv(rows: list[dict[str, float | int | str]], destination: Path) -> None:
    if not rows:
        raise ValueError("There are no results to export.")
    with destination.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)




def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simulate game loot drops and compare observed results with probability."
    )

    parser.add_argument(
        "-n", "--number",
        type=int,
        default=1000,
        help="number of drops to simulate (default: 1000)",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="optional random seed for repeatable results",
    )

    parser.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="optional path for exporting the summary as CSV",
    )

    parser.add_argument(
        "--table",
        type=Path,
        default=None,
        help="optional CSV file containing custom rarity probabilities",
    )

    parser.add_argument(
        "--analyze",
        type=float,
        default=None,
        help="calculate the probability of at least one drop (percentage)",
    )

    parser.add_argument(
        "--attempts",
        type=int,
        default=100,
        help="number of attempts for probability analysis (default: 100)",
    )

    parser.add_argument(
        "--analyze-rarity",
        type=str,
        default=None,
        help="analyze a specific rarity using its configured drop chance",
    )

    args = parser.parse_args()

    if args.analyze_rarity is not None or args.analyze is not None:
        try:
            probabilities = (
                load_probability_table(args.table)
                if args.table
                else RARITIES
            )

            if args.analyze_rarity is not None:
                rarity_name = args.analyze_rarity

                if rarity_name not in probabilities:
                    raise ValueError(
                        f"Rarity '{rarity_name}' not found in the selected table."
                    )

                drop_chance = probabilities[rarity_name]
            else:
                drop_chance = args.analyze

            result = probability_at_least_one(
                drop_chance,
                args.attempts,
            )

            print("\nProbability Analysis")
            print("-" * 35)

            if args.analyze_rarity is not None:
                print(f"Rarity:                  {args.analyze_rarity}")

            print(f"Drop chance:             {drop_chance:.2f}%")
            print(f"Number of attempts:      {args.attempts:,}")
            print(f"Chance of at least one:  {result:.2f}%")
            print(f"Chance of zero drops:    {100 - result:.2f}%")

        except (ValueError, OSError) as error:
            parser.error(str(error))

        return

    try:
        probabilities = (
            load_probability_table(args.table)
            if args.table
            else RARITIES
        )

        outcomes = simulate_drops(
            args.number,
            probabilities=probabilities,
            seed=args.seed,
        )

        rows = summarize_drops(
            outcomes,
            probabilities=probabilities,
        )

        print(f"\nLootLab — {len(outcomes):,} simulated drops")
        print("-" * 76)
        print(
            f"{'Rarity':<13}{'Drop chance':>14}"
            f"{'Observed':>12}{'Observed %':>14}{'Expected':>13}"
        )
        print("-" * 76)

        for row in rows:
            print(
                f"{row['rarity']:<13}"
                f"{row['chance_percent']:>13.2f}%"
                f"{row['observed_count']:>12,}"
                f"{row['observed_percent']:>13.2f}%"
                f"{row['expected_count']:>13.1f}"
            )

        print("-" * 76)
        print(
            "Note: observed results vary between simulations; "
            "expected counts are averages."
        )

        if args.csv:
            save_csv(rows, args.csv)
            print(f"\nSummary exported to: {args.csv.resolve()}")

    except (ValueError, OSError) as error:
        parser.error(str(error))




if __name__ == "__main__":
    main()
