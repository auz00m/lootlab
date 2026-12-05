
# LootLab 🎲

LootLab is a tiny, dependency-free Python command-line tool for simulating video-game loot drops. It compares the results of a random simulation with the theoretical drop probabilities.

**This is an educational probability simulator. It does not connect to games, use real money, or predict real-world outcomes.**

## Features

- Simulate any number of loot drops.
- Five configurable rarity tiers in the starter probability table.
- Compare observed counts and percentages with expected counts.
- Use a random seed to reproduce a simulation.
- Export a summary to CSV.
- Run automated tests with Python's built-in `unittest`.

## Requirements

- Python 3.10 or newer
- No third-party packages

## Run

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

The expected count is the average count implied by the probability. A simulation's observed count will usually differ, especially when the number of drops is small.

## Run tests

```bash
python -m unittest -v
```

## Project structure

```text
lootlab/
├── lootlab.py
├── test_lootlab.py
├── README.md
├── LICENSE
└── .gitignore
```

## Roadmap

- [x] First working command-line simulator
- [x] Observed versus expected summary
- [x] CSV export
- [x] Automated tests
- [ ] Allow users to provide a custom drop table
- [ ] Add probability-of-at-least-one calculations
- [ ] Optional graphical interface

## Contributing

Bug reports and focused improvements are welcome. Please include the Python version and steps to reproduce a bug.

## License

MIT. See [LICENSE](LICENSE).
