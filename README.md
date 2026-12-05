
# LootLab 🎲

LootLab is a tiny, dependency-free Python command-line tool for simulating video-game loot drops. It compares the results of a random simulation with theoretical drop probabilities.

**This is an educational probability simulator. It does not connect to games, use real money, or predict real-world outcomes.**

## Features

- Simulate any number of loot drops.
- Use the five default rarity tiers or load a custom rarity table.
- Compare observed counts and percentages with expected counts.
- Use a random seed to reproduce a simulation.
- Export simulation summaries to CSV.
- Validate custom probability tables.
- Run automated tests with Python's built-in `unittest`.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Run

Start a default simulation:

```bash
python lootlab.py
```

Simulate 10,000 drops:

```bash
python lootlab.py --number 10000
```

Repeat the same simulation:

```bash
python lootlab.py --number 1000 --seed 42
```

Export the summary:

```bash
python lootlab.py --number 5000 --seed 42 --csv results.csv
```

## Default drop table

| Rarity | Probability |
|---|---:|
| Common | 60% |
| Uncommon | 25% |
| Rare | 10% |
| Epic | 4% |
| Legendary | 1% |
| **Total** | **100%** |

## Custom rarity tables

LootLab supports custom probability tables through CSV files.

Create a CSV file named `custom_table.csv`:

```csv
rarity,probability
Basic,70
Advanced,20
Expert,8
Master,2
```

The file must contain:

- `rarity`: The name of the rarity tier.
- `probability`: Its probability as a percentage.

All probabilities must be finite, non-negative numbers and total exactly 100%.

Run the simulation using your custom table:

```bash
python lootlab.py --number 10000 --seed 42 --table custom_table.csv
```

You can combine custom tables with CSV summary exports:

```bash
python lootlab.py --number 10000 --seed 42 --table custom_table.csv --csv results.csv
```

## Understanding the results

- **Drop chance:** The configured probability of a rarity.
- **Observed:** The number of times that rarity appeared.
- **Observed %:** Its percentage of all simulated drops.
- **Expected:** The average number of appearances implied by the configured probability.

Observed results will usually differ from expected counts because simulations involve randomness.

## Run tests

```bash
python -m unittest -v
```

## Project structure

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

- [x] First working command-line simulator
- [x] Observed versus expected summary
- [x] CSV export
- [x] Automated tests
- [x] Custom rarity tables
- [ ] Probability-of-at-least-one calculations
- [ ] Optional graphical interface

## Contributing

Bug reports and focused improvements are welcome. Please include the Python version and steps to reproduce a bug.

## License

MIT. See [LICENSE](LICENSE).
