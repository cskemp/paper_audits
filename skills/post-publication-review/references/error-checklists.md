# Post-Publication Error-Hunting Checklists

Use alongside Categories 1–5 of [SKILL.md](../SKILL.md). Focus strictly on objective, verifiable errors. Save small verification scripts in the audit folder's `scripts/`.

## A. Mathematics, Derivations & Equations (Category 1)

- **Re-derive** non-trivial equations step by step, then spot-check closed forms, identities, and updates numerically at random valid inputs and boundary/limiting cases ($0$, $1$, $\infty$, equal parameters, $N=1$).
- **Validity constraints:** distributions normalize, covariance matrices are PSD, series/iterations converge on the claimed domain, and units match.
- **Hidden proof assumptions:** check every "WLOG", limit/expectation/integral interchange, independence, convexity, or uniqueness claim; give an explicit counterexample if a proposition fails.
- **Notation & identifiability:** symbols that silently change meaning across sections, appendices, or code; missing definitions; non-identifiable parameters interpreted as uniquely estimated.

## B. Theoretical & First-Principles Soundness (Category 2)

Flag concrete, demonstrable formalization errors, not open-ended opinions on alternative literatures. A finding needs a derivation or counterexample showing that a claim as stated is false or depends on an undisclosed choice.

**Independent-derivation procedure.** Apply to every equivalence, universal, impossibility, uniqueness, or rival-account claim in the ledger, whether or not it has an equation, number, or code:

1. **Define the terms.** State each key term operationally and list every reasonable reading, including the one most natural in the relevant field, not just the one the paper's formalism suggests. For an attributed rival account, open the primary source.
2. **Derive the result under each reading**, starting from the definitions and without relying on the paper's derivation or code. Check each link in a chain separately ("A is equivalent to B", "so A predicts C").
3. **Try to break it.** Search for a counterexample numerically and at boundary/limiting cases, varying quantities the paper holds fixed. Numerical agreement alone does not establish a universal claim.
4. **Save the derivation, counterexample search, and outcome per reading**, and link them in the ledger. If the claim holds under some readings but not others, check whether the paper states which one it uses and whether that reading is the most defensible.

Common failure modes:

- **Overstated logical relations:** two accounts called equivalent that agree only in a special case; "only if" where only "if" was shown; "for all" checked at a few values.
- **Dependence on representational choices:** a prediction that changes with the units, metric, normalization, parameterization, unit of analysis, reference frame, or domain cutoff used to express it.
- **Weak rival formalization:** a competing account rejected in a degenerate or simplest version when a more faithful one predicts something different. Check whether a claimed difference in kind is really a difference in degree.
- **Hidden auxiliary assumptions:** a focal prediction driven by an unstated linking function, filter, discretization, or boundary assumption rather than by the theory's stated principle.

## C. Code, Numerical Bugs & Bitrot Triage (Category 3)

- **Implementation vs. text:** exclusions, filters, covariates, priors, or hyperparameters in code that diverge from the paper or are undisclosed; misaligned joins or wrong array axes.
- **Silent failures:** `NaN`/`Inf`/timeouts/parse errors turned into `0` or dropped asymmetrically; hardcoded overrides; stale cached outputs; plotting scripts using a different model or subset than captioned.
- **Numerical fragility:** local minima from single-start optimization, parameters at bounds, undisclosed MCMC warnings ($\hat{R}$, low ESS, divergent transitions), grid-spacing sensitivity, or single-seed results.
- **Bugs vs. bitrot:** log missing/deprecated packages, API breaks, and OS/path failures as bitrot, not paper errors. Check whether small numerical diffs reflect seed/library variance.

## D. Statistical Arithmetic & Numeric Forensics (Category 4)

- **Statcheck-style consistency:** recompute $p$-values from reported test statistics and df, and check CIs against estimates, SEs, and $N$. Allow for rounding, one-tailed tests, and robust/bootstrap/Bayesian methods; distinguish decision errors (crossing the significance threshold) from rounding slips.
- **Sample-size arithmetic:** recruited minus excluded equals analyzed, df match the design, percentages match counts, and repeated numbers agree everywhere they appear.
- **GRIM / GRIMMER:** for integer scales with known $N$ and item count, check that reported means/SDs are possible (mark `Suspected` if missingness is unclear).
- **Figure-to-text alignment:** read plotted values, error bars, and axis scales from rendered VoR pages (`read_file`), not extracted text, and check them against prose and tables.

## E. Production, Typesetting & VoR-vs.-Source Failure Modes (Category 5)

Visually inspect the rendered VoR PDF for post-acceptance copyediting/typesetting bugs:

- **Mangled math:** Dropped minus signs (especially at line breaks), lost hats/bars/tildes/boldface, inline-promoted sub/superscripts, corrupted Greek/Unicode ($\mu \to m$, $\beta \to B$, $\ell \to 1$), misplaced brackets/fractions, or broken alignments.
- **Figure & table defects:** Swapped/duplicated panels, mismatched panel letters, cropped labels/legends, wrong units, missing error-bar definitions, shifted table columns, or truncated rows.
- **Broken internal references:** Cross-references pointing to the wrong equation, table, figure, section, or supplementary item.
- **VoR vs. preprint/source diff:** Compare key equations, tables, and numbers across available versions to isolate production-introduced errors.
