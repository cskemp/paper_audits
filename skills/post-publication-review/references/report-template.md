# Report Template

Use for `post_publication_review_<YYYY-MM-DD>.md`. Write unwrapped single-line paragraphs/bullets so lines fill the viewer window cleanly. Sections, in order:

1. **Audit conclusions (blank for manual editing):** Immediately under the H1 title, include only:
   ```markdown
   ## Audit Conclusions

   *This section is the only human-generated part of this file.*
   ```
   Leave the rest of this section completely blank; never pre-fill conclusions.
2. **Header metadata:** Citation/DOI, exact artifact versions audited, audit tier, date, model used, fresh context/subagents used, and any pre-existing errata/updates found.
3. **Executive summary:**
   - Counts by Severity and Confidence.
   - 3–6 bullets max on the most serious errors, stating whether headline conclusions are affected.
   - A coverage table with one row for each of the 8 categories: claims/items identified, number resolved (`supported` or `contradicted`) or inspected, how checked, errors found (`Confirmed`/`Suspected`; distinct findings need not match `contradicted` claim counts 1-to-1 when claims merge or split). Write "no errors found" only alongside these counts, and never for a category whose items were mostly `unresolved` or uninspected (write "partly checked" instead).
4. **Scope, limits, and verification ledger:**
   - Artifacts audited vs. unavailable; public vs. author-provided code.
   - Executed checks (commands, runtimes, outcomes) vs. read-only checks.
   - Verified vs. `unverified` citation counts.
   - Every `unresolved` ledger claim, with the reason.
   - Outcome of the completeness and refutation pass; bitrot limits.
5. **Numbered findings table**, ranked by Severity, then `Confirmed` before `Suspected`, then by Affects in the order listed below:

```markdown
| # | Severity | Affects | Confidence | Category | Location | Error & impact | Evidence | Follow-up / Decision |
|---|----------|---------|------------|----------|----------|----------------|----------|----------------------|
| 1 | Critical | Headline | Confirmed | Math | Eq. 7 (p. 5) | Missing $1/N$ normalization; reverses Dataset 2 model comparison when fixed | Derivation + `scripts/check_eq7.py`; upstream `code/fit.py` L88 | |
```

6. **Bitrot & non-error notes (optional):** Dependency failures, seed variance, refuted findings, or unverified ambiguities that are not errors in the paper.

## Column definitions

- **Severity:** `Critical` (invalidates/reverses/materially alters a main claim, theorem, or headline result), `Substantive` (real error leaving an inaccurate equation, figure, number, or claim in the record, conclusions intact), `Minor` (localized unambiguous slip, e.g., obvious typo, broken URL, wrong cross-ref).
- **Affects:** `Headline` (a main claim or the argument for it, even if the conclusion survives), `Secondary` (a supporting or side claim), `Replication` (someone repeating the study would be misled), `Record` (only the accuracy of the published record).
- **Confidence:** `Confirmed` (proven by math, execution, arithmetic, visual inspection, or opened primary source), `Suspected` (strong objective anomaly unconfirmable without unavailable data/code/sources, or unresolved after the refutation pass).
- **Category:** `Math`, `Theory`, `Code`, `Numbers`, `Production`, `Citations`, `Validity`, `Links`.
- **Evidence:** Concrete and checkable (`page/Eq.`, `file:line`, `scripts/...`, URL). Flag errors already covered by an erratum.
- **Follow-up / Decision:** Always leave blank.

Put one error in each row; never bundle unrelated issues.
