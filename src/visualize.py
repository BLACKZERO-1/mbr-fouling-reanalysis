"""
visualize.py

Generates the figures for the report, based on the actual results produced
by correlation_analysis.py (results/tables/correlation_results.csv) and the
underlying data (data/processed/*.csv).

Three figures, chosen because each serves a specific point in the report,
not as generic "make some charts" filler:

1. flux_vs_chloroflexi_unclassified.png
   The one borderline-significant correlation against the real fouling
   indicator (permeate flux). This is the figure closest to the project's
   actual question.

2. ss_vs_chloroflexi_b45.png
   The strongest correlation found (against suspended solids), shown WITH
   an honest caption noting the likely confound: both biomass and biofilm
   growth increase together over the study period, so this is not
   necessarily a causal or fouling-specific relationship.

3. correlation_summary.png
   Horizontal bar chart of every tested rho value. This is the "honesty"
   figure -- it shows at a glance that most correlations are weak/scattered,
   preventing the report from looking like it cherry-picked the 3 flagged
   results out of 62 tests.

Usage (from the project root, with venv activated):
    .venv/Scripts/python.exe src/visualize.py
"""
import os
import pandas as pd
import matplotlib.pyplot as plt

DATA_DIR = os.path.join("data", "processed")
RESULTS_DIR = os.path.join("results", "tables")
FIGURES_DIR = os.path.join("results", "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)

plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"


def load_all():
    genus_df = pd.read_csv(os.path.join(DATA_DIR, "genus_weekly_abundance.csv"))
    perf_df = pd.read_csv(os.path.join(DATA_DIR, "performance_data.csv"))
    corr_df = pd.read_csv(os.path.join(RESULTS_DIR, "correlation_results.csv"))
    return genus_df, perf_df, corr_df


def plot_single_genus_vs_metric(genus_df, perf_df, genus, sample_type, metric,
                                 title, caption, filename):
    sub = genus_df[(genus_df["genus"] == genus) & (genus_df["sample_type"] == sample_type)]
    merged = sub.merge(perf_df[["week", metric]], on="week")

    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.scatter(merged[metric], merged["relative_abundance_pct"], s=60, color="#2b6cb0", zorder=3)
    for _, row in merged.iterrows():
        ax.annotate(f"wk{int(row['week'])}", (row[metric], row["relative_abundance_pct"]),
                    textcoords="offset points", xytext=(6, 4), fontsize=8, color="gray")

    # simple linear trend line for visual reference only (n=7 -- illustrative, not a model)
    if len(merged) >= 3:
        import numpy as np
        z = np.polyfit(merged[metric], merged["relative_abundance_pct"], 1)
        x_line = np.linspace(merged[metric].min(), merged[metric].max(), 50)
        ax.plot(x_line, z[0] * x_line + z[1], "--", color="#a0aec0", linewidth=1.5, zorder=1)

    ax.set_xlabel(metric)
    ax.set_ylabel(f"{genus} relative abundance (%)")
    ax.set_title(title, fontsize=11)
    fig.text(0.01, -0.02, caption, ha="left", va="top", fontsize=8, color="dimgray", wrap=True)

    fig.savefig(os.path.join(FIGURES_DIR, filename))
    plt.close(fig)
    print(f"Saved {filename}")


def plot_correlation_summary(corr_df, filename="correlation_summary.png"):
    df = corr_df.copy()
    df["label"] = df["genus"] + " | " + df["sample_type"] + " | " + df["performance_metric"]
    df = df.sort_values("spearman_rho")

    colors = ["#c53030" if flagged else "#a0aec0" for flagged in df["flag_p_lt_0.05"]]

    fig, ax = plt.subplots(figsize=(8, 14))
    ax.barh(df["label"], df["spearman_rho"], color=colors)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Spearman rho")
    ax.set_title("All genus/sample-type correlations vs. flux and SS\n(red = p < 0.05, n=7 weeks -- exploratory, not confirmatory)",
                 fontsize=10)
    ax.tick_params(axis="y", labelsize=6)

    fig.savefig(os.path.join(FIGURES_DIR, filename))
    plt.close(fig)
    print(f"Saved {filename}")


def main():
    genus_df, perf_df, corr_df = load_all()

    plot_single_genus_vs_metric(
        genus_df, perf_df,
        genus="Chloroflexi_unclassified", sample_type="mbr_bulk_sludge", metric="permeate_flux_Lh",
        title="Chloroflexi (unclassified) abundance vs. permeate flux",
        caption="Spearman rho=0.80, p=0.031, n=7 weeks. Borderline signal against the\n"
                "actual fouling indicator (flux) -- the closest result to the project's core question.\n"
                "Not confirmatory at this sample size.",
        filename="flux_vs_chloroflexi_unclassified.png",
    )

    plot_single_genus_vs_metric(
        genus_df, perf_df,
        genus="Chloroflexi_B45", sample_type="membrane_biofilm", metric="SS_gL",
        title="Chloroflexi B45 abundance vs. suspended solids",
        caption="Spearman rho=0.96, p<0.001, n=7 weeks. Strongest correlation found overall.\n"
                "CAVEAT: both biomass (SS) and biofilm genus abundance rose together over the\n"
                "7-week study, so this likely reflects a shared time trend rather than a specific\n"
                "biological relationship -- reported here honestly, not as a confirmed finding.",
        filename="ss_vs_chloroflexi_b45.png",
    )

    plot_correlation_summary(corr_df)

    print("\nAll figures saved to results/figures/")


if __name__ == "__main__":
    main()