# LootLab 🎲

LootLab is a lightweight, dependency-free Python command-line tool for simulating video-game loot drops and exploring probability through statistical analysis.

It compares simulated outcomes with theoretical probabilities and provides tools to understand drop chances across multiple attempts.

**LootLab is an educational probability simulator. It does not connect to games, use real money, or predict real-world outcomes.**

## Features

- Simulate any number of loot drops.
- Five built-in rarity tiers.
- Load custom rarity tables from CSV files.
- Compare observed results with expected probabilities.
- Reproduce simulations using random seeds.
- Export simulation summaries to CSV.
- Calculate the probability of at least one successful drop.
- Analyze individual rarity tiers.
- Calculate expected attempts until the first success.
- Generate probability tables for different attempt counts.
- Compare theoretical probability with repeated simulation trials.
- Automated tests using Python's built-in `unittest` framework.

## Requirements

- Python 3.10 or newer.
- No third-party packages required.

## Installation

Clone the repository:

```bash
git clone https://github.com/auz00m/lootlab.git
cd lootlab
```

## Basic Usage

Run a default simulation:

```bash
python lootlab.py
```

Simulate 10,000 drops:

```bash
python lootlab.py --number 10000
```

Reproduce the same simulation:

```bash
python lootlab.py --number 1000 --seed 42
```

Export the simulation summary:

```bash
python lootlab.py --number 5000 --seed 42 --csv results.csv
```

## Default Drop Table

| Rarity | Probability |
|---|---:|
| Common | 60% |
| Uncommon | 25% |
| Rare | 10% |
| Epic | 4% |
| Legendary | 1% |
| **Total** | **100%** |

## Custom Rarity Tables

LootLab supports custom probability tables through CSV files.

Create a file named `custom_table.csv`:

```csv
rarity,probability
Basic,70
Advanced,20
Expert,8
Master,2
```

The CSV file must contain:

- `rarity`: The name of the rarity tier.
- `probability`: Its probability as a percentage.

All probabilities must be finite, non-negative numbers and total exactly 100%.

Run a simulation using your custom table:

```bash
python lootlab.py --number 10000 --seed 42 --table custom_table.csv
```

Export results using a custom table:

```bash
python lootlab.py --number 10000 --seed 42 --table custom_table.csv --csv results.csv
```

## Probability Analysis

LootLab calculates the probability of receiving at least one successful drop over a specified number of attempts.

### General probability analysis

Calculate the chance of receiving at least one drop with a 2% probability over 100 attempts:

```bash
python lootlab.py --analyze 2 --attempts 100
```

### Analyze a specific rarity

```bash
python lootlab.py --analyze-rarity Legendary --attempts 100
```

Custom rarity table:

```bash
python lootlab.py --analyze-rarity Master --attempts 100 --table custom_table.csv
```

The analysis reports:

- Drop chance.
- Number of attempts.
- Chance of at least one successful drop.
- Chance of zero successful drops.

The calculation uses:

\[
P(\text{at least one})=1-(1-p)^n
\]

Where:

- \(p\) is the drop probability expressed as a decimal.
- \(n\) is the number of independent attempts.

## Expected Attempts

Calculate the expected number of attempts until the first successful drop.

For a 1% Legendary drop chance:

```bash
python lootlab.py --expected-attempts Legendary
```

For a custom rarity:

```bash
python lootlab.py --expected-attempts Master --table custom_table.csv
```

The calculation uses:

\[
E(X)=\frac{1}{p}
\]

Where \(p\) is the probability expressed as a decimal.

For example, a 1% probability has an expected waiting time of 100 attempts.

**Note:** Expected attempts describes a long-run average, not a guarantee. A successful drop is not guaranteed after that number of attempts.

## Probability Table

Generate a table showing the probability of receiving at least one successful drop across different attempt counts.

```bash
python lootlab.py --probability-table Legendary
```

Custom rarity:

```bash
python lootlab.py --probability-table Master --table custom_table.csv
```

Example output for a 1% Legendary drop chance:

| Attempts | Probability |
|---:|---:|
| 1 | 1.00% |
| 10 | 9.56% |
| 25 | 22.22% |
| 50 | 39.50% |
| 100 | 63.40% |
| 500 | 99.34% |

This makes it easier to compare how the cumulative probability changes as the number of attempts increases.

## Theoretical vs Simulated Probability

LootLab can compare the theoretical probability of receiving at least one successful drop with the results of repeated simulation trials.

Example:

```bash
python lootlab.py --compare Legendary --attempts 100 --trials 1000 --seed 42
```

Using a custom rarity table:

```bash
python lootlab.py --compare Master --attempts 100 --trials 5000 --table custom_table.csv --seed 42
```

Each trial simulates the specified number of attempts.

The comparison reports:

- **Attempts per trial:** Number of attempts in each trial.
- **Total trials:** Number of repeated trials.
- **Successful trials:** Trials containing at least one successful drop.
- **Theoretical probability:** Probability calculated mathematically.
- **Simulated probability:** Percentage of successful trials.
- **Difference:** Absolute difference between theoretical and simulated percentages, in percentage points.

The simulated result may differ from the theoretical result because of randomness. Increasing the number of trials generally provides a more stable estimate.

## Understanding Simulation Results

- **Drop chance:** Configured probability of a rarity.
- **Observed:** Number of times a rarity appeared.
- **Observed %:** Its percentage of all simulated drops.
- **Expected:** Average number of appearances implied by the configured probability.

Observed results will usually differ from expected counts because simulations involve randomness.

## Run Tests

Run the automated test suite:

```bash
python -m unittest -v
```

The project currently contains 33 automated tests.

## Project Structure

```text
lootlab/
├── lootlab.py
├── test_lootlab.py
├── custom_table.csv
├── README.md
├── LICENSE
└── .gitignore
```

## Roadmap

- [x] Initial command-line simulator
- [x] Observed versus expected summary
- [x] CSV export
- [x] Automated tests
- [x] Custom rarity tables
- [x] Probability analysis
- [x] Expected attempts analysis
- [x] Probability tables
- [x] Repeated-trial probability comparison
- [ ] Optional graphical interface

## Contributing

Bug reports and focused improvements are welcome.

When reporting a bug, include your Python version, the command used, and the steps needed to reproduce the issue.

## License

MIT License. See [LICENSE](LICENSE).