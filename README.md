# MBR Fouling Reanalysis

Reanalysis of published membrane bioreactor (MBR) microbial community data, testing whether genus-level bacterial abundance correlates with membrane fouling and treatment performance indicators.

Prepared by Badar Islam ahead of M.Sc. Water Science enrollment (Water & Wastewater Treatment Engineering track), University of Duisburg-Essen.

## Question

Does microbial community composition in an MBR statistically correlate with fouling and performance indicators (permeate flux, suspended solids)? This reanalysis independently tests a question the original study's authors raised but could not resolve in their own data.

## Data Source

All data is from Ziegler A.S. et al. (2016), "Dynamics of the Fouling Layer Microbial Community in a Membrane Bioreactor," PLoS ONE. Open access, CC BY 4.0. Specifically, Supplementary Tables S5 and S7-S9, covering a 7-week pilot-scale MBR study.

No new laboratory or sequencing data was generated. This is a computational reanalysis of already-published, openly licensed data.

## Repository Structure

```
mbr-fouling-reanalysis/
├── data/
│   ├── raw/                          Original supplementary PDF tables (S5-S9)
│   └── processed/                    Clean CSVs transcribed from the PDFs
├── src/
│   ├── transcribe_verified_data.py   Builds the processed CSVs
│   ├── correlation_analysis.py       Core statistical analysis (Python)
│   ├── correlation_analysis.R        Same analysis in R, used as an independent cross-check
│   └── visualize.py                  Generates the report figures
├── results/
│   ├── tables/                       Full correlation results (CSV)
│   └── figures/                      Generated plots (PNG)
├── report/
│   ├── methods_results_report.md     Full write-up (Markdown)
│   └── methods_results_report.docx   Full write-up (Word)
├── requirements.txt
└── README.md
```

## Method

Weekly genus-level relative abundance was correlated against permeate flux and suspended solids using Spearman rank correlation, chosen because the sample size (n=7 weekly timepoints) is too small to safely assume a linear relationship. In total, 64 tests were run (32 genus/sample-type combinations x 2 performance indicators).

Because many tests were run, p-values were adjusted across all 64 tests with the Benjamini-Hochberg procedure (false discovery rate 5%). A time-trend check (the correlation of each genus's abundance with week number) was added to flag correlations that may only reflect two quantities drifting over the same 7 weeks.

The analysis was implemented in Python and independently re-implemented in R. Both flag the same 3 combinations below p = 0.05 before correction.

## Key Results

Of 64 genus/sample-type/metric combinations tested, 3 showed p < 0.05 before correction, about what chance alone would produce (roughly 3.2 expected). After Benjamini-Hochberg correction, 1 remained: Chloroflexi_B45 in the membrane biofilm against suspended solids. That genus rose every week of the study, as did suspended solids, so the result is confounded with a shared time trend and is not evidence of a direct biological relationship.

Against permeate flux, the direct fouling indicator, no genus showed a reliable relationship, consistent with the original authors' own inability to establish this correlation. With n = 7 this is weak evidence either way.

Full results, limitations, and interpretation are in `report/methods_results_report.md`.

This project is intentionally scoped as an honest, exploratory reanalysis, not a confirmed finding. See the report for a full discussion of limitations and statistical caveats.

## How to Reproduce

Python:

```
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

.\venv\Scripts\python.exe src\transcribe_verified_data.py
.\venv\Scripts\python.exe src\correlation_analysis.py
.\venv\Scripts\python.exe src\visualize.py
```

R (cross-check): open the project folder in RStudio and run

```r
source("src/correlation_analysis.R")
```

It reads the processed CSVs and writes `results/tables/correlation_results_R_BH.csv`.

## Next Steps

Planned extension: repeat this analysis pipeline on Bugge et al. (2013, Water Research), a larger dataset (29 samples, 6 full-scale MBR plants) with a reported positive correlation between community structure and filtration performance, once institutional journal access is available.

## Author

Badar Islam [GitHub](https://github.com/BLACKZERO-1) · [LinkedIn](https://www.linkedin.com/in/badar-islam8054805)