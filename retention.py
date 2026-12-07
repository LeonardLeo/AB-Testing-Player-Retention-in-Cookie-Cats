"""Analyse player retention in the Cookie Cats gate experiment."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest, norm, chi2_contingency, fisher_exact

GROUPS = ("gate_30", "gate_40")
OUTCOMES = ("retention_1", "retention_7")
REQUIRED = ("userid", "version", "sum_gamerounds", *OUTCOMES)


def load_players(path):
    data = pd.read_csv(path, dtype="string")
    if not set(REQUIRED).issubset(data.columns):
        raise ValueError("Missing required experiment columns")
    data = data.loc[:, REQUIRED].copy()
    if data.isna().any().any():
        raise ValueError("Missing values in experiment records")
    ids = data.userid.str.strip()
    if not ids.str.fullmatch(r"[0-9]+").all() or ids.map(int).duplicated().any():
        raise ValueError("Player IDs must be unique unsigned integers")
    if set(data.version) != set(GROUPS):
        raise ValueError("Expected both gate_30 and gate_40 only")
    rounds = data.sum_gamerounds.str.strip()
    if not rounds.str.fullmatch(r"[0-9]+").all():
        raise ValueError("Game rounds must be nonnegative integers")
    data["sum_gamerounds"] = rounds.astype("int64")
    for outcome in OUTCOMES:
        values = data[outcome].str.strip().str.upper()
        if not values.isin(["TRUE", "FALSE"]).all():
            raise ValueError(f"Invalid boolean values in {outcome}")
        data[outcome] = values.eq("TRUE")
    return data


def wilson(successes, total, confidence=.95):
    if total <= 0 or not 0 <= successes <= total or not 0 < confidence < 1:
        raise ValueError("Invalid binomial counts or confidence level")
    p = successes / total
    z = norm.ppf((1 + confidence) / 2)
    center = (p + z*z/(2*total)) / (1 + z*z/total)
    half = z * np.sqrt(p*(1-p)/total + z*z/(4*total**2)) / (1 + z*z/total)
    return [float(max(0, center-half)), float(min(1, center+half))]


def compare_rates(control_success, control_n, treatment_success, treatment_n, confidence=.95):
    """Difference treatment minus control, Newcombe hybrid score interval."""
    al, au = wilson(control_success, control_n, confidence)
    bl, bu = wilson(treatment_success, treatment_n, confidence)
    a = control_success/control_n
    b = treatment_success/treatment_n
    diff = b-a
    lower = diff - np.sqrt((b-bl)**2 + (au-a)**2)
    upper = diff + np.sqrt((bu-b)**2 + (a-al)**2)
    pooled = (control_success+treatment_success)/(control_n+treatment_n)
    se = np.sqrt(pooled*(1-pooled)*(1/control_n+1/treatment_n))
    pvalue = 2*norm.sf(abs(diff/se)) if se else 1.
    counts = [[control_success, control_n-control_success],
              [treatment_success, treatment_n-treatment_success]]
    pearson_p = float(chi2_contingency(counts, correction=False).pvalue) if 0 < pooled < 1 else 1.
    exact_p = float(fisher_exact(counts).pvalue)
    return {
        "pearson_p_value": pearson_p, "fisher_p_value": exact_p,
        "gate_30": {"players": control_n, "retained": control_success, "rate": a, "ci": [al, au]},
        "gate_40": {"players": treatment_n, "retained": treatment_success, "rate": b, "ci": [bl, bu]},
        "difference": float(diff), "difference_ci": [float(lower), float(upper)],
        "relative_change": float(diff/a) if a else None,
        "p_value": float(pvalue), "confidence": confidence,
    }


def holm(pvalues):
    ordered = sorted(pvalues, key=pvalues.get)
    result, previous = {}, 0.
    for i, key in enumerate(ordered):
        previous = max(previous, min(1., (len(ordered)-i)*pvalues[key]))
        result[key] = previous
    return result


def engagement(data):
    """Describe all assigned players, including zero-round players and extreme values."""
    groups = {}
    for name in GROUPS:
        values = data.loc[data.version == name, "sum_gamerounds"].to_numpy()
        groups[name] = {
            "players": len(values), "zero_rounds": int((values == 0).sum()),
            "mean": float(values.mean()), "median": float(np.median(values)),
            "p90": float(np.quantile(values,.9)), "p99": float(np.quantile(values,.99)),
            "maximum": int(values.max()),
            "mean_capped_at_1000": float(np.minimum(values,1000).mean()),
            "above_1000": int((values>1000).sum()),
        }
    return groups


def return_patterns(group):
    """Four mutually exclusive combinations; day 7 need not imply day 1."""
    a = group.retention_1.to_numpy(dtype=bool)
    b = group.retention_7.to_numpy(dtype=bool)
    n = len(group)
    if not n:
        raise ValueError("Empty group")
    counts = {"both_days": int((a & b).sum()), "day_1_only": int((a & ~b).sum()),
              "day_7_only": int((~a & b).sum()), "neither_day": int((~a & ~b).sum())}
    return {k: {"players": v, "share": v/n} for k,v in counts.items()}


def bootstrap_differences(control, treatment, repeats=10000, seed=42):
    """Resample both retention flags together within each assigned group."""
    if repeats < 1000:
        raise ValueError("At least 1,000 resamples required")
    rng = np.random.default_rng(seed)
    def rates(group):
        patterns = return_patterns(group)
        n = len(group)
        p = np.array([patterns[k]["share"] for k in
                      ("both_days", "day_1_only", "day_7_only", "neither_day")])
        draws = rng.multinomial(n, p, size=repeats)
        return np.column_stack((draws[:,0]+draws[:,1],draws[:,0]+draws[:,2]))/n
    differences = rates(treatment)-rates(control)
    return {"replicates": repeats, "seed": seed,
            "intervals": {k: np.quantile(differences[:,i],[.025,.975]).tolist()
                          for i,k in enumerate(OUTCOMES)}}


def analyse(data, expected_treatment_share=.5, practical_margin_pp=.5):
    if not 0 < expected_treatment_share < 1 or not np.isfinite(practical_margin_pp) or practical_margin_pp < 0:
        raise ValueError("Expected allocation and practical margin are invalid")
    g = {name: data.loc[data.version == name] for name in GROUPS}
    n0,n1 = map(len,g.values())
    if not n0 or not n1:
        raise ValueError("Both groups must contain players")
    allocation = binomtest(n1,n0+n1,expected_treatment_share).pvalue
    outcomes = {outcome: compare_rates(int(g["gate_30"][outcome].sum()),n0,
                 int(g["gate_40"][outcome].sum()),n1) for outcome in OUTCOMES}
    adjusted = holm({k: v["p_value"] for k,v in outcomes.items()})
    margin = practical_margin_pp/100
    for k,v in outcomes.items():
        v["holm_p_value"] = adjusted[k]
        simultaneous = compare_rates(v["gate_30"]["retained"], n0,
                                     v["gate_40"]["retained"], n1, confidence=.975)
        v["bonferroni_95_family_ci"] = simultaneous["difference_ci"]
        lo,hi = v["difference_ci"]
        v["practical_margin_pp"] = practical_margin_pp
        v["nominal_interval_interpretation"] = (
            "above_positive_margin" if lo > margin else
            "below_negative_margin" if hi < -margin else
            "within_margin" if lo >= -margin and hi <= margin else "inconclusive"
        )
    return {"players": n0+n1, "allocation": {"gate_30":n0,"gate_40":n1,
              "expected_gate_40_share":expected_treatment_share,"observed_gate_40_share":n1/(n0+n1),
              "exact_binomial_p_value":float(allocation),"flag_at_0_05":bool(allocation<.05)},
            "outcomes":outcomes, "engagement":engagement(data),
            "return_patterns": {name: return_patterns(group) for name,group in g.items()},
            "bootstrap": bootstrap_differences(g["gate_30"],g["gate_40"]),
            "interpretation": {
                "contrast":"gate_40 minus gate_30",
                "allocation_assumption":"Expected split is user-supplied; 50/50 is a default assumption, not verified assignment design.",
                "allocation_caution":"Investigate allocation mismatch before a causal or rollout decision.",
                "outcome_family":"Two retention endpoints; Holm-adjusted p-values, pointwise 95% intervals and Bonferroni familywise intervals.",
                "margin":"Illustrative user-supplied practical threshold, not a historical preregistered target.",
                "rounds":"Descriptive post-assignment measure; do not condition primary retention estimates on it."
            }}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=Path("cookie_cats.csv"))
    p.add_argument("--output",type=Path,default=Path("results"))
    p.add_argument("--expected-treatment-share",type=float,default=.5)
    p.add_argument("--practical-margin-pp",type=float,default=.5)
    args=p.parse_args()
    data=load_players(args.source)
    report=analyse(data,args.expected_treatment_share,args.practical_margin_pp)
    report["source_sha256"]=hashlib.sha256(args.source.read_bytes()).hexdigest()
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/"metrics.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    from retention_charts import render
    render(data,report,args.output)
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
