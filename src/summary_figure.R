# summary_figure.R
# Redraws the summary bar chart with correction status shown.
# Needs results/tables/correlation_results_R_BH.csv (made by correlation_analysis.R).

res <- read.csv("results/tables/correlation_results_R_BH.csv")
res <- res[order(res$spearman_rho), ]   # smallest rho at the bottom, largest at the top

labels <- paste(res$genus, res$sample_type, res$performance_metric, sep = " | ")
cols <- ifelse(res$survives_FDR05, "#8B0000",
               ifelse(res$flagged,        "#E08080", "#A0AEC0"))

dir.create("results/figures", showWarnings = FALSE, recursive = TRUE)
png("results/figures/correlation_summary_R.png", width = 1400, height = 2000, res = 150)

par(mar = c(4.5, 20, 4, 1))
barplot(res$spearman_rho, horiz = TRUE, names.arg = labels, las = 1,
        col = cols, border = NA, cex.names = 0.45, xlim = c(-1, 1),
        xlab = "Spearman rho", cex.main = 0.9,
        main = paste0("All ", nrow(res), " genus/sample-type correlations vs. flux and SS\n",
                      "(n = 7 weeks; exploratory, not confirmatory)"))
abline(v = 0)
legend("topleft", inset = c(0.01, 0.01),
       legend = c("p < 0.05 after BH correction",
                  "p < 0.05 before correction only",
                  "not significant"),
       fill = c("#8B0000", "#E08080", "#A0AEC0"), border = NA, cex = 0.6,
       bg = "white", box.col = "grey70")

dev.off()