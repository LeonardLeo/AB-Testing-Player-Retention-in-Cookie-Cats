# A/B Testing Player Retention in Cookie Cats

Cookie Cats is a mobile puzzle game. The dataset covers 90,189 players who were assigned to one of two versions of the game, with the first gate at either level 30 or level 40. I compared how many players returned after one and seven days and how many rounds they played.

## Retention

| Measure | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Players | 44,700 | 45,489 |
| Day 1 retention | 20,034 (44.82%) | 20,119 (44.23%) |
| Day 7 retention | 8,502 (19.02%) | 8,279 (18.20%) |

![Day 1 and day 7 retention by gate position](docs/results/retention_rates.jpg)

Retention was lower in the Gate 40 group on both days. The difference was 0.59 percentage points on day 1 and 0.82 percentage points on day 7.

| Outcome | Gate 40 minus Gate 30 | 95% confidence interval | Adjusted p-value |
| --- | ---: | ---: | ---: |
| Day 1 | -0.59 pp | -1.24 to +0.06 pp | 0.0744 |
| Day 7 | -0.82 pp | -1.33 to -0.31 pp | 0.0031 |

![Difference in retention with confidence intervals](docs/results/retention_effects.jpg)

The day 7 result amounts to roughly eight fewer returning players per 1,000 in the Gate 40 group. The day 1 difference is not statistically significant at the 5% level. If a loss of 0.5 percentage points is considered material, the data does not establish that the true loss exceeds that amount.

## Players who returned on both days

| Return pattern | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Both days | 14.94% | 14.30% |
| Day 1 only | 29.88% | 29.93% |
| Day 7 only | 4.09% | 3.90% |
| Neither day | 51.10% | 51.87% |

![Return patterns by gate position](docs/results/return_patterns.jpg)

The proportion of players who returned on day 1 but not day 7 was almost identical. Fewer Gate 40 players returned on both days.

## Player allocation

An equal split would give each group approximately 45,095 players. The actual groups differ in size, with 789 more players in Gate 40. An exact binomial test gives a p-value of 0.0087 against a 50/50 split.

The original allocation plan is not included in the dataset. If the experiment was intended to be split equally, the difference in group sizes should be investigated before deciding whether to change the gate position.

## Gameplay

| Measure | Gate 30 | Gate 40 |
| --- | ---: | ---: |
| Players who played no rounds | 1,937 | 2,057 |
| Median rounds | 17 | 16 |
| Mean rounds | 52.46 | 51.30 |
| Mean with each player's rounds capped at 1,000 | 50.95 | 50.85 |
| Maximum rounds | 49,854 | 2,640 |

![Distribution of the number of rounds played](docs/results/gameplay_distribution.jpg)

One player in Gate 30 recorded 49,854 rounds. Capping each player's recorded rounds at 1,000 reduces the difference in group means from 1.16 to 0.11 rounds. The median and the gameplay distributions are also similar. No players were removed from the retention comparison based on how much they played.

## Method

The analysis checks for duplicate player IDs, missing values, unknown game versions, invalid retention flags and negative round counts. Retention rates use all players assigned to each version, including those who played no rounds.

Wilson intervals are used for individual retention rates and Newcombe intervals for the differences between groups. The p-values come from two-sided tests of proportions using observed counts, with Holm adjustment for the two retention outcomes. I also checked the results using Pearson's chi-square test, Fisher's exact test and 10,000 bootstrap resamples of player outcomes. The results were consistent across these methods.

| Method | Day 1 interval (pp) | Day 7 interval (pp) |
| --- | ---: | ---: |
| Newcombe 95% interval | -1.24 to +0.06 | -1.33 to -0.31 |
| Bootstrap 95% interval | -1.23 to +0.06 | -1.33 to -0.31 |
| Bonferroni intervals for 95% familywise coverage | -1.33 to +0.15 | -1.40 to -0.24 |

The day 7 difference remains below zero when accounting for both retention outcomes. These checks do not resolve the uncertainty about player allocation.

## Running the analysis

```bash
python -m pip install -r requirements.txt
python -m unittest -v test_retention
python retention.py
```

Results are saved in the `results` directory. The expected allocation and the minimum meaningful difference can be set using `--expected-treatment-share` and `--practical-margin-pp` respectively. The defaults are an equal allocation and a difference of 0.5 percentage points.

## Conclusion

Gate 30 had higher observed retention, particularly after seven days. I would keep Gate 30 while investigating the group allocation before making a decision on moving the gate. The dataset does not contain the original experiment plan, revenue or other measures needed to evaluate the wider business impact.

[Analysis and test results](https://github.com/LeonardLeo/Cookie-Cats-AB-Testing-and-Retention-Analysis/actions/runs/47892948608)
