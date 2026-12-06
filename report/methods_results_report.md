Re-analyzing Published MBR Biofilm Succession Data: Testing Community-Performance Correlations in Membrane Bioreactor Fouling

Author: Badar Islam
Date: July 2026 (revised December 2026)
Status: Independent reanalysis, prepared ahead of M.Sc. Water Science enrollment (Water & Wastewater Treatment Engineering track), University of Duisburg-Essen

---

## 1. Question

Does microbial community composition in a membrane bioreactor (MBR) — specifically, the relative abundance of individual bacterial genera over time — statistically correlate with membrane fouling and treatment performance indicators (permeate flux, suspended solids)?

This question is motivated by a gap explicitly noted in the source study: the original authors reported that they were unable to correlate biofilm community development with the flux changes observed in their own system. This reanalysis independently re-examines that question using their own published supplementary data, at the individual-genus level rather than the community-level view presented in the original paper.

## 2. Data Source

All data used here comes from:

Ziegler A.S. et al. (2016). Dynamics of the Fouling Layer Microbial Community in a Membrane Bioreactor. PLoS ONE. Open access, CC BY 4.0.

Specifically, Supplementary Tables S5 (MBR operation/performance data) and S7-S9 (genus-level 16S rRNA amplicon abundance for Chloroflexi, nitrifiers/AOB/NOB, and phosphorus-accumulating organisms), covering a 7-week pilot-scale MBR study with three sample types: conventional activated sludge (CAS), MBR bulk sludge, and membrane biofilm.

No new laboratory or sequencing data was generated. This is a computational reanalysis of already-published, openly licensed data.

## 3. Method

- Data transcription: Table values were manually transcribed from the published supplementary PDFs into structured CSV files, since the tables' multi-row/hierarchical layout made automated PDF-table extraction unreliable.
- Correlation testing: For each genus and sample type, weekly relative abundance (%) was correlated against two performance indicators — permeate flux (L/h) and suspended solids (g/L) — using Spearman rank correlation, chosen because the sample size (n=7 weekly timepoints) is too small to safely assume a linear relationship. In total, 64 tests were run (32 genus/sample-type combinations x 2 performance indicators).
- Multiple-testing correction: Because many tests were run, p-values were adjusted across all 64 tests together using the Benjamini-Hochberg procedure, which controls the false discovery rate (FDR) at 5%.
- Time-trend check: For each genus and sample type, the Spearman correlation between weekly abundance and week number (rho_week) was computed, to identify correlations that may simply reflect two quantities drifting over the same 7 weeks.
- Two implementations: The analysis was run in Python (src/correlation_analysis.py) and independently re-implemented in R (src/correlation_analysis.R). Both identify the same 3 combinations below p = 0.05 before correction.
- Visualization: Scatter plots were generated for the most notable results, plus a summary bar chart of all tested genus/metric/sample-type combinations, to visually contextualize the flagged results against the full spread of outcomes.

All code is reproducible from the transcribed data (src/correlation_analysis.py, src/correlation_analysis.R and src/visualize.py).

## 4. Results

Of 64 genus/sample-type/performance-metric combinations tested, 3 showed p < 0.05 before correction. With 64 tests at alpha = 0.05, about 3.2 such results would be expected by chance alone, so the uncorrected count is about what chance would produce. After Benjamini-Hochberg correction, 1 of the 64 remained below 0.05.

| Genus | Sample type | Metric | Spearman rho | p-value | BH-adjusted p | rho with week |
|---|---|---|---|---|---|---|
| Chloroflexi_B45 | Membrane biofilm | Suspended solids | 0.96 | 0.0005 | 0.029 | 1.00 |
| C10_SB1A | Membrane biofilm | Suspended solids | 0.82 | 0.023 | 0.66 | 0.89 |
| Chloroflexi_unclassified | MBR bulk sludge | Permeate flux | 0.80 | 0.031 | 0.66 | -0.04 |

Against permeate flux (the direct fouling indicator), the only result below p = 0.05 before correction was Chloroflexi_unclassified in MBR bulk sludge (rho = 0.80, p = 0.031). After correction it is no longer distinguishable from chance (adjusted p = 0.66). Its abundance shows no time trend (rho with week of about 0), so a shared time trend does not explain it, but with 7 points per test it also cannot be called a real association. No genus showed a reliable relationship with flux. This is consistent with the original authors' inability to establish a correlation between community development and flux in this system. It does not resolve the question: with n = 7, failing to find a correlation is weak evidence that none exists.

