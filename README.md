# Cookie Cats: Player Retention Analysis

Cookie Cats places gates between levels that require players to wait or continue through another route. This analysis compares player retention when the first gate is placed at level 30 or level 40, using the supplied A/B test dataset of 90,189 players.

## Run the analysis

```bash
python -m pip install -r requirements.txt
python -m unittest -v test_retention
python retention.py
```

The scripts check player records, calculate day 1 and day 7 retention, compare the two groups and save aggregate results and charts under `results/`. The analysis retains all assigned players, including those with zero game rounds. It reports absolute retention differences, confidence intervals and Holm-adjusted tests for the two endpoints. A separate allocation check uses an assumed 50/50 split by default; change it with `--expected-treatment-share` if the actual assignment plan is known.

The supplied data does not establish the original assignment ratio, eligibility rules or a prespecified minimum meaningful effect. The default practical margin of 0.5 percentage points is illustrative and can be changed with `--practical-margin-pp`.
