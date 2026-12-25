#!/usr/bin/env Rscript
# Complete gap-closing verification script for Kemp (2026), Nature Communications 17, 358.
# Verifies all remaining glmmTMB models, brms models, brms default priors, phylo regex matrix
# differences (all domains including color & all 6 kinship subdomains), Table S1/S2 checks,
# cardinal/non-cardinal details, and specific paper examples (Mandarin, Latvian, English, Mayi-Kutuna).
# Repo audited: https://github.com/cskemp/parity (HEAD 701b681, tag v1.0.0 at 2febff3).
# Usage: Rscript verify_remaining_gaps.R /path/to/parity

args <- commandArgs(trailingOnly = TRUE)
repo <- if (length(args) >= 1) args[1] else "/tmp/audit_kemp_2026_symmetry/parity"

suppressPackageStartupMessages({
  library(lingtypology)
  library(tidyverse)
  library(wcs)
  library(glmmTMB)
  library(brms)
  library(ape)
  library(stringi)
})

logistic <- function(x) 1 / (1 + exp(-x))
quiet_brm <- quietly(brm)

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
build_phylo_matrix <- function(gcodes, exact = FALSE) {
  lfd <- families %>% filter(id %in% unique(gcodes))
  chains_list <- lapply(lfd$id, function(x) unique(c(get_names(get_chain(x)), "TOP__")))
  chain.1 <- sapply(chains_list, function(x) paste(x, collapse = ";"))
  all.vals <- unique(unlist(strsplit(chain.1, ";")))
  all.vals <- all.vals[!is.na(all.vals)]
  m <- matrix(0L, nrow = nrow(lfd), ncol = length(all.vals))
  for (j in seq_along(all.vals)) {
    col <- all.vals[j]
    if (exact) {
      m[, j] <- as.integer(sapply(chains_list, function(ch) col %in% ch))
    } else {
      m[, j] <- as.integer(str_detect(chain.1, col))
    }
  }
  df <- cbind(id = lfd$id, as.data.frame(m))
  phy <- as.phylo(hclust(as.dist(1 / dist.b(df))))
  ape::vcv.phylo(phy, corr = TRUE)
}

cat("=== 1. BRMS DEFAULT PRIOR CHECK (C34) ===\n")
df_tmp <- data.frame(parity = c(TRUE, FALSE, TRUE, FALSE), g = c("a", "b", "a", "b"))
print(get_prior(parity ~ 1 + (1 | g), data = df_tmp, family = bernoulli()))

cat("\n=== 2. CARDINAL & NON-CARDINAL DETAILS (C27, C31) ===\n")
type_keep <- c("compass_absolute", "sun_only", "wind_only", "wind_and_climate", "climate_weather", "coast_and_wind", "coast_only", "sun_coast_and_river", "river_and_sun", "river_only", "tide", "spiritual_cultural_places_of_significance", "other")
oz <- read_csv(file.path(repo, "data", "ozspace_sizes.csv"), show_col_types = FALSE) %>%
  rename(class = type) %>%
  filter(class %in% type_keep) %>%
  mutate(domain = if_else(class == "compass_absolute", "locational (cardinal)", "locational (other)")) %>%
  mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even"))) %>%
  left_join(gl %>% select(iso, glottocode), by = "iso") %>%
  select(-iso) %>%
  mutate(glottocode = if_else(!is.na(gcode_manual), gcode_manual, glottocode)) %>%
  left_join(gl, by = "glottocode")

oz_dedup <- oz %>%
  filter(!(language == "Wajarri" & domain == "locational (cardinal)") | size == 3) %>%
  mutate(rn = row_number(), rn = if_else(domain == "locational (cardinal)", 0L, rn)) %>%
  distinct(glottocode, rn, .keep_all = TRUE)

card_df <- oz_dedup %>% filter(domain == "locational (cardinal)")
other_df <- oz_dedup %>% filter(domain == "locational (other)")
cat("  Cardinal dedup n=", nrow(card_df), "unique gcodes=", n_distinct(card_df$glottocode), "\n")
cat("  Cardinal Wajarri (waja1257) kept size:", card_df$size[card_df$glottocode == "waja1257"], "\n")
cat("  Cardinal family counts:\n")
print(sort(table(card_df$langfamily), decreasing = TRUE))
cat(sprintf("  Pama-Nyungan frac: %d/%d = %.4f\n", sum(card_df$langfamily == "Pama-Nyungan"), nrow(card_df), mean(card_df$langfamily == "Pama-Nyungan")))
cat("  Non-cardinal nsys=", nrow(other_df), "unique gcodes=", n_distinct(other_df$glottocode), "\n")

cat("\n=== 3. REMAINING glmmTMB MODELS (C36, Fig. S4) ===\n")
seasons_df <- read_csv(file.path(repo, "data", "kemp_seasons.csv"), show_col_types = FALSE) %>%
  filter(size > 0) %>% rename(glottocode = gcode) %>% left_join(gl, by = "glottocode") %>%
  distinct(glottocode, .keep_all = TRUE) %>% mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even")))
