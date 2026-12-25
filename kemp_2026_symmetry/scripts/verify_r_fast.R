#!/usr/bin/env Rscript
# Fast R verification script for Kemp (2026), Nature Communications 17, 358
# Repo audited: https://github.com/cskemp/parity (HEAD 701b681, tag v1.0.0 at 2febff3)
# Usage: Rscript verify_r_fast.R /path/to/parity

args <- commandArgs(trailingOnly = TRUE)
repo <- if (length(args) >= 1) args[1] else "/tmp/audit_kemp_2026_symmetry/parity"

suppressPackageStartupMessages({
  library(lingtypology)
  library(tidyverse)
  library(wcs)
  library(glmmTMB)
  library(ape)
})

cat("=== 1. PACKAGE VERSIONS ===\n")
for (p in c("lingtypology", "glmmTMB", "brms", "wcs", "ape")) {
  cat(sprintf("  %s: %s\n", p, as.character(packageVersion(p))))
}

uniques <- c("", "Bookkeeping", "Mixed Language", "Pidgin", "Sign Language", "Speech register", "Unattested", "Unclassifiable")
gl <- glottolog %>%
  select(language, glottocode, iso, area, affiliation, longitude, latitude) %>%
  mutate(glottolog_langname = str_replace(language, " \\(.*\\)", "")) %>%
  mutate(langfamily = affiliation) %>%
  mutate(langfamily_split = str_split(affiliation, ", ")) %>%
  mutate(langfamily = map_chr(langfamily_split, 1)) %>%
  mutate(rownum = row_number()) %>%
  mutate(langfamily = if_else(langfamily %in% uniques, paste0(langfamily, rownum), langfamily)) %>%
  select(-language, -langfamily_split, -rownum)

cat("\n=== 2. GLOTTOLOG AREA NA vs EMPTY STRING CHECK ===\n")
cat("  gl rows:", nrow(gl), "| area=='' :", sum(gl$area == "", na.rm = TRUE), "| is.na(area):", sum(is.na(gl$area)), "\n")

cat("\n=== 3. WCS COLOR CHECK (60% threshold & sensitivity) ===\n")
for (thr in c(0.5, 0.6, 0.7, 0.8)) {
  mr <- term %>%
    group_by(lang_nr, chip_nr, term_abb) %>%
    summarize(count = n(), .groups = "drop_last") %>%
    mutate(total = sum(count), ratio = count / total) %>%
    filter(ratio >= thr)
  cd <- mr %>%
    group_by(lang_nr) %>%
    summarize(size = length(unique(term_abb)), .groups = "drop") %>%
    left_join(lang, by = "lang_nr") %>%
    rename(iso = "iso_693_3") %>%
    mutate(iso = if_else(lang_name == "Tarahumara (Western)", "tac", iso)) %>%
    left_join(gl, by = "iso")
  n_even <- sum(cd$size %% 2 == 0)
  n_odd <- sum(cd$size %% 2 == 1)
  cat(sprintf("  thr=%.1f: n_rows=%d, uniq_lang_nr=%d, uniq_gcode=%d, NA_gcode=%d | odd=%d, even=%d (%.3f)\n",
              thr, nrow(cd), length(unique(cd$lang_nr)), length(unique(cd$glottocode)), sum(is.na(cd$glottocode)),
              n_odd, n_even, n_even / nrow(cd)))
  if (thr == 0.6) {
    print(table(cd$size))
  }
}

cat("\n=== 4. DEICTIC glmmTMB WITH vs WITHOUT NA GLOTTOCODE ===\n")
deictic_data <- read_csv(file.path(repo, "data", "tent_deictic_systems.csv"), show_col_types = FALSE) %>%
  rename(size = complexity)
deictic_stats <- deictic_data %>%
  select(gcode, phylum_family, size) %>%
  mutate(parity = factor(size %% 2, label = c("even", "odd"))) %>%
  mutate(parity = factor(parity, levels = c("odd", "even"))) %>%
  rename(glottocode = gcode) %>%
  left_join(gl, by = "glottocode")
m_with_na <- glmmTMB(parity ~ 1 + (1 | langfamily), data = deictic_stats, family = "binomial")
m_no_na <- glmmTMB(parity ~ 1 + (1 | langfamily), data = deictic_stats %>% filter(!is.na(glottocode)), family = "binomial")
cat("  glmmTMB with NA row:    nobs =", nobs(m_with_na), "coef =", fixef(m_with_na)$cond[1], "CI =", confint(m_with_na)[1, 1:2], "\n")
cat("  glmmTMB without NA row: nobs =", nobs(m_no_na), "coef =", fixef(m_no_na)$cond[1], "CI =", confint(m_no_na)[1, 1:2], "\n")

