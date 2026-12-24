# Adversarial Validity Checklist (Post-Publication Error Focus)

Use alongside Category 7 of [SKILL.md](../SKILL.md) for quantitative, empirical, modeling, simulation, or benchmark claims. Flag only concrete, evidence-backed failure modes—not speculative caveats or limitations already acknowledged in the paper.

## 1. Two-Way Manufacture Check (Headline Readouts)

For each headline readout, ask both directions and verify whether the paper or code rules each route out:
- **False-positive route:** Could leakage, asymmetry, circularity, or a coding/instrument artifact produce this positive result with no real effect?
- **False-null route:** Could silent missingness, floor/ceiling truncation, over-normalization, or a broken/underpowered test hide a real effect (especially when claiming a null, invariance, or equivalence)?

## 2. Five Failure-Mode Families

### A. Leakage and Contamination
- Held-out/test data leaking into training, feature selection, normalization, priors, model selection, or hyperparameters.
- Temporal or structural leakage (same participant, item, document, or group crossing train/test splits; future information leaking into past predictions).
- Thresholds, exclusions, or stopping rules conditioned on the reported outcome.
- Allegedly blind coding/evaluation leaking condition labels via IDs, order, or format.

### B. Asymmetry Between Conditions / Models
- Filtering, pruning, retries, capping, or preprocessing applied unevenly across conditions, groups, or models ("data cleaning as treatment").
- Unacknowledged parameter, tuning, opportunity, or input advantages given to the focal model, or claiming superiority solely from in-sample fit without complexity control or out-of-sample evaluation.
- Baselines implemented with bugs or weaker inputs while presented as fair comparisons.

### C. Degenerate or Fragile Statistics
- Permutation, bootstrap, or null-model tests whose null cannot meaningfully vary or violates dependence structure (e.g., pseudoreplication across correlated items/trials).
- Circular metrics or shared denominators guaranteeing high scores by construction.
- Headline results driven by a tiny outlier subset, duplicated rows, or unclustered standard errors at the wrong unit of variation.

### D. Unvalidated or Silently Broken Instruments
- Automated judges, classifiers, parsers, or scoring scripts that fail on known cases or silently coerce errors/timeouts/missing values to zeros or negatives (especially asymmetrically across conditions).
- Quoted examples or extracted data points not matching their underlying source/dataset.

### E. Claims-vs.-Evidence, Preregistration, & Logical Contradictions
- Abstract, headline, or Discussion claims contradicted by—or materially outrunning—the paper's own tables, figures, proofs, or supplement (e.g., reporting mixed/null results as supported).
- Causal claims from purely correlational/observational designs, or unsupported level-of-analysis slippage (e.g., treating a computational/normative fit as direct evidence for an untested algorithmic or neural mechanism).
- Undisclosed preregistration deviations (hypotheses, sample size, exclusions, measures, models) or exploratory/post-hoc analyses framed as confirmatory.
- Stated contrast differing from the statistical test actually run (e.g., "difference between significant and not significant is not itself significant").
- Preprocessing or baseline subtraction that mathematically creates or destroys the exact pattern interpreted as a substantive finding.

## 3. Empirical Testing

When publicly released or author-provided code and non-sensitive aggregate data exist, test suspected validity bugs empirically (verification scripts in `scripts/`, temporary outputs in `/tmp` or scratch) rather than speculating from code reading alone, and log outcomes in the Verification Ledger.