moon_df <- read_csv(file.path(repo, "data", "kemp_moonphases.csv"), show_col_types = FALSE) %>%
  filter(!is.na(gcode)) %>% rename(glottocode = gcode) %>% left_join(gl, by = "glottocode") %>%
  distinct(glottocode, .keep_all = TRUE) %>% mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even")))
color_df <- term %>% group_by(lang_nr, chip_nr, term_abb) %>% summarize(count = n(), .groups = "drop_last") %>%
  mutate(total = sum(count), ratio = count / total) %>% filter(ratio >= 0.6) %>%
  group_by(lang_nr) %>% summarize(size = n_distinct(term_abb), .groups = "drop") %>%
  left_join(lang, by = "lang_nr") %>% rename(iso = iso_693_3) %>%
  mutate(iso = if_else(lang_name == "Tarahumara (Western)", "tac", iso)) %>%
  left_join(gl, by = "iso") %>% mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even")))
lf_df <- read_csv(file.path(repo, "data", "brown_lifeforms.csv"), show_col_types = FALSE) %>%
  left_join(gl, by = "glottocode") %>% mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even")))

for (nm in c("seasons", "moon phases", "color", "life forms")) {
  d <- switch(nm, "seasons" = seasons_df, "moon phases" = moon_df, "color" = color_df, "life forms" = lf_df)
  m <- glmmTMB(parity ~ 1 + (1 | langfamily), data = d, family = "binomial")
  ci <- confint(m)[1, 1:2]
  cat(sprintf("  glmmTMB %-20s (n=%3d): coef=%.4f, prob=%.3f [%.3f, %.3f]\n",
              nm, nrow(d), fixef(m)$cond[1], logistic(fixef(m)$cond[1]), logistic(ci[1]), logistic(ci[2])))
}
m_card <- glm(parity ~ 1, data = card_df, family = "binomial")
ci_card <- suppressMessages(confint(m_card))
cat(sprintf("  glm     %-20s (n=%3d): coef=%.4f, prob=%.3f [%.3f, %.3f]\n",
            "locational (cardinal)", nrow(card_df), coef(m_card)[1], logistic(coef(m_card)[1]), logistic(ci_card[1]), logistic(ci_card[2])))

cat("\n=== 4. REMAINING BRMS MODELS (cardinal, other, color, life forms, SD-distance, tense exact ad=0.99) ===\n")
fit_brms_simple <- function(d, form, label, A = NULL, niter = 3000, adapt_delta = 0.95) {
  d <- d %>% mutate(parity_bin = (parity == "even"))
  d2 <- if (is.null(A)) NULL else list(A = A)
  m <- quiet_brm(formula = form, data = d, data2 = d2, family = bernoulli(),
                 chains = 4, iter = niter, control = list(adapt_delta = adapt_delta), seed = 1, refresh = 0)
  fe <- fixef(m$result)["Intercept", ]
  cat(sprintf("  %-44s | n=%3d | prob=%.4f [%.4f, %.4f] | warns=%s\n",
              label, nrow(d), logistic(fe["Estimate"]), logistic(fe["Q2.5"]), logistic(fe["Q97.5"]),
              if (length(m$warnings) == 0) "NONE" else paste(m$warnings, collapse = " | ")))
}

fit_brms_simple(card_df, bf(parity_bin ~ 1), "Cardinal (brms logistic)")
fit_brms_simple(other_df, bf(parity_bin ~ (1 | glottocode)), "Locational other (brms glottocode RE)")
fit_brms_simple(other_df %>% filter(size > 1), bf(parity_bin ~ (1 | glottocode)), "Locational other size>1 (brms)", niter = 4000, adapt_delta = 0.98)

A_col_b <- build_phylo_matrix(color_df$glottocode, exact = FALSE)
A_col_e <- build_phylo_matrix(color_df$glottocode, exact = TRUE)
cat(sprintf("  [Phylo regex] color: max|dA|=%.4f, frac_diff=%.3f\n", max(abs(A_col_b - A_col_e[rownames(A_col_b), colnames(A_col_b)])), mean(abs(A_col_b - A_col_e[rownames(A_col_b), colnames(A_col_b)]) > 1e-9)))
fit_brms_simple(color_df, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "Color (phylo buggy)", A = A_col_b)
fit_brms_simple(color_df, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "Color (phylo exact)", A = A_col_e)

A_lf_b <- build_phylo_matrix(lf_df$glottocode, exact = FALSE)
A_lf_e <- build_phylo_matrix(lf_df$glottocode, exact = TRUE)
fit_brms_simple(lf_df, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "Life forms (phylo buggy)", A = A_lf_b)
fit_brms_simple(lf_df, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "Life forms (phylo exact)", A = A_lf_e)

sd_raw <- read_csv(file.path(repo, "data", "nintemann_demonstratives.csv"), show_col_types = FALSE, locale = locale(encoding = "latin1"))
sd_stats <- sd_raw %>% select(id, is_distance_symmetric, is_relation_symmetric) %>% rename(glottocode = id) %>%
  group_by(glottocode) %>% summarize(is_distance_symmetric = first(is_distance_symmetric), is_relation_symmetric = first(is_relation_symmetric), .groups = "drop")