Against suspended solids, the one result that survives correction is Chloroflexi_B45 in the membrane biofilm (rho = 0.96, adjusted p = 0.029). However, B45 abundance rose every week of the study (rho with week = 1.00), and suspended solids rose almost steadily as well (rho with week = 0.96). Because B45's weekly ranks are identical to the week order, its correlation with suspended solids is mathematically the same as the correlation of suspended solids with time (0.96). With 7 weekly timepoints, a direct relationship cannot be separated from two quantities increasing together as the biofilm matures. C10_SB1A in the biofilm (rho with week = 0.89) falls under the same caveat. Overall, 4 of the 6 smallest p-values are positive correlations with suspended solids in genera that rose over the weeks (rho with week between 0.83 and 1.00). Only 1 of the 32 genus/sample-type combinations trends as steeply as B45 (|rho with week| >= 0.9), so this is not true of every genus, but any genus that rises steadily over the study will correlate with suspended solids.

In summary, no biology-specific association between genus abundance and fouling or performance was established. The single result that survives correction is best explained by a shared time trend. This is stated explicitly rather than presented as a discovery.

Figure 1 (results/figures/correlation_summary_R.png). All 64 genus/sample-type correlations with permeate flux and suspended solids. Dark red: p < 0.05 after Benjamini-Hochberg correction (Chloroflexi_B45 vs. suspended solids, confounded with a shared time trend). Light red: p < 0.05 before correction only. With n = 7 weekly timepoints, all results are exploratory.

## 5. Limitations

- Sample size: n=7 weekly timepoints per group severely limits statistical power. Correlation coefficients at this sample size are unstable and sensitive to individual data points.
- Single system: All data comes from one pilot-scale reactor over one 7-week period. Findings may not generalize to other MBR systems, scales, or operating conditions.
- Genus-level resolution: Correlations are based on genus-level relative abundance, not strain-level or gene-level functional data. A genus name does not guarantee a specific function is present in the observed organisms.
- Relative abundance: The data are proportions, so an increase in one genus pushes the others down, which can create apparent correlations.
- Multiple comparisons: Benjamini-Hochberg correction was applied across all 64 tests. The procedure assumes tests are independent or positively dependent; here all tests share the same 7 weeks, so adjusted p-values are approximate.
- Confounding: The strongest result (the suspended-solids correlation) is confounded with a shared time trend, as described in Section 4.
- Transcription: Values were typed in by hand from PDF tables, so transcription errors are possible. The Chloroflexi_B45 and Chloroflexi_SBR1029 membrane-biofilm series (Table S7) and the full performance table (Table S5) were checked against the source PDFs and matched. The other genus series were not individually checked.

## 6. Proposed Next Step

This reanalysis is intended as a pilot exercise, not a completed research contribution. The natural extension is:

- Cross-study validation: Repeat the same analysis pipeline on Bugge et al. (2013, Water Research), a larger dataset (29 samples, 6 full-scale MBR plants) that reported a positive correlation between community structure and filtration/drainage properties. Comparing results across a single pilot system versus real full-scale plants would meaningfully test whether any pattern found here generalizes. This requires institutional journal access, expected once formally enrolled at UDE.
- Supervisor consultation: This reanalysis and its proposed extension are intended as a starting point for discussion with a potential Research Practical supervisor (e.g. Prof. Ulbricht or Prof. Panglisch), to assess whether this direction, or a related one, is worth pursuing with real plant/sequencing access during the program.

## 7. Revision Notes (December 2026)

- The number of tests was corrected from 62 to 64 (32 genus/sample-type combinations x 2 metrics), confirmed by both the Python and R implementations.
- Benjamini-Hochberg correction was added. Of the 3 results below p = 0.05 before correction, 1 remains.
- A time-trend check (rho with week) was added and shows that the surviving result is confounded with time.

---

All code, data, and figures supporting this report are available in the accompanying repository (mbr-fouling-reanalysis).
