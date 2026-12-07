# Cookie Cats: Player Retention Analysis

This project compares day 1 and day 7 player retention in two versions of Cookie Cats. In one version the gate is placed at level 30, and in the other it is placed at level 40. The dataset contains 90,189 players.

## Retention results

All players are included, even those who played no rounds. Retention is calculated from the number of returning players in each group.

| Measure | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Players | 44,700 | 45,489 |
| Returned after one day | 20,034 (44.82%) | 20,119 (44.23%) |
| Returned after seven days | 8,502 (19.02%) | 8,279 (18.20%) |

![Day 1 and day 7 retention with 95% confidence intervals](docs/results/retention_rates.jpg)

Moving the gate from level 30 to 40 is associated with lower observed retention on both days. The difference is clearer on day 7.

| Endpoint | Gate 40 minus Gate 30 | Pointwise 95% interval | Holm-adjusted p-value |
| --- | ---: | ---: | ---: |
| Day 1 | -0.59 pp | -1.24 to +0.06 pp | 0.0744 |
| Day 7 | -0.82 pp | -1.33 to -0.31 pp | 0.0031 |

![Estimated retention differences and confidence intervals](docs/results/retention_effects.jpg)

The day 7 difference corresponds to about 8 fewer returning players per 1,000 assigned to Gate 40, or a 4.31% relative decrease. The day 1 interval includes zero. Neither interval establishes that the loss exceeds an illustrative minimum meaningful difference of 0.5 percentage points.

## Checking the experiment

The groups contain 44,700 and 45,489 players. If the intended allocation was 50/50, the observed split differs from that target (exact binomial p = 0.0087). The dataset does not document the intended allocation, so this is a check on an assumption rather than evidence of a confirmed assignment fault. Assignment and logging should be checked before using the retention estimates to make a rollout decision.

Player IDs are unique and the required columns contain no missing values. The script rejects duplicate IDs, unknown versions, invalid retention flags and negative game-round counts.

## Gameplay

| Measure | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Zero rounds | 1,937 | 2,057 |
| Median rounds | 17 | 16 |
| Mean rounds | 52.46 | 51.30 |
| Mean with rounds capped at 1,000 | 50.95 | 50.85 |
| Maximum rounds | 49,854 | 2,640 |

![Share of players reaching different game-round counts](docs/results/gameplay_distribution.jpg)

The two gameplay distributions are close. The Gate 30 mean is influenced by a particularly large recorded value of 49,854 rounds. Capping at 1,000 provides a descriptive sensitivity check without removing players from the retention analysis. Game rounds are measured after assignment and are not used to filter the primary comparison.

## Run the analysis

```bash
python -m pip install -r requirements.txt
python -m unittest -v test_retention
python retention.py
```

The output directory contains aggregate statistics in `metrics.json` and three charts. Use `--source` and `--output` to change the input and output paths. Set `--expected-treatment-share` to the planned Gate 40 allocation if known, and `--practical-margin-pp` to an appropriate minimum meaningful difference.

## Statistical method

Group retention intervals use the Wilson score method. Absolute differences use Newcombe's hybrid score interval. The two-sided tests use pooled binomial standard errors based on observed player counts. Holm adjustment covers the two retention endpoints; the reported confidence intervals are pointwise, not simultaneous.

The experiment's original assignment plan, eligibility rules and prespecified outcome priorities are not included in the source file. No causal rollout decision is claimed.

[Automated tests and generated results](https://github.com/LeonardLeo/Enhancing-Player-Retention-through-AB-Testing-in-Cookie-Cats-Mobile-Game/actions/runs/47887982486)