cat("\n=== 5. TENSE & LOCATIONAL (OTHER) & KINBANK SENSITIVITY TO size > 1 (glmmTMB) ===\n")
logistic <- function(x) 1 / (1 + exp(-x))

tense_data <- read_csv(file.path(repo, "data", "velupillai_tense_data.csv"), show_col_types = FALSE) %>%
  rename(size = complexity) %>%
  filter(size > 0) %>%
  rename(glottocode = gcode) %>%
  mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even"))) %>%
  left_join(gl, by = "glottocode")

m_tense_all <- glmmTMB(parity ~ 1 + (1 | langfamily), data = tense_data, family = "binomial")
m_tense_gt1 <- glmmTMB(parity ~ 1 + (1 | langfamily), data = tense_data %>% filter(size > 1), family = "binomial")
cat(sprintf("  Tense (size>0, n=%d): prob=%.4f [%.4f, %.4f]\n",
            nrow(tense_data), logistic(fixef(m_tense_all)$cond[1]), logistic(confint(m_tense_all)[1,1]), logistic(confint(m_tense_all)[1,2])))
cat(sprintf("  Tense (size>1, n=%d): prob=%.4f [%.4f, %.4f]\n",
            nrow(tense_data %>% filter(size > 1)), logistic(fixef(m_tense_gt1)$cond[1]), logistic(confint(m_tense_gt1)[1,1]), logistic(confint(m_tense_gt1)[1,2])))

oz <- read_csv(file.path(repo, "data", "ozspace_sizes.csv"), show_col_types = FALSE) %>%
  rename(class = type) %>%
  filter(class %in% c("sun_only", "wind_only", "wind_and_climate", "climate_weather", "coast_and_wind", "coast_only", "sun_coast_and_river", "river_and_sun", "river_only", "tide", "spiritual_cultural_places_of_significance", "other")) %>%
  mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even"))) %>%
  left_join(gl %>% select(iso, glottocode), by = "iso") %>%
  mutate(glottocode = if_else(!is.na(gcode_manual), gcode_manual, glottocode))
m_oz_all <- glmmTMB(parity ~ 1 + (1 | glottocode), data = oz, family = "binomial")
m_oz_gt1 <- glmmTMB(parity ~ 1 + (1 | glottocode), data = oz %>% filter(size > 1), family = "binomial")
cat(sprintf("  Locational other (size>0, n=%d): prob=%.4f [%.4f, %.4f]\n",
            nrow(oz), logistic(fixef(m_oz_all)$cond[1]), logistic(confint(m_oz_all)[1,1]), logistic(confint(m_oz_all)[1,2])))
cat(sprintf("  Locational other (size>1, n=%d): prob=%.4f [%.4f, %.4f]\n",
            nrow(oz %>% filter(size > 1)), logistic(fixef(m_oz_gt1)$cond[1]), logistic(confint(m_oz_gt1)[1,1]), logistic(confint(m_oz_gt1)[1,2])))

kb <- read_csv(file.path(repo, "data", "kinbank_kinship.csv"), show_col_types = FALSE) %>%
  left_join(gl, by = "glottocode") %>%
  mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even")))
for (cl in unique(kb$class)) {
  sub_gt1 <- kb %>% filter(class == cl, size > 1)
  sub_all <- kb %>% filter(class == cl)
  m1 <- glmmTMB(parity ~ 1 + (1 | glottocode) + (1 | langfamily), data = sub_gt1, family = "binomial")
  m2 <- glmmTMB(parity ~ 1 + (1 | glottocode) + (1 | langfamily), data = sub_all, family = "binomial")
  cat(sprintf("  Kinbank %-16s | size>1 (n=%4d): %.3f [%.3f, %.3f] | incl size=1 (n=%4d): %.3f [%.3f, %.3f]\n",
              cl, nrow(sub_gt1), logistic(fixef(m1)$cond[1]), logistic(confint(m1)[1,1]), logistic(confint(m1)[1,2]),
              nrow(sub_all), logistic(fixef(m2)$cond[1]), logistic(confint(m2)[1,1]), logistic(confint(m2)[1,2])))
}

