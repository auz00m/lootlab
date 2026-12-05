#!/usr/bin/env python3
"""LootLab: a small, educational loot-drop probability simulator."""

from __future__ import annotations

import argparse
import csv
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
    if any(value < 0 for value in probabilities.values()):
        raise ValueError("Probabilities cannot be negative.")
    total = sum(probabilities.values())
    if abs(total - 100.0) > 1e-9:
        raise ValueError(f"Probabilities must total 100%; current total is {total:g}%.")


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
    parser.add_argument("-n", "--number", type=int, default=1000,
                        help="number of drops to simulate (default: 1000)")
    parser.add_argument("--seed", type=int, default=None,
                        help="optional random seed for repeatable results")
    parser.add_argument("--csv", type=Path, default=None,
                        help="optional path for exporting the summary as CSV")
    args = parser.parse_args()

    try:
        outcomes = simulate_drops(args.number, seed=args.seed)
        rows = summarize_drops(outcomes)

        print(f"\nLootLab — {len(outcomes):,} simulated drops")
        print("-" * 76)
        print(f"{'Rarity':<13}{'Drop chance':>14}{'Observed':>12}{'Observed %':>14}{'Expected':>13}")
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
        print("Note: observed results vary between simulations; expected counts are averages.")

        if args.csv:
            save_csv(rows, args.csv)
            print(f"\nSummary exported to: {args.csv.resolve()}")

    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
