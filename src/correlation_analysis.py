"""
correlation_analysis.py

Core analysis of the project: tests whether each genus's weekly relative
abundance correlates with MBR performance (permeate flux, and suspended
solids as a secondary check), across the 7-week sampling period.

Method: Spearman rank correlation (not Pearson) -- chosen because n=7 is too
small to safely assume linearity, and Spearman is robust to outliers and
monotonic-but-nonlinear relationships. This is the honest choice for this
sample size, not the most "powerful" one.

IMPORTANT LIMITATION (stated here and in the report): with only 7 weekly
timepoints, any correlation found here is exploratory, not confirmatory.
p-values at this sample size have low statistical power -- a genus showing
p < 0.05 here is a signal worth flagging, not proof of a causal or even
reliable relationship. This script does not overstate its own output.

Usage (from the project root, with venv activated):
    .venv/Scripts/python.exe src/correlation_analysis.py
"""
import os
import pandas as pd
from scipy.stats import spearmanr

DATA_DIR = os.path.join("data", "processed")
RESULTS_DIR = os.path.join("results", "tables")
os.makedirs(RESULTS_DIR, exist_ok=True)


def load_data():
    genus_df = pd.read_csv(os.path.join(DATA_DIR, "genus_weekly_abundance.csv"))
    perf_df = pd.read_csv(os.path.join(DATA_DIR, "performance_data.csv"))
    return genus_df, perf_df


def run_correlations(genus_df: pd.DataFrame, perf_df: pd.DataFrame, performance_metric: str) -> pd.DataFrame:
    """
    For each (genus, sample_type) pair, correlate weekly abundance against
    the chosen performance_metric column from performance_data.csv.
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
            "spearman_rho": round(rho, 3),
            "p_value": round(p_value, 4),
            "flag_p_lt_0.05": p_value < 0.05,
        })

    results_df = pd.DataFrame(results)
    if not results_df.empty:
        results_df = results_df.sort_values("p_value")
    return results_df


def main():
    genus_df, perf_df = load_data()

    print(f"Loaded {len(genus_df)} genus-abundance rows and {len(perf_df)} performance rows.\n")

    all_results = []
    for metric in ["permeate_flux_Lh", "SS_gL"]:
        print(f"--- Correlating genus abundance against '{metric}' ---")
        res = run_correlations(genus_df, perf_df, metric)
        all_results.append(res)
        if res.empty:
            print("  No valid correlations computed (insufficient overlapping data).\n")
        else:
            print(res.to_string(index=False))
            print()

    combined = pd.concat(all_results, ignore_index=True)
    out_path = os.path.join(RESULTS_DIR, "correlation_results.csv")
    combined.to_csv(out_path, index=False)
    print(f"Saved full results to {out_path}")

    n_flagged = combined["flag_p_lt_0.05"].sum() if not combined.empty else 0
    print(f"\n{n_flagged} genus/sample_type/metric combinations show p < 0.05.")
    print("REMINDER: n=7 weeks means these are exploratory signals, not confirmed findings.")
    print("See report/methods_results_report.md for the honest interpretation of these results.")


if __name__ == "__main__":
    main()