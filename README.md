# MBR Fouling Reanalysis

Reanalysis of published membrane bioreactor (MBR) microbial community data, testing whether genus-level bacterial abundance correlates with membrane fouling and treatment performance indicators.

Prepared by Badar Islam ahead of M.Sc. Water Science enrollment (Water & Wastewater Treatment Engineering track), University of Duisburg-Essen.

## Question

Does microbial community composition in an MBR statistically correlate with fouling and performance indicators (permeate flux, suspended solids)? This reanalysis independently tests a question the original study's authors raised but could not resolve in their own data.

## Data Source

All data is from Ziegler A.S. et al. (2016), "Dynamics of the Fouling Layer Microbial Community in a Membrane Bioreactor," PLoS ONE. Open access, CC BY 4.0. Specifically, Supplementary Tables S5 and S7-S9, covering a 7-week pilot-scale MBR study.

No new laboratory or sequencing data was generated. This is a computational reanalysis of already-published, openly licensed data.

## Repository Structure

mbr-fouling-reanalysis/
├── data/
│ ├── raw/ Original supplementary PDF tables (S5-S9)
│ └── processed/ Clean CSVs transcribed from the PDFs
├── src/
│ ├── transcribe_verified_data.py Builds the processed CSVs
│ ├── correlation_analysis.py Core statistical analysis
│ └── visualize.py Generates the report figures
├── results/
│ ├── tables/ Full correlation results (CSV)
│ └── figures/ Generated plots (PNG)
├── report/
│ ├── methods_results_report.md Full write-up (Markdown)
│ └── methods_results_report.docx Full write-up (Word)
├── requirements.txt
└── README.md

## Method

Weekly genus-level relative abundance was correlated against permeate flux and suspended solids using Spearman rank correlation, chosen because the sample size (n=7 weekly timepoints) is too small to safely assume a linear relationship.

## Key Results

Of 62 genus/sample-type/metric combinations tested, 3 showed p < 0.05. Against permeate flux, the direct fouling indicator, only one weak-to-moderate signal was found, consistent with the original authors' own inability to establish this correlation. The strongest result (against suspended solids) is likely confounded by a shared time trend rather than a direct biological relationship. Full results, limitations, and interpretation are in `report/methods_results_report.md`.

This project is intentionally scoped as an honest, exploratory reanalysis, not a confirmed finding. See the report for a full discussion of limitations and statistical caveats.

## How to Reproduce

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

.\venv\Scripts\python.exe src\transcribe_verified_data.py
.\venv\Scripts\python.exe src\correlation_analysis.py
.\venv\Scripts\python.exe src\visualize.py
```

## Next Steps

Planned extension: repeat this analysis pipeline on Bugge et al. (2013, Water Research), a larger dataset (29 samples, 6 full-scale MBR plants) with a reported positive correlation between community structure and filtration performance, once institutional journal access is available.

## Author

Badar Islam
[GitHub](https://github.com/BLACKZERO-1) · [LinkedIn](https://www.linkedin.com/in/badar-islam8054805)