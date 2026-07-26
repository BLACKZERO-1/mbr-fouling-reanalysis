"""
transcribe_verified_data.py

WHY THIS FILE EXISTS (read this first):
The original blueprint planned to auto-extract data/raw/*.pdf using pdfplumber
(see extract_pdf_tables.py). After inspecting the actual PDFs, S5-S9 all have
multi-row grouped headers and (for S7-S9) hierarchical genus->OTU sub-rows.
Automated table extraction on this layout is unreliable and would need
manual correction anyway -- so this script instead builds the processed CSVs
directly from manually verified table text (transcribed and checked against
the original PDFs). This is the honest, reproducible replacement for
extract_pdf_tables.py for this specific dataset.

Produces three files in data/processed/:
  1. performance_data.csv        <- S5 Table (weekly MBR operation/performance)
  2. genus_weekly_abundance.csv  <- S7+S8+S9 Tables combined, long format
  3. otu_overall_summary.csv     <- S6 Table (overall min/max/avg by sample type, NOT weekly)

Source: Ziegler et al. 2016, PLoS ONE, "Dynamics of the Fouling Layer
Microbial Community in a Membrane Bioreactor", supplementary tables S5-S9.
Open access, CC BY 4.0.
"""
import csv
import os

OUT_DIR = os.path.join("data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. S5 Table -> performance_data.csv
# ---------------------------------------------------------------------------
performance_rows = [
    # date, week, SS_gL, permeate_flux_Lh, temperature_C, O2_mgL, NH4_mgNL, NO3_mgNL, PO4_mgPL, filament_index
    ("2012-10-10", 1, 3.6, 321, 18.0, 2.2, 0.07, 10.0, 2.3, None),
    ("2012-10-17", 2, 3.7, 269, 18.3, 1.9, None, None, None, None),
    ("2012-10-24", 3, 3.8, 245, 19.0, 1.7, 0.04, 7.5, 2.1, 3.5),
    ("2012-10-31", 4, 4.7, 213, 16.4, 0.8, 0.15, 7.5, 2.1, 3.5),
    ("2012-11-07", 5, 4.5, 275, 16.9, 3.7, 0.02, 22.8, 2.1, 3.0),
    ("2012-11-14", 6, 5.0, 280, 17.1, 3.2, 0.005, 23.3, 2.1, 3.5),
    ("2012-11-21", 7, 5.4, 577, 15.9, 1.4, 2.9, 17.9, 2.7, 3.5),
]
performance_header = [
    "date", "week", "SS_gL", "permeate_flux_Lh", "temperature_C",
    "O2_mgL", "NH4_mgNL", "NO3_mgNL", "PO4_mgPL", "filament_index",
]

with open(os.path.join(OUT_DIR, "performance_data.csv"), "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(performance_header)
    writer.writerows(performance_rows)
print("Wrote performance_data.csv:", len(performance_rows), "rows")


# ---------------------------------------------------------------------------
# 2. S7 + S8 + S9 -> genus_weekly_abundance.csv (long format)
# ---------------------------------------------------------------------------
# Each entry: genus name, source table, {sample_type: [week1..week7]}
weekly_genus_data = [
    # --- S7: Chloroflexi genera, BF and MBR ---
    ("Chloroflexi_SBR1029", "S7", {
        "membrane_biofilm": [0.23, 0.42, 0.20, 0.35, 0.50, 0.44, 0.45],
        "mbr_bulk_sludge":   [0.54, 0.59, 0.47, 0.61, 0.58, 0.57, 0.66],
    }),
    ("Chloroflexi_unclassified", "S7", {
        "membrane_biofilm": [0.09, 0.09, 0.10, 0.07, 0.13, 0.09, 0.08],
        "mbr_bulk_sludge":   [0.19, 0.16, 0.17, 0.14, 0.16, 0.17, 0.18],
    }),
    ("Chloroflexi_B45", "S7", {
        "membrane_biofilm": [11.65, 12.69, 13.34, 16.48, 23.86, 25.16, 29.27],
        "mbr_bulk_sludge":   [15.56, 13.98, 18.35, 12.88, 14.97, 14.74, 16.74],
    }),
    ("Chloroflexi_P2CN44", "S7", {
        "membrane_biofilm": [0.79, 1.11, 0.63, 0.79, 1.40, 1.27, 1.18],
        "mbr_bulk_sludge":   [1.55, 1.64, 1.60, 1.58, 1.60, 1.34, 1.25],
    }),
    ("Chloroflexi_uncultured", "S7", {
        "membrane_biofilm": [0.34, 0.51, 0.36, 0.42, 0.66, 0.56, 0.60],
        "mbr_bulk_sludge":   [0.80, 0.70, 0.65, 0.77, 0.55, 0.59, 0.58],
    }),
    ("Candidatus_Sarcinathrix", "S7", {
        "membrane_biofilm": [0.07, 0.16, 0.09, 0.10, 0.14, 0.17, 0.16],
        "mbr_bulk_sludge":   [0.20, 0.17, 0.17, 0.25, 0.19, 0.19, 0.16],
    }),
    ("C10_SB1A", "S7", {
        "membrane_biofilm": [0.08, 0.15, 0.12, 0.14, 0.78, 0.90, 2.59],
        "mbr_bulk_sludge":   [0.11, 0.12, 0.14, 0.20, 0.79, 0.78, 0.70],
    }),
    ("AKYG1722", "S7", {
        "membrane_biofilm": [0.66, 1.06, 0.80, 0.85, 1.45, 1.18, 0.93],
        "mbr_bulk_sludge":   [1.63, 1.75, 1.50, 1.61, 1.75, 1.97, 1.63],
    }),
    ("JG30_KF_CM45", "S7", {
        "membrane_biofilm": [0.23, 0.25, 0.24, 0.23, 0.35, 0.37, 0.28],
        "mbr_bulk_sludge":   [0.34, 0.36, 0.30, 0.35, 0.37, 0.30, 0.27],
    }),
    ("mle1_48", "S7", {
        "membrane_biofilm": [0.20, 0.33, 0.23, 0.26, 0.47, 0.39, 0.29],
        "mbr_bulk_sludge":   [0.54, 0.65, 0.51, 0.56, 0.49, 0.55, 0.59],
    }),
    ("WCHB1_50", "S7", {
        "membrane_biofilm": [0.08, 0.09, 0.11, 0.10, 0.23, 0.22, 0.09],
        "mbr_bulk_sludge":   [0.22, 0.18, 0.23, 0.18, 0.30, 0.22, 0.19],
    }),

    # --- S8: AOBs and NOBs, CAS and MBR ---
    ("Nitrosomonas", "S8", {
        "cas_bulk_sludge":  [0.74, 0.78, 0.62, 0.73, 0.68, 0.67, 0.67],
        "mbr_bulk_sludge":  [0.67, 0.53, 0.40, 0.48, 0.61, 0.46, 0.39],
    }),
    ("Nitrospira", "S8", {
        "cas_bulk_sludge":  [1.96, 2.02, 2.30, 1.79, 1.69, 2.16, 2.05],
        "mbr_bulk_sludge":  [3.63, 3.67, 4.17, 4.23, 4.37, 4.20, 3.58],
    }),
    ("Candidatus_Nitrotoga", "S8", {
        "cas_bulk_sludge":  [0.13, 0.18, 0.14, 0.15, 0.10, 0.07, 0.11],
        "mbr_bulk_sludge":  [0.00, 0.00, 0.00, 0.00, 0.04, 0.02, 0.02],
    }),

    # --- S9: PAOs, CAS and MBR ---
    ("Candidatus_Accumulibacter", "S9", {
        "cas_bulk_sludge":  [0.51, 0.54, 0.45, 0.45, 0.42, 0.52, 0.45],
        "mbr_bulk_sludge":  [0.06, 0.08, 0.07, 0.08, 0.15, 0.10, 0.11],
    }),
    ("Tetrasphaera", "S9", {
        "cas_bulk_sludge":  [2.62, 3.06, 2.72, 2.62, 4.06, 3.26, 3.18],
        "mbr_bulk_sludge":  [0.28, 0.32, 0.29, 0.23, 1.34, 1.16, 0.98],
    }),
]

long_rows = []
for genus, source_table, sample_type_series in weekly_genus_data:
    for sample_type, weekly_values in sample_type_series.items():
        for week_idx, value in enumerate(weekly_values, start=1):
            long_rows.append({
                "genus": genus,
                "source_table": source_table,
                "sample_type": sample_type,
                "week": week_idx,
                "relative_abundance_pct": value,
            })

with open(os.path.join(OUT_DIR, "genus_weekly_abundance.csv"), "w", newline="") as f:
    fieldnames = ["genus", "source_table", "sample_type", "week", "relative_abundance_pct"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(long_rows)
print("Wrote genus_weekly_abundance.csv:", len(long_rows), "rows")


# ---------------------------------------------------------------------------
# 3. S6 Table -> otu_overall_summary.csv (NOT weekly -- overall min/max/avg)
# ---------------------------------------------------------------------------
# A representative subset transcribed from S6 (top OTUs referenced elsewhere
# in this project, e.g. genera also appearing in the fouling-literature
# reference table). Extend this list later if the full top-100 is needed.
otu_summary_rows = [
    # otu_id, taxonomy, sample_type, min_pct, max_pct, avg_pct
    ("OTU_3", "p__Actinobacteria g__Gordonia", "cas_bulk_sludge", 0.25, 0.36, 0.30),
    ("OTU_3", "p__Actinobacteria g__Gordonia", "mbr_bulk_sludge", 1.24, 2.26, 1.73),
    ("OTU_3", "p__Actinobacteria g__Gordonia", "membrane_biofilm", 1.95, 5.36, 3.57),

    ("OTU_1", "p__Chloroflexi g__B45", "cas_bulk_sludge", 2.11, 2.78, 2.50),
    ("OTU_1", "p__Chloroflexi g__B45", "mbr_bulk_sludge", 6.24, 10.17, 8.31),
    ("OTU_1", "p__Chloroflexi g__B45", "membrane_biofilm", 5.19, 10.66, 7.24),

    ("OTU_23", "c__Betaproteobacteria g__Hydrogenophaga", "cas_bulk_sludge", 0.13, 0.20, 0.16),
    ("OTU_23", "c__Betaproteobacteria g__Hydrogenophaga", "mbr_bulk_sludge", 0.32, 0.40, 0.36),
    ("OTU_23", "c__Betaproteobacteria g__Hydrogenophaga", "membrane_biofilm", 0.19, 8.27, 2.12),

    ("OTU_11", "c__Betaproteobacteria g__Limnohabitans", "cas_bulk_sludge", 0.00, 0.01, 0.00),
    ("OTU_11", "c__Betaproteobacteria g__Limnohabitans", "mbr_bulk_sludge", 0.00, 0.01, 0.00),
    ("OTU_11", "c__Betaproteobacteria g__Limnohabitans", "membrane_biofilm", 0.00, 13.34, 3.70),

    ("OTU_2726", "c__Betaproteobacteria g__Malikia", "cas_bulk_sludge", 0.02, 0.08, 0.04),
    ("OTU_2726", "c__Betaproteobacteria g__Malikia", "mbr_bulk_sludge", 0.03, 0.25, 0.07),
    ("OTU_2726", "c__Betaproteobacteria g__Malikia", "membrane_biofilm", 0.04, 4.81, 1.46),

    ("OTU_24", "p__Actinobacteria g__Tetrasphaera", "cas_bulk_sludge", 2.32, 3.56, 2.71),
    ("OTU_24", "p__Actinobacteria g__Tetrasphaera", "mbr_bulk_sludge", 0.18, 1.17, 0.55),
    ("OTU_24", "p__Actinobacteria g__Tetrasphaera", "membrane_biofilm", 0.13, 0.54, 0.29),
]

with open(os.path.join(OUT_DIR, "otu_overall_summary.csv"), "w", newline="") as f:
    fieldnames = ["otu_id", "taxonomy", "sample_type", "min_pct", "max_pct", "avg_pct"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for row in otu_summary_rows:
        writer.writerow(dict(zip(fieldnames, row)))
print("Wrote otu_overall_summary.csv:", len(otu_summary_rows), "rows")
print("\nNOTE: otu_overall_summary.csv is a representative subset of S6's top-100")
print("OTUs (the genera most relevant to this project), not the full table.")
print("Extend otu_summary_rows above if the complete top-100 list is needed later.")
