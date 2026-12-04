"""
correlation_analysis.py

Core analysis of the project: tests whether each genus's weekly relative
abundance correlates with MBR performance (permeate flux, and suspended
solids as a secondary check), across the 7-week sampling period.

Method: Spearman rank correlation (not Pearson) -- chosen because n=7 is too
small to safely assume linearity, and Spearman is robust to outliers and
monotonic-but-nonlinear relationships. This is the honest choice for this
sample size, not the most "powerful" one.

Multiple-testing correction: many genus/sample_type/metric combinations are
tested, so a few will fall below p = 0.05 by chance alone (about 5% of tests
if there were no real relationships at all). To account for this, all tests
are pooled and corrected with the Benjamini-Hochberg (BH) procedure, which
controls the false discovery rate (FDR). The column "p_adj_BH" holds the
adjusted p-value, and "survives_FDR_0.05" says whether it stays below 0.05
after correction. The original uncorrected p-value and the original
"flag_p_lt_0.05" column are kept so the results stay comparable.

IMPORTANT LIMITATION (stated here and in the report): with only 7 weekly
timepoints, any correlation found here is exploratory, not confirmatory.
p-values at this sample size have low statistical power -- a genus showing
p < 0.05 here is a signal worth flagging, not proof of a causal or even
reliable relationship. Several performance variables also trend steadily
over the 7 weeks, so a correlation can reflect a shared time trend rather
than a direct biological relationship. This script does not overstate its
own output.

Usage (from the project root, with venv activated):
    .venv/Scripts/python.exe src/correlation_analysis.py
"""
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

DATA_DIR = os.path.join("data", "processed")
RESULTS_DIR = os.path.join("results", "tables")
os.makedirs(RESULTS_DIR, exist_ok=True)

METRICS = ["permeate_flux_Lh", "SS_gL"]


def load_data():
    genus_df = pd.read_csv(os.path.join(DATA_DIR, "genus_weekly_abundance.csv"))
    perf_df = pd.read_csv(os.path.join(DATA_DIR, "performance_data.csv"))
    return genus_df, perf_df


def benjamini_hochberg(p_values) -> np.ndarray:
    """
    Benjamini-Hochberg adjusted p-values (false discovery rate control).

    Steps: sort the p-values from smallest to largest, multiply each by
    (number of tests / its rank), then make sure the adjusted values never
    decrease as the rank increases, and cap them at 1. Missing (NaN) p-values
    are left as NaN and are not counted as tests, which matches R's
    p.adjust(..., method = "BH").
    """
    p = np.asarray(p_values, dtype=float)
    adjusted = np.full(p.shape, np.nan)

    valid = ~np.isnan(p)
    pv = p[valid]
    n = len(pv)
    if n == 0:
        return adjusted

    order = np.argsort(pv)
    ranked = pv[order] * n / np.arange(1, n + 1)
    # enforce monotonicity: running minimum from the largest p-value downward
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    ranked = np.minimum(ranked, 1.0)

    adj_valid = np.empty(n)
    adj_valid[order] = ranked
    adjusted[valid] = adj_valid
    return adjusted


def run_correlations(genus_df: pd.DataFrame, perf_df: pd.DataFrame, performance_metric: str) -> pd.DataFrame:
    """
    For each (genus, sample_type) pair, correlate weekly abundance against
    the chosen performance_metric column from performance_data.csv.
    Returns raw (uncorrected) results; correction is applied in main() so it
    covers all tests together.
    """
    merged = genus_df.merge(perf_df[["week", performance_metric]], on="week", how="left")

    results = []
    for (genus, sample_type), group in merged.groupby(["genus", "sample_type"]):
        group = group.dropna(subset=[performance_metric, "relative_abundance_pct"])
        if len(group) < 4:
            # too few paired points to compute a meaningful correlation
            continue
        rho, p_value = spearmanr(group["relative_abundance_pct"], group[performance_metric])
        results.append({
            "genus": genus,
            "sample_type": sample_type,
            "performance_metric": performance_metric,
            "n_weeks": len(group),
            "spearman_rho": rho,
            "p_value": p_value,
        })

    return pd.DataFrame(results)


def main():
    genus_df, perf_df = load_data()

    print(f"Loaded {len(genus_df)} genus-abundance rows and {len(perf_df)} performance rows.\n")

    all_results = []
    for metric in METRICS:
        res = run_correlations(genus_df, perf_df, metric)
        if res.empty:
            print(f"No valid correlations computed for '{metric}' (insufficient overlapping data).\n")
        all_results.append(res)

    combined = pd.concat(all_results, ignore_index=True)
    if combined.empty:
        print("No valid correlations computed.")
        return

    # Correct across ALL tests together (both metrics, all genera, all sample types)
    combined["p_adj_BH"] = benjamini_hochberg(combined["p_value"].to_numpy())
    combined["flag_p_lt_0.05"] = combined["p_value"] < 0.05
    combined["survives_FDR_0.05"] = combined["p_adj_BH"] < 0.05

    combined = combined.sort_values("p_value").reset_index(drop=True)

    display = combined.copy()
    display["spearman_rho"] = display["spearman_rho"].round(3)
    display["p_value"] = display["p_value"].round(4)
    display["p_adj_BH"] = display["p_adj_BH"].round(4)

    for metric in METRICS:
        print(f"--- Correlating genus abundance against '{metric}' ---")
        sub = display[display["performance_metric"] == metric]
        print(sub.to_string(index=False))
        print()

    out_path = os.path.join(RESULTS_DIR, "correlation_results.csv")
    display.to_csv(out_path, index=False)
    print(f"Saved full results to {out_path}")

    n_tests = int(combined["p_value"].notna().sum())
    n_flagged = int(combined["flag_p_lt_0.05"].sum())
    n_survive = int(combined["survives_FDR_0.05"].sum())
    expected_by_chance = 0.05 * n_tests

    print(f"\n{n_tests} genus/sample_type/metric combinations were tested.")
    print(f"{n_flagged} show uncorrected p < 0.05 (about {expected_by_chance:.1f} would be expected by chance alone).")
    print(f"{n_survive} remain below 0.05 after Benjamini-Hochberg correction (FDR 5%).")
    print("REMINDER: n=7 weeks means these are exploratory signals, not confirmed findings.")
    print("See report/methods_results_report.md for the honest interpretation of these results.")


if __name__ == "__main__":
    main()