cat("\n=== 6. GENERATE_PHYLOGENIES.R REGEX/SUBSTRING BUG AUDIT ===\n")
families <- read_csv(file.path(repo, "data", "languoid.csv"), show_col_types = FALSE)
get_parent <- function(.id, db = families) db[db$id == .id, ]$parent_id
get_names <- function(.idf, db = families) sapply(.idf, function(.id) db[db$id == .id, ]$name)
get_chain <- function(.id) {
  cid <- .id
  pid <- get_parent(cid)
  chain <- c(.id, pid)
  while (!is.na(pid)) {
    pid <- get_parent(cid)
    if (!is.na(pid)) chain <- c(chain, pid)
    cid <- pid
  }
  chain[!is.na(chain)]
}
dist.b <- function(X) {
  m <- as.matrix(as.data.frame(X)[, -1])
  rownames(m) <- as.data.frame(X)[, 1]
  m <- cbind(1:nrow(m), m)
  apply(m, 1, function(r) {
    r[r == 0] <- -1
    rowSums(t(t(m[, -1]) == r[-1]))
  })
}

check_phylo_regex <- function(gcodes, label) {
  lfd <- families %>% filter(id %in% unique(gcodes))
  chains_list <- lapply(lfd$id, function(x) unique(c(get_names(get_chain(x)), "TOP__")))
  chain.1 <- sapply(chains_list, function(x) paste(x, collapse = ";"))
  all.vals <- unique(unlist(strsplit(chain.1, ";")))
  all.vals <- all.vals[!is.na(all.vals)]

  # Buggy str_detect (exact repo logic) vs exact token match
  regex_errors <- 0
  false_pos_cols <- c()
  m_buggy <- matrix(0L, nrow = nrow(lfd), ncol = length(all.vals))
  m_exact <- matrix(0L, nrow = nrow(lfd), ncol = length(all.vals))
  for (j in seq_along(all.vals)) {
    col <- all.vals[j]
    exact_vec <- as.integer(sapply(chains_list, function(ch) col %in% ch))
    m_exact[, j] <- exact_vec
    bug_vec <- tryCatch(as.integer(str_detect(chain.1, col)), error = function(e) { regex_errors <<- regex_errors + 1; rep(-1L, length(chain.1)) })
    m_buggy[, j] <- bug_vec
    if (any(bug_vec != exact_vec)) {
      false_pos_cols <- c(false_pos_cols, col)
    }
  }
  # Compare resulting vcv.phylo(corr=TRUE) matrices
  df_b <- as.data.frame(m_buggy); df_b <- cbind(id = lfd$id, df_b)
  df_e <- as.data.frame(m_exact); df_e <- cbind(id = lfd$id, df_e)
  A_b <- ape::vcv.phylo(as.phylo(hclust(as.dist(1 / dist.b(df_b)))), corr = TRUE)
  A_e <- ape::vcv.phylo(as.phylo(hclust(as.dist(1 / dist.b(df_e)))), corr = TRUE)
  A_e <- A_e[rownames(A_b), colnames(A_b)]
  max_diff <- max(abs(A_b - A_e))
  mean_diff <- mean(abs(A_b - A_e))
  frac_diff <- mean(abs(A_b - A_e) > 1e-9)
  cat(sprintf("  %-22s: n_lang=%4d, clades=%4d, regex_errs=%d, mismatched_cols=%3d, max|dA|=%.4f, mean|dA|=%.5f, frac_pairs_diff=%.3f\n",
              label, nrow(lfd), length(all.vals), regex_errors, length(false_pos_cols), max_diff, mean_diff, frac_diff))
  if (length(false_pos_cols) > 0) {
    cat("    sample mismatched clades:", paste(head(false_pos_cols, 8), collapse = " | "), "\n")
  }
}

check_phylo_regex(deictic_stats$glottocode[!is.na(deictic_stats$glottocode)], "deictic day names")
check_phylo_regex(tense_data$glottocode, "tense")
seasons_data <- read_csv(file.path(repo, "data", "kemp_seasons.csv"), show_col_types = FALSE) %>% filter(size > 0)
check_phylo_regex(seasons_data$gcode, "seasons")
moon_data <- read_csv(file.path(repo, "data", "kemp_moonphases.csv"), show_col_types = FALSE) %>% filter(!is.na(gcode))
check_phylo_regex(moon_data$gcode, "moon phases")
lf_data <- read_csv(file.path(repo, "data", "brown_lifeforms.csv"), show_col_types = FALSE)
check_phylo_regex(lf_data$glottocode, "life forms")
sd_data <- read_csv(file.path(repo, "data", "nintemann_demonstratives.csv"), show_col_types = FALSE)
check_phylo_regex(sd_data$id, "spatial demonstratives")
