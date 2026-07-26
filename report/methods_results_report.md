# Re-analyzing Published MBR Biofilm Succession Data: Testing Community-Performance Correlations in Membrane Bioreactor Fouling

Author: Badar Islam
Date: July 2026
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
- Correlation testing: For each genus and sample type, weekly relative abundance (%) was correlated against two performance indicators — permeate flux (L/h) and suspended solids (g/L) — using Spearman rank correlation, chosen because the sample size (n=7 weekly timepoints) is too small to safely assume a linear relationship.
- Visualization: Scatter plots were generated for the two most notable results, plus a summary bar chart of all 62 tested genus/metric/sample-type combinations, to visually contextualize the flagged results against the full spread of outcomes.

All code is fully reproducible from the transcribed data (src/correlation_analysis.py and src/visualize.py).

## 4. Results

Of 62 genus/sample-type/performance-metric combinations tested, 3 showed p < 0.05:

| Genus | Sample type | Metric | Spearman rho | p-value |
|---|---|---|---|---|
| Chloroflexi_B45 | Membrane biofilm | Suspended solids | 0.96 | 0.0005 |
| C10_SB1A | Membrane biofilm | Suspended solids | 0.82 | 0.023 |
| Chloroflexi_unclassified | MBR bulk sludge | Permeate flux | 0.80 | 0.031 |

Against permeate flux (the direct fouling indicator), only one weak-to-moderate signal was found (Chloroflexi_unclassified, rho = 0.80, p = 0.031). No other genus showed a comparably strong relationship with flux. This is consistent with, and independently supports, the original authors' own conclusion that they could not establish a clear correlation between community development and flux in this system.

Against suspended solids, two Chloroflexi-associated taxa (B45 and C10_SB1A) showed strong positive correlations in the membrane biofilm. However, both SS and these taxa's abundance increased steadily over the same 7-week period, so this is most plausibly a shared time trend, both increasing as the biofilm matures and biomass accumulates, rather than a specific mechanistic relationship. This is stated explicitly rather than presented as a discovery.

With 62 tests at alpha = 0.05, roughly 3 significant results would be expected by chance alone, meaning the flagged results here should be treated as weak exploratory signals, not confirmed findings.

## 5. Limitations

- Sample size: n=7 weekly timepoints per group severely limits statistical power. Correlation coefficients at this sample size are unstable and sensitive to individual data points.
- Single system: All data comes from one pilot-scale reactor over one 7-week period. Findings may not generalize to other MBR systems, scales, or operating conditions.
- Genus-level resolution: Correlations are based on genus-level relative abundance, not strain-level or gene-level functional data. A genus name does not guarantee a specific function is present in the observed organisms.
- Multiple comparisons: No correction (e.g. Bonferroni/FDR) was applied across the 62 tests, deliberately, so that the summary figure could show the full uncorrected picture, but this means the 3 flagged results should not be treated as robust after correction.
- Confounding: The strongest result (SS correlation) is very likely confounded by a shared time trend rather than reflecting a direct relationship.

## 6. Proposed Next Step

This reanalysis is intended as a pilot exercise, not a completed research contribution. The natural extension is:

- Cross-study validation: Repeat the same analysis pipeline on Bugge et al. (2013, Water Research), a larger dataset (29 samples, 6 full-scale MBR plants) that reported a positive correlation between community structure and filtration/drainage properties. Comparing results across a single pilot system versus real full-scale plants would meaningfully test whether any pattern found here generalizes. This requires institutional journal access, expected once formally enrolled at UDE.
- Supervisor consultation: This reanalysis and its proposed extension are intended as a starting point for discussion with a potential Research Practical supervisor (e.g. Prof. Ulbricht or Prof. Panglisch), to assess whether this direction, or a related one, is worth pursuing with real plant/sequencing access during the program.

---

All code, data, and figures supporting this report are available in the accompanying repository (mbr-fouling-reanalysis).