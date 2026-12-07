# A/B Testing Player Retention in Cookie Cats

Cookie Cats tested two positions for its first gate, at level 30 and level 40. Using records from 90,189 players, I compared retention after one and seven days, return patterns and the number of rounds played. The main question was whether moving the gate would give players a reason to keep coming back.

![Retention report showing the estimated effects and practical significance controls](docs/screenshots/desktop-retention.jpg)

[Allocation](docs/screenshots/desktop-allocation.jpg) | [Return patterns](docs/screenshots/desktop-patterns.jpg) | [Gameplay](docs/screenshots/desktop-gameplay.jpg)

Mobile views: [Retention](docs/screenshots/mobile-retention.jpg) | [Allocation](docs/screenshots/mobile-allocation.jpg) | [Return patterns](docs/screenshots/mobile-patterns.jpg) | [Gameplay](docs/screenshots/mobile-gameplay.jpg)

## What the experiment shows

| Measure | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Assigned players | 44,700 | 45,489 |
| Day 1 retention | 20,034 (44.82%) | 20,119 (44.23%) |
| Day 7 retention | 8,502 (19.02%) | 8,279 (18.20%) |

For every 1,000 players assigned to Gate 40, roughly eight fewer returned on day 7 than in Gate 30. The difference on day 1 was smaller and was not statistically significant at the 5% level.

| Outcome | Gate 40 minus Gate 30 | 95% confidence interval | Holm-adjusted p-value |
| --- | ---: | ---: | ---: |
| Day 1 | -0.59 pp | -1.24 to +0.06 pp | 0.0744 |
| Day 7 | -0.82 pp | -1.33 to -0.31 pp | 0.0031 |

The seven-day result is statistically detectable, but its practical importance depends on what the game team considers a meaningful loss. For example, the confidence interval does not establish that the loss exceeds 0.5 percentage points. The report lets you adjust that threshold and compare intervals for individual outcomes with intervals that account for both outcomes together.

## Was the experiment balanced?

![Allocation sensitivity view with the exact binomial test and assumed treatment share](docs/screenshots/desktop-allocation.jpg)

There were 789 more players in Gate 40 than Gate 30. If the intended split was 50/50, an exact binomial test gives a p-value of 0.0087. That warrants investigation, although the original allocation plan is not available.

The allocation view recalculates the test interpretation for 21 hypothetical planned shares between 49% and 51%. These scenarios show how the conclusion depends on the assumed split; they cannot recover the actual experiment design.

## How players returned and played

| Return pattern | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Both days | 14.94% | 14.30% |
| Day 1 only | 29.88% | 29.93% |
| Day 7 only | 4.09% | 3.90% |
| Neither day | 51.10% | 51.87% |

Nearly the same proportion of players returned on day 1 only in both groups. The difference is more apparent among players who returned on both days.

The gameplay figures were also affected by a single player in Gate 30 who recorded 49,854 rounds. Capping each player's rounds at 1,000 reduces the difference in group means from 1.16 to 0.11 rounds. The [gameplay view](docs/screenshots/desktop-gameplay.jpg) compares the proportion of players reaching selected round counts from zero to 1,000. All assigned players, including those who played no rounds, remain in the retention analysis.

## How I analysed the data

The [source file](cookie_cats.csv) contains player IDs, assigned gate positions, game rounds and two retention indicators. I check for duplicate IDs, missing values, unexpected game versions, invalid retention flags and negative round counts before calculating the results.

I use Wilson intervals for individual retention rates and Newcombe intervals for the differences between groups. Two-sided tests of proportions use Holm adjustment for the two endpoints. Pearson's chi-square test, Fisher's exact test and 10,000 bootstrap resamples provide additional checks.

| Interval method | Day 1 difference (pp) | Day 7 difference (pp) |
| --- | ---: | ---: |
| Newcombe 95% | -1.24 to +0.06 | -1.33 to -0.31 |
| Bootstrap 95% | -1.23 to +0.06 | -1.33 to -0.31 |
| Bonferroni 95% familywise | -1.33 to +0.15 | -1.40 to -0.24 |

The seven-day difference remains below zero after accounting for both outcomes. However, none of these checks resolves the uncertainty about the allocation plan.

I would retain Gate 30 while investigating the group allocation. The dataset has no revenue figures or original experiment plan, so it cannot establish the wider business effect of changing the gate.

## Run the report

Requires Python 3.11 and the packages in `requirements.txt`.

```bash
python -m pip install -r requirements.txt
python -m unittest -v test_retention test_experiment_report
python retention.py
python experiment_report.py
```

Open `results/experiment.html` in a browser. The report works offline and contains aggregate results only, without individual player identifiers.

The analysis also produces `results/metrics.json` and standalone figures. To change the assumed allocation or practical margin used in the Python analysis, use `--expected-treatment-share` or `--practical-margin-pp` when running `retention.py`. The report's interactive controls allow sensitivity comparisons independently of these command-line assumptions.

The [automated validation](https://github.com/LeonardLeo/AB-Testing-Player-Retention-in-Cookie-Cats/actions/runs/47943672278) covers 15 Python tests, analysis of the original dataset and browser checks at desktop and mobile widths. All screenshots above were captured during that run.
