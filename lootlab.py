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

def expected_attempts(probability: float) -> float:
    """Calculate the expected attempts until the first success."""
    if not math.isfinite(probability) or not 0 <= probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")

    if probability == 0:
        raise ValueError(
            "Expected attempts are undefined for a zero-percent chance."
        )

    return 100 / probability

def probability_table(
    probability: float,
    attempt_counts: list[int],
) -> list[dict[str, float | int]]:
    """Calculate the chance of at least one success at different attempt counts."""
    if not math.isfinite(probability) or not 0 <= probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")

    if not attempt_counts:
        raise ValueError("At least one attempt count is required.")

    if any(not isinstance(count, int) or count < 1 for count in attempt_counts):
        raise ValueError("All attempt counts must be positive integers.")

    return [
        {
            "attempts": count,
            "probability_percent": probability_at_least_one(
                probability,
                count,
            ),
        }
        for count in attempt_counts
    ]


def compare_probability(
    probability: float,
    attempts: int,
    trials: int = 1000,
    seed: int | None = None,
) -> dict[str, float | int]:
    """Compare theoretical and observed probability across repeated trials."""

    if not isinstance(attempts, int) or attempts < 1:
        raise ValueError("Attempts must be a positive integer.")

    if not isinstance(trials, int) or trials < 1:
        raise ValueError("Trials must be a positive integer.")

    theoretical = probability_at_least_one(probability, attempts)

    rng = random.Random(seed)
    successful_trials = 0

    for _ in range(trials):
        outcomes = simulate_drops(
            attempts,
            probabilities={
                "Target": probability,
                "Other": 100 - probability,
            },
            seed=rng.randint(0, 2**32 - 1),
        )

        if "Target" in outcomes:
            successful_trials += 1

    observed = (successful_trials / trials) * 100

    return {
        "attempts": attempts,
        "trials": trials,
        "successful_trials": successful_trials,
        "theoretical_percent": theoretical,
        "simulated_percent": observed,
        "difference": abs(theoretical - observed),
    }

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
        "--trials",
        type=int,
        default=1000,
        help="number of independent simulation trials (default: 1000)",
    )

    parser.add_argument(
        "--analyze-rarity",
        type=str,
        default=None,
        help="analyze a specific rarity using its configured drop chance",
    )

    parser.add_argument(
        "--expected-attempts",
        type=str,
        default=None,
        help="calculate expected attempts until a specific rarity drops",
    )

    parser.add_argument(
        "--probability-table",
        type=str,
        default=None,
        help="show probability of at least one drop across different attempt counts",
    )

    parser.add_argument(
        "--compare",
        type=str,
        default=None,
        help="compare theoretical and simulated probability for a specific rarity",
    )

    args = parser.parse_args()

    if (
        args.analyze_rarity is not None
        or args.analyze is not None
        or args.expected_attempts is not None
        or args.probability_table is not None
        or args.compare is not None
    ):
        try:
            probabilities = (
                load_probability_table(args.table)
                if args.table
                else RARITIES
            )

            if args.compare is not None:
                rarity_name = args.compare

                if rarity_name not in probabilities:
                    raise ValueError(
                        f"Rarity '{rarity_name}' not found in the selected table."
                    )

                result = compare_probability(
                    probabilities[rarity_name],
                    args.attempts,
                    args.trials,
                    args.seed,
                )

                print("\nProbability Comparison")
                print("----------------------------------------")
                print(f"Rarity:                  {rarity_name}")
                print(f"Drop chance:             {probabilities[rarity_name]:.2f}%")
                print(f"Attempts per trial:      {result['attempts']}")
                print(f"Total trials:            {result['trials']}")
                print(f"Successful trials:       {result['successful_trials']}")
                print(f"Theoretical probability: {result['theoretical_percent']:.2f}%")
                print(f"Observed probability:    {result['simulated_percent']:.2f}%")
                print(f"Difference:              {result['difference']:.2f} percentage points")

            elif args.expected_attempts is not None:
                rarity_name = args.expected_attempts

                if rarity_name not in probabilities:
                    raise ValueError(
                        f"Rarity '{rarity_name}' not found in the selected table."
                    )

                drop_chance = probabilities[rarity_name]
                result = expected_attempts(drop_chance)

                print("\nExpected Attempts Analysis")
                print("-" * 35)
                print(f"Rarity:                  {rarity_name}")
                print(f"Drop chance:             {drop_chance:.2f}%")
                print(f"Expected attempts:       {result:.2f}")

            elif args.probability_table is not None:
                rarity_name = args.probability_table

                if rarity_name not in probabilities:
                    raise ValueError(
                        f"Rarity '{rarity_name}' not found in the selected table."
                    )

                drop_chance = probabilities[rarity_name]

                results = probability_table(
                    drop_chance,
                    [1, 10, 25, 50, 100, 500],
                )

                print("\nProbability Table")
                print("-" * 45)
                print(f"Rarity: {rarity_name}")
                print(f"Drop chance: {drop_chance:.2f}%")
                print("-" * 45)
                print(f"{'Attempts':<15}{'Probability':>20}")
                print("-" * 45)

                for row in results:
                    print(
                        f"{row['attempts']:<15,}"
                        f"{row['probability_percent']:>19.2f}%"
                    )

            else:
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
