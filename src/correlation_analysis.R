# correlation_analysis.R
# R version of src/correlation_analysis.py, with two additions:
#   1. Benjamini-Hochberg correction across ALL tests (false discovery rate)
#   2. rho_week: how strongly each genus trends with week number, to flag
#      correlations that may just reflect a shared time trend
#
# Run from the project root (the folder that contains data/, src/, results/).

genus_df <- read.csv("data/processed/genus_weekly_abundance.csv")
perf_df  <- read.csv("data/processed/performance_data.csv")

# ---- 1. Spearman correlation of each genus against one performance metric ----
run_correlations <- function(genus_df, perf_df, metric) {
  merged <- merge(genus_df, perf_df[, c("week", metric)], by = "week", all.x = TRUE)
  
  combos <- unique(merged[, c("genus", "sample_type")])
  out <- list()
  
  for (i in seq_len(nrow(combos))) {
    sub <- merged[merged$genus == combos$genus[i] &
                    merged$sample_type == combos$sample_type[i], ]
    sub <- sub[!is.na(sub[[metric]]) & !is.na(sub$relative_abundance_pct), ]
    if (nrow(sub) < 4) next
    
    n   <- nrow(sub)
    rho <- suppressWarnings(
      cor(sub$relative_abundance_pct, sub[[metric]], method = "spearman")
    )
    tstat <- rho * sqrt((n - 2) / (1 - rho^2))
    p     <- 2 * pt(-abs(tstat), df = n - 2)
    
    out[[length(out) + 1]] <- data.frame(
      genus = combos$genus[i],
      sample_type = combos$sample_type[i],
      performance_metric = metric,
      n_weeks = n,
      spearman_rho = rho,
      p_value = p
    )
  }
  do.call(rbind, out)
}

res_flux <- run_correlations(genus_df, perf_df, "permeate_flux_Lh")
res_ss   <- run_correlations(genus_df, perf_df, "SS_gL")
all_results <- rbind(res_flux, res_ss)
all_results$flagged <- !is.na(all_results$p_value) & all_results$p_value < 0.05

# ---- 2. Multiple-testing correction (Benjamini-Hochberg) ----
all_results$p_adj_BH <- p.adjust(all_results$p_value, method = "BH")
all_results$survives_FDR05 <- !is.na(all_results$p_adj_BH) & all_results$p_adj_BH < 0.05

# ---- 3. Time trend of each genus (rho_week) ----
trend <- do.call(rbind, lapply(
  split(genus_df, list(genus_df$genus, genus_df$sample_type), drop = TRUE),
  function(d) data.frame(
    genus = d$genus[1], sample_type = d$sample_type[1],
    rho_week = suppressWarnings(cor(d$week, d$relative_abundance_pct,
                                    method = "spearman", use = "complete.obs"))
  )
))
all_results <- merge(all_results, trend, by = c("genus", "sample_type"), all.x = TRUE)
all_results <- all_results[order(all_results$p_value), ]

# ---- 4. Summary ----
cat("Tests run:", nrow(all_results), "\n")
cat("Below p < 0.05 (uncorrected):", sum(all_results$flagged),
    "- expected by chance alone: about", round(0.05 * nrow(all_results), 1), "\n")
cat("Surviving BH correction (FDR 5%):", sum(all_results$survives_FDR05), "\n")
cat("Genus/sample-type pairs trending strongly with week (|rho_week| >= 0.9):",
    sum(abs(trend$rho_week) >= 0.9, na.rm = TRUE), "of", nrow(trend), "\n\n")

print(head(all_results[, c("genus", "sample_type", "performance_metric",
                           "spearman_rho", "p_value", "p_adj_BH", "rho_week")], 6),
      digits = 3)

# ---- 5. Save ----
dir.create("results/tables", showWarnings = FALSE, recursive = TRUE)
write.csv(all_results, "results/tables/correlation_results_R_BH.csv", row.names = FALSE)