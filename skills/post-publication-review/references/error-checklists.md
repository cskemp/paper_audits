# Post-Publication Error-Hunting Checklists

Use alongside Categories 1–5 of [SKILL.md](../SKILL.md). Focus strictly on objective, verifiable errors. Save small verification scripts in the audit folder's `scripts/`.

## A. Mathematics, Derivations & Equations (Category 1)

- **Step-by-step algebra & derivations:** Re-derive non-trivial equations from first principles. Check signs, dropped constants/factors ($1/N$, $1/2$, $\sqrt{2\pi}$), log bases ($\ln$ vs. $\log_2$ vs. $\log_{10}$), dimensions/transposes, index bounds, and swapped conditioning ($P(A \mid B)$ vs. $P(B \mid A)$).
- **Symbolic & numerical spot checks:** For complex closed-form expressions, identities, derivatives, integrals, or updates, test equality numerically in `scripts/` at random valid inputs and boundary/limiting cases ($0$, $1$, $\infty$, equal parameters, $N=1$).
- **Mathematical validity constraints:** Verify probability distributions are non-negative and normalize to 1, covariance matrices are PSD, divergences/metrics satisfy stated properties, series/iterations converge on the claimed domain, and units match.
- **Hidden/broken proof assumptions:** Check every "WLOG", limit/expectation/integral interchange, independence, convexity, or uniqueness claim; provide an explicit counterexample if a proposition fails.
- **Notation & identifiability:** Flag symbols that silently change meaning across sections/appendices/code, missing definitions leaving a model underdetermined, or non-identifiable parameters interpreted as uniquely estimated.

## B. Theoretical & First-Principles Soundness (Category 2)

Flag concrete, demonstrable formalization errors—not open-ended opinions on alternative literatures:

- **Derive prose theoretical claims from first principles:** Formalize and test unnumbered claims in prose or footnotes (especially Introduction and Discussion), such as *"account A is equivalent to B"*, *"model M predicts effect E for all values"*, *"no threshold/trade-off exists"*, or *"factor Z cannot produce pattern P."*
- **Sensitivity to arbitrary representational choices:** Test whether a focal or rival prediction is an artifact of an arbitrary coding or idealization choice—e.g., representation, distance/similarity metric, normalization/coding scheme, parameterization, unit of analysis, geometry/frame, or domain cutoff—by re-deriving under a more faithful representation.
- **Faithful rival-theory formalization:** Derive what competing/baseline accounts predict under their most faithful formulation (not a degenerate or straw-man version). Check whether claimed *qualitative* separations (existence vs. non-existence of a phenomenon, trade-off, or threshold) are actually only *quantitative*.
- **Model-to-phenomenon fidelity:** Check whether focal predictions follow from the stated core principle (prior, objective, efficiency/communicative principle, mechanism) rather than unstated or arbitrary auxiliary choices (linking functions, domain filters, discretization, or boundary assumptions).

## C. Code, Numerical Bugs & Bitrot Triage (Category 3)

When publicly released (checked first) or author-provided code, data, or outputs exist:

- **Implementation-vs.-text mismatches:** Compare executed code against published equations and Methods:
  - Formula/sign errors, missing normalization, wrong log base, wrong variance divisor ($N$ vs. $N-1$).
  - Off-by-one indexing, misaligned joins/merges, wrong column/feature, or wrong array axis in reductions/normalizations.
  - Exclusions, filters, covariates, priors, or hyperparameters in code that diverge from the paper.
  - Silent failure coercion (`NaN`/`Inf`/timeouts/parse errors turned into `0` or dropped asymmetrically).
  - Hardcoded overrides, stale cached outputs, or plotting scripts using a different model/subset than captioned.
- **Numerical & algorithmic bugs:** Single-start optimization stuck in local minima, early stopping/loose tolerances, parameters hitting bounds; MCMC failures ($\hat{R}$, low ESS, divergent transitions, short warmup); underflow/overflow (raw probability products vs. log-sum-exp), edge-case division by zero, grid-spacing sensitivity, or single-seed fragility.
- **Bugs vs. bitrot:** Log missing/deprecated packages, API breaks, or OS/path failures as **environment bitrot** (Verification Ledger / Bitrot Notes), not paper errors. Check whether small numerical diffs reflect seed/library variance vs. substantive mismatch.

## D. Statistical Arithmetic & Numeric Forensics (Category 4)

Run with a Python script in `scripts/` (works even on PDF-only audits):

- **Statcheck-style consistency:** Recompute exact two-tailed (or stated one-tailed) $p$-values from reported $t$, $F$, $\chi^2$, $r$, and $z$ statistics and df, accounting for rounding; distinguish decision errors (crossing the paper's significance threshold) from minor rounding slips.
- **CI, SE, and $p$-value agreement:** Check 95% CIs against point estimates, SEs/SDs, $N$, and $p$-values (accounting for documented robust/bootstrap/Bayesian methods).
- **Sample-size, exclusion, & table arithmetic:** Verify $N_{\text{recruited}} - N_{\text{excluded}} = N_{\text{analyzed}}$, subgroup sums, df vs. design, row/column totals, percentages vs. counts ($k/N$), and repeated numbers across abstract, text, tables, figures, and supplement.
- **GRIM / GRIMMER checks (when applicable):** For integer scales with known $N$ and item count, verify whether reported means/SDs are mathematically possible (mark `Suspected` if missingness is unclear).
- **Figure-to-text alignment:** Read plotted values, error bars, and axis scales directly from the VoR PDF (`read_file`) and check against prose and tables.

## E. Production, Typesetting & VoR-vs.-Source Failure Modes (Category 5)

Visually inspect the rendered VoR PDF for post-acceptance copyediting/typesetting bugs:

- **Mangled math:** Dropped minus signs (especially at line breaks), lost hats/bars/tildes/boldface, inline-promoted sub/superscripts, corrupted Greek/Unicode ($\mu \to m$, $\beta \to B$, $\ell \to 1$), misplaced brackets/fractions, or broken alignments.
- **Figure & table defects:** Swapped/duplicated panels, mismatched panel letters, cropped labels/legends, wrong units, missing error-bar definitions, shifted table columns, or truncated rows.
- **Broken internal references:** Cross-references pointing to the wrong equation, table, figure, section, or supplementary item.
- **VoR vs. preprint/source diff:** Compare key equations, tables, and numbers across available versions to isolate production-introduced errors.
