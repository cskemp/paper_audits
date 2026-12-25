#!/usr/bin/env Rscript
# Targeted Bayesian phylogenetic (brms) and bug-fix sensitivity checks for
# Kemp (2026), Nature Communications 17, 358 (DOI: 10.1038/s41467-025-67463-4).
# Repo audited: https://github.com/cskemp/parity (HEAD 701b681, tag v1.0.0 at 2febff3).
# Usage: Rscript verify_r_phylo_sensitivity.R /path/to/parity

args <- commandArgs(trailingOnly = TRUE)
repo <- if (length(args) >= 1) args[1] else "/tmp/audit_kemp_2026_symmetry/parity"

suppressPackageStartupMessages({
  library(lingtypology)
  library(tidyverse)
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

fit_phylo <- function(dstats, label, niter = 3000, adapt_delta = 0.95, exact_phylo = FALSE, multi = FALSE) {
  A <- build_phylo_matrix(dstats$glottocode, exact = exact_phylo)
  dstats <- dstats %>% mutate(parity_bin = (parity == "even"), glottocode_dup = glottocode)
  form <- if (multi) bf(parity_bin ~ 1 + (1 | glottocode_dup) + (1 | gr(glottocode, cov = A))) else bf(parity_bin ~ 1 + (1 | gr(glottocode, cov = A)))
  m <- quiet_brm(formula = form, data = dstats, data2 = list(A = A), family = bernoulli(),
                 chains = 4, iter = niter, control = list(adapt_delta = adapt_delta), seed = 1, refresh = 0)
  fe <- fixef(m$result)["Intercept", ]
  cat(sprintf("  %-48s | n=%4d | logodds=%.4f [%.4f, %.4f] | prob=%.4f [%.4f, %.4f] | warns=%s\n",
              label, nrow(dstats), fe["Estimate"], fe["Q2.5"], fe["Q97.5"],
              logistic(fe["Estimate"]), logistic(fe["Q2.5"]), logistic(fe["Q97.5"]),
              if (length(m$warnings) == 0) "NONE" else paste(m$warnings, collapse = " | ")))
}

cat("=== 1. SPATIAL DEMONSTRATIVES (ORIENTATION/RELATION) BUG CHECK ===\n")
sd <- read_csv(file.path(repo, "data", "nintemann_demonstratives.csv"), show_col_types = FALSE, locale = locale(encoding = "latin1"))
sd_stats <- sd %>%
  select(id, is_distance_symmetric, is_relation_symmetric) %>%
  rename(glottocode = id) %>%
  group_by(glottocode) %>%
  summarize(is_distance_symmetric = first(is_distance_symmetric),
            is_relation_symmetric = first(is_relation_symmetric), .groups = "drop")
sd_rel <- sd_stats %>% mutate(parity = if_else(is_relation_symmetric, "even", "odd"))
fit_phylo(sd_rel, "SD-orient ACTUAL repo (iter=3000, ad=0.95)", niter = 3000, adapt_delta = 0.95, exact_phylo = FALSE)
fit_phylo(sd_rel, "SD-orient REPORTED (iter=10000, ad=0.99)", niter = 10000, adapt_delta = 0.99, exact_phylo = FALSE)
fit_phylo(sd_rel, "SD-orient REPORTED + exact phylo", niter = 10000, adapt_delta = 0.99, exact_phylo = TRUE)

cat("\n=== 2. TENSE PHYLO: size>0 vs size>1 & EXACT PHYLO ===\n")
tense_data <- read_csv(file.path(repo, "data", "velupillai_tense_data.csv"), show_col_types = FALSE) %>%
  rename(size = complexity, glottocode = gcode) %>%
  filter(size > 0) %>%
  mutate(parity = ifelse(size %% 2 == 0, "even", "odd"))
fit_phylo(tense_data, "Tense PUBLISHED (size>0, buggy phylo)", niter = 10000, adapt_delta = 0.95, exact_phylo = FALSE)
fit_phylo(tense_data, "Tense PUBLISHED (size>0, exact phylo)", niter = 10000, adapt_delta = 0.95, exact_phylo = TRUE)
fit_phylo(tense_data %>% filter(size > 1), "Tense size>1 (n=210, exact phylo)", niter = 10000, adapt_delta = 0.95, exact_phylo = TRUE)

cat("\n=== 3. SEASONS, MOON PHASES, DEICTIC: BUGGY vs EXACT PHYLO ===\n")
seasons_data <- read_csv(file.path(repo, "data", "kemp_seasons.csv"), show_col_types = FALSE) %>%
  filter(size > 0) %>%
  rename(glottocode = gcode) %>%
  distinct(glottocode, .keep_all = TRUE) %>%
  mutate(parity = ifelse(size %% 2 == 0, "even", "odd"))
fit_phylo(seasons_data, "Seasons buggy phylo", niter = 3000, adapt_delta = 0.95, exact_phylo = FALSE)
fit_phylo(seasons_data, "Seasons exact phylo", niter = 3000, adapt_delta = 0.95, exact_phylo = TRUE)

moon_data <- read_csv(file.path(repo, "data", "kemp_moonphases.csv"), show_col_types = FALSE) %>%
  filter(!is.na(gcode)) %>%
  rename(glottocode = gcode) %>%
  distinct(glottocode, .keep_all = TRUE) %>%
  mutate(parity = ifelse(size %% 2 == 0, "even", "odd"))
fit_phylo(moon_data, "Moon phases buggy phylo", niter = 3000, adapt_delta = 0.95, exact_phylo = FALSE)
fit_phylo(moon_data, "Moon phases exact phylo", niter = 3000, adapt_delta = 0.95, exact_phylo = TRUE)

deictic_data <- read_csv(file.path(repo, "data", "tent_deictic_systems.csv"), show_col_types = FALSE) %>%
  rename(size = complexity, glottocode = gcode) %>%
  filter(!is.na(glottocode)) %>%
  mutate(parity = ifelse(size %% 2 == 0, "even", "odd"))
fit_phylo(deictic_data, "Deictic buggy phylo", niter = 6000, adapt_delta = 0.98, exact_phylo = FALSE)
fit_phylo(deictic_data, "Deictic exact phylo", niter = 6000, adapt_delta = 0.98, exact_phylo = TRUE)

cat("\n=== 4. KINBANK BUG-FIX (glmmTMB) ON RAWDATA/KINBANK ===\n")
clean_kinterms <- function(kinterm) {
  kinterm <- tolower(kinterm)
  kinterm <- stringr::str_remove_all(kinterm, "\\(.*\\)")
  kinterm <- gsub("^(.*?)(,|;).*", "\\1", kinterm)
  kinterm <- stringi::stri_replace_all_charclass(kinterm, "\\p{WHITE_SPACE}", "")
  stringi::stri_trans_nfc(kinterm)
}
kf <- read_csv(file.path(repo, "data", "rawdata", "kinbank", "forms.csv"), show_col_types = FALSE)
kl <- read_csv(file.path(repo, "data", "rawdata", "kinbank", "languages.csv"), show_col_types = FALSE) %>%
  rename(Language_ID = ID) %>%
  select(Language_ID, Glottocode, Glottolog_Name)

k_ps_pub <- c("mMB","mMZ","mFeB","mFyB","mFeZ","mFyZ","mMeZ","mMyZ","mMeB","mMyB",
              "fMB","fMZ","fFeB","fFyB","fFeZ","fFyZ","fMeZ","fMyZ","fMeB","fMyB")
k_ps_fix <- c(k_ps_pub, "mFB", "mFZ", "fFB", "fFZ")
k_cous_pub <- c("mFZD","mFBD","mBD","mZD","mFBS","mFZS","mMBS","mMZS",
                "mFeBS","mFyBS","mFeZS","mFyZS","mFeBD","mFyBD","mFeZD","mFyZD",
                "mMeBS","mMyBS","mMeZS","mMyZS","mMeBD","mMyBD","mMeZD","mMyZD",
                "mFBeS","mFByS","mFZeS","mFZyS","mFBeD","mFByD","mFZeD","mFZyD",
                "mMBeS","mMByS","mMZeS","mMZyS","mMBeD","mMByD","mMZeD","mMZyD",
                "fFZD","fFBD","fBD","fZD","fFBS","fFZS","fMBS","fMZS",
                "fFeBS","fFyBS","fFeZS","fFyZS","fFeBD","fFyBD","fFeZD","fFyZD",
                "fMeBS","fMyBS","fMeZS","fMyZS","fMeBD","fMyBD","fMeZD","fMyZD",
                "fFBeS","fFByS","fFZeS","fFZyS","fFBeD","fFByD","fFZeD","fFZyD",
                "fMBeS","fMByS","fMZeS","fMZyS","fMBeD","fMByD","fMZeD","fMZyD")
k_cous_fix <- recode(k_cous_pub, "mBD" = "mMBD", "mZD" = "mMZD", "fBD" = "fMBD", "fZD" = "fMZD")

run_kb_sub <- function(klist, label) {
  sub <- kf %>%
    select(Language_ID, Parameter_ID, Form) %>%
    filter(Parameter_ID %in% klist) %>%
    mutate(Form = clean_kinterms(Form)) %>%
    left_join(kl, by = "Language_ID") %>%
    group_by(Language_ID, Glottocode, Form) %>%
    summarize(ext = paste(sort(unique(Parameter_ID)), collapse = ","), .groups = "drop") %>%
    select(-Form) %>%
    distinct() %>%
    group_by(Language_ID, Glottocode) %>%
    summarize(size = n(), .groups = "drop") %>%
    rename(glottocode = Glottocode) %>%
    mutate(glottocode = ifelse(glottocode == "tupi1239", "tupi1276", glottocode)) %>%
    filter(size > 1) %>%
    mutate(parity = factor(ifelse(size %% 2 == 0, "even", "odd"), levels = c("odd", "even"))) %>%
    left_join(gl, by = "glottocode")
  m <- glmmTMB(parity ~ 1 + (1 | glottocode) + (1 | langfamily), data = sub, family = "binomial")
  ci <- confint(m)[1, 1:2]
  cat(sprintf("  %-26s | nsys=%4d, nlang=%4d | raw_even=%.4f | glmmTMB prob=%.4f [%.4f, %.4f]\n",
              label, nrow(sub), length(unique(sub$glottocode)), mean(sub$parity == "even"),
              logistic(fixef(m)$cond[1]), logistic(ci[1]), logistic(ci[2])))
}

run_kb_sub(k_ps_pub, "parent_siblings PUB")
run_kb_sub(k_ps_fix, "parent_siblings FIX")
run_kb_sub(k_cous_pub, "cousins PUB (buggy)")
run_kb_sub(k_cous_fix, "cousins FIX (corrected)")