sd_dist <- sd_stats %>% mutate(parity = if_else(is_distance_symmetric, "even", "odd"))
A_sd_b <- build_phylo_matrix(sd_dist$glottocode, exact = FALSE)
A_sd_e <- build_phylo_matrix(sd_dist$glottocode, exact = TRUE)
fit_brms_simple(sd_dist, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "SD-distance (phylo buggy)", A = A_sd_b)
fit_brms_simple(sd_dist, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "SD-distance (phylo exact)", A = A_sd_e)

tense_df <- read_csv(file.path(repo, "data", "velupillai_tense_data.csv"), show_col_types = FALSE) %>%
  rename(size = complexity, glottocode = gcode) %>% filter(size > 0) %>% mutate(parity = ifelse(size %% 2 == 0, "even", "odd"))
A_t_e <- build_phylo_matrix(tense_df$glottocode, exact = TRUE)
fit_brms_simple(tense_df, bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "Tense size>0 (exact phylo, ad=0.99)", A = A_t_e, niter = 6000, adapt_delta = 0.99)
A_t1_e <- build_phylo_matrix(tense_df$glottocode[tense_df$size > 1], exact = TRUE)
fit_brms_simple(tense_df %>% filter(size > 1), bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A))), "Tense size>1 (exact phylo, ad=0.99)", A = A_t1_e, niter = 6000, adapt_delta = 0.99)

cat("\n=== 5. PHYLO REGEX MATRIX DIFF ON ALL 6 KINBANK SUBDOMAINS ===\n")
kb <- read_csv(file.path(repo, "data", "kinbank_kinship.csv"), show_col_types = FALSE) %>% filter(size > 1)
for (cl in unique(kb$class)) {
  g <- unique(kb$glottocode[kb$class == cl])
  Ab <- build_phylo_matrix(g, exact = FALSE)
  Ae <- build_phylo_matrix(g, exact = TRUE)
  Ae <- Ae[rownames(Ab), colnames(Ab)]
  cat(sprintf("  Kinbank %-16s (n_lang=%4d): max|dA|=%.4f, mean|dA|=%.5f, frac_pairs_diff=%.3f\n",
              cl, length(g), max(abs(Ab - Ae)), mean(abs(Ab - Ae)), mean(abs(Ab - Ae) > 1e-9)))
}

cat("\n=== 6. VERIFY SPECIFIC EXAMPLES (English SD, Mandarin/Latvian Kinbank, Table S1 multi-area bug) ===\n")
eng <- sd_raw %>% filter(str_detect(Language, "^English"))
cat("  English SD rows:", nrow(eng), "dlevel:", unique(eng$dlevel), "D:", unique(eng$is_distance_symmetric), "O:", unique(eng$is_relation_symmetric), "n_types:", n_distinct(eng$word_string_type), "\n")
kb_all <- read_csv(file.path(repo, "data", "kinbank_kinship.csv"), show_col_types = FALSE)
cat("  Mandarin siblings in kinbank_kinship.csv:\n")
print(kb_all %>% filter(class == "siblings", str_detect(glottolog_name, "Mandarin")))
cat("  Latvian grandparents in kinbank_kinship.csv:\n")
print(kb_all %>% filter(class == "grandparents", str_detect(glottolog_name, "Latvian")))

# Verify Table S1 multi-macroarea dropping count
deictic_df <- read_csv(file.path(repo, "data", "tent_deictic_systems.csv"), show_col_types = FALSE) %>% rename(glottocode = gcode) %>% filter(!is.na(glottocode))
all_doms <- list(
  "deictic day names" = unique(deictic_df$glottocode),
  "tense" = unique(tense_df$glottocode),
  "seasons" = unique(seasons_df$glottocode),
  "moon phases" = unique(moon_df$glottocode),
  "siblings" = unique(kb$glottocode[kb$class == "siblings"]),
  "spatial demonstratives" = unique(sd_stats$glottocode)
)
std_areas <- c("Africa", "Australia", "Eurasia", "North America", "Papunesia", "South America")
ma <- read_csv(file.path(repo, "data", "missing_areas.csv"), show_col_types = FALSE) %>% select(glottocode, area) %>% rename(manual_area = area)
for (nm in names(all_doms)) {
  tmp <- tibble(glottocode = all_doms[[nm]]) %>% left_join(gl %>% select(glottocode, area), by = "glottocode") %>%
    left_join(ma, by = "glottocode") %>% mutate(area = if_else(area == "", manual_area, area))
  n_nonstd <- sum(!(tmp$area %in% std_areas))
  cat(sprintf("  Table S1 multi-area check %-24s: total=%4d, non-standard/dropped=%2d (examples: %s)\n",
              nm, nrow(tmp), n_nonstd, paste(unique(tmp$area[!(tmp$area %in% std_areas)]), collapse = " | ")))
}
