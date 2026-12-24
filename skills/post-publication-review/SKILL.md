---
name: post-publication-review
description: >-
  Thorough, read-only post-publication error audit of any already-published paper or research project (the user's own or others'), covering Version of Record PDF, supplements, publicly released (or author-provided) code/data, and/or preprints, with special focus on mathematical, theoretical/formalization, numerical, computational, production, citation, and validity errors. Produces a numbered findings file classifying error severity and impact on conclusions, and never edits paper/project files or drafts corrigendum prose. Use when asked to audit or check a published paper or project for errors.
---

# Post-Publication Error Audit

A rigorous, read-only audit of any already-published paper or research project (your own or another group's) to identify objective errors in the published record and assess their impact on conclusions. Never declare a paper "error-free"; report what you checked, how (executed vs. read-only), what you could not check, and what you found.

## Hard Rules

1. **Do not edit paper or project artifacts.** Never modify PDFs, manuscripts, bibliographies, supplements, code, or data in the workspace or local archives.
2. **Do not draft corrigendum text, author emails, or replacement prose.** Report *what* is wrong, *where*, *evidence*, and *impact on conclusions*. (Technical evidence—corrected algebraic steps, counterexamples, verification outputs—is allowed.)
3. **Store audit outputs in `~/u/mygithub/paper_audits/<paper-slug>/` (lightweight only).** Create or reuse one folder per paper (e.g., `firstauthor_year_shorttitle`) containing only `post_publication_review_<YYYY-MM-DD>.md` (append `_v2`, etc. if same-day exists), small verification scripts in `scripts/`, and tiny summary logs. **Never save large files there** (no PDFs, cloned repos, datasets, checkpoints, or bulky outputs); put those in `/tmp` or scratch. Never `git commit` or push unless asked.
4. **Errors only—no editorial polish.** Do not report style preferences, readability nits, venue formatting, or optional extensions unless an omission causes a factual, mathematical, or methodological error. Explicitly note zero-error categories.
5. **Never verify citations, external facts, or existing errata from memory.** Ground external checks in an opened local file or `search_web`; mark inaccessible items `unverified`, never as errors.
6. **Separate real errors from bitrot and non-errors.** Distinguish genuine bugs in the published math, code, or data from dependency/environment bitrot, expected random-seed variance, or reasonable modeling judgment calls.
7. **Respect sensitive data boundaries.** Verify against aggregate outputs, tables, and code; never open raw participant data containing identifiers, audio/video, or unredacted free text.

## Setup

1. **Gather artifacts (public materials first):**
   - Published Version of Record (VoR) PDF/HTML, supplementary materials, and any linked preregistration.
   - **Publicly released code/data (check first):** Follow links/DOIs in the paper (GitHub, OSF, Zenodo, Dataverse, lab pages) and search via `search_web`; clone or download into `/tmp` or scratch.
   - Public preprints (arXiv, bioRxiv, PsyArXiv) or author source files, if available.
2. **Stop and ask about missing or blocked materials before auditing.** List what you retrieved vs. what is missing or inaccessible. If relevant material is behind a Cloudflare/anti-bot check, paywall, or failed download—or if public code/data is missing or incomplete—**do not silently move on** (never bypass anti-bot checks). Stop, ask for assistance and any missing items that would help (published VoR PDF, SI PDF, preregistration, local/private code or data if the user is an author, etc.), and wait for the user's reply before auditing.
3. **Check the post-publication record.** Search (`search_web`) by title and DOI for existing errata, corrigenda, retractions, preprint revisions, PubPeer threads, or commentaries/replications, and note them in the header.
4. **Record versions and audit tier:** Log DOI, venue/year, filenames/hashes, public repo URL/commit or local path, audit tier (e.g., `VoR PDF only`, `VoR + public code`), and any unavailable items as audit limits.
5. **Fresh context & subagents:** If this conversation recently worked on the paper or code, delegate to a fresh subagent (`invoke_subagent`: `TypeName: "self"` to run checks and write outputs, or `"research"` for read-only inspection) given only the artifacts and this skill. For long or code-heavy papers, split deep checks across focused subagents (math, theory/first-principles, code/repro, numbers, production/citations) and synthesize into one deduplicated table.

## What to Check

Work through all eight categories systematically, prioritizing Categories 1–4 on theoretical/modeling and quantitative papers.

1. **Mathematics, derivations, equations, and model definitions (high priority for modeling papers).** Verify explicit equations, derivations, proofs, mathematical constraints, notation consistency, and parameter identifiability step-by-step, saving small Python spot-check scripts in `scripts/`. Read Section A of [references/error-checklists.md](./references/error-checklists.md).
2. **Theoretical & first-principles soundness (focal and rival accounts; high priority for modeling papers).** Test whether formalizations of both the focal theory and competing/baseline accounts genuinely capture the target phenomenon. Derive unnumbered prose/footnote formal claims from first principles, and flag concrete errors from arbitrary representational choices, straw-man rival formalizations, or hidden auxiliary assumptions. Read Section B of [references/error-checklists.md](./references/error-checklists.md).
3. **Code, data, and computational reproducibility.** Compare code against reported equations, exclusions, preprocessing, priors, and tests for silent bugs. If running from scratch or stored intermediates takes under an hour, execute in an isolated copy in `/tmp` or scratch and compare regenerated numbers, tables, and figures against the VoR (numerically and via `read_file`), saving lightweight comparison scripts in `scripts/`. Check numerical soundness and separate bitrot. Read Section C of [references/error-checklists.md](./references/error-checklists.md).
4. **Numbers, statistical arithmetic, and internal consistency.** Cross-check reported statistics, sample sizes, exclusions, df, totals, and repeated numbers across abstract, text, tables, figures, and supplement. Even on PDF-only audits, run scripted arithmetic/statcheck/CI/GRIM checks (in `scripts/`) and verify prose claims against plotted figures. Read Section D of [references/error-checklists.md](./references/error-checklists.md).
5. **Production, typesetting, and VoR-vs.-preprint/source discrepancies.** Visually inspect the VoR PDF and figures (`read_file`) for publisher-introduced math mangling, figure/table defects, and broken cross-references; diff key equations, tables, and numbers against any available preprint or author source. Read Section E of [references/error-checklists.md](./references/error-checklists.md).
6. **Citations, quotes, and factual claims about prior work.** Using `search_web` or opened local PDFs, verify load-bearing empirical/theoretical claims attributed to cited works (misattributed results, inverted directions, wrong quotes/numbers, wrong paper cited) and flag misleading bibliography errors (wrong DOI/year/authors/broken mappings). Report exact verified vs. `unverified` counts.
7. **Methodological, validity, preregistration, and claims-vs.-evidence errors.** Check for failure modes that manufacture false results, mask real effects, or create claims-vs.-evidence contradictions (overclaiming, causal-from-correlational, unpenalized model flexibility, level-of-analysis slippage). Compare against any preregistration and flag undisclosed deviations or exploratory findings framed as confirmatory. Read [references/adversarial-validity.md](./references/adversarial-validity.md).
8. **Published links, supplements, and archival integrity.** Verify every URL/DOI for data, code, preregistrations, supplements, or demos resolves, is populated, and matches the published version rather than a drifted revision.

## Output: Findings File

Write `~/u/mygithub/paper_audits/<paper-slug>/post_publication_review_<YYYY-MM-DD>.md` (use unwrapped single-line paragraphs/bullets so lines fill the viewer window cleanly):

1. **Audit conclusions (top of file, blank for manual editing):** Immediately under the H1 title (before header metadata), include only:
   ```markdown
   ## Audit Conclusions

   *This section is the only human-generated part of this file.*
   ```
   Leave the rest of this section completely blank; never pre-fill conclusions.
2. **Header metadata:** Citation/DOI, exact artifact versions audited, audit tier, date, model used, fresh context/subagents used, and any pre-existing errata/updates found.
3. **Executive summary:** Counts by Severity and Confidence; 3–6 bullets max on the most serious errors (stating whether headline conclusions are affected); explicit list of any of the 8 categories with **no errors**.
4. **Scope, limits, and verification ledger:** Artifacts audited vs. unavailable; public vs. author-provided code status; executed checks (commands, runtimes, outcomes) vs. read-only checks; verified vs. `unverified` citation/claim counts; bitrot limits.
5. **Numbered findings table** (ranked most to least severe, `Confirmed` before `Suspected` within each severity tier):

```markdown
| # | Severity | Confidence | Category | Location | Error & impact | Evidence | Follow-up / Decision |
|---|----------|------------|----------|----------|----------------|----------|----------------------|
| 1 | Critical | Confirmed | Math | Eq. 7 (p. 5) | Missing $1/N$ normalization; reverses Dataset 2 model comparison when fixed | Derivation + `scripts/check_eq7.py`; upstream `code/fit.py` L88 | |
```

- **Severity:** `Critical` (invalidates/reverses/materially alters a main claim, theorem, or headline result), `Substantive` (real error leaving an inaccurate equation, figure, number, or claim in the record, conclusions intact), `Minor` (localized unambiguous slip, e.g., obvious typo, broken URL, wrong cross-ref).
- **Confidence:** `Confirmed` (proven by math, execution, arithmetic, visual inspection, or opened primary source), `Suspected` (strong objective anomaly unconfirmable without unavailable data/code/sources).
- **Categories:** `Math`, `Theory`, `Code`, `Numbers`, `Production`, `Citations`, `Validity`, `Links`.
- **Discipline:** Give concrete checkable evidence (`page/Eq.`, `file:line`, `scripts/...`, URL), flag if already covered by an erratum, and always leave `Follow-up / Decision` blank.
6. **Bitrot & non-error notes (optional):** Dependency failures, seed variance, or unverified ambiguities that are not errors in the paper.

## Validation & Hand-off

Before finishing, verify:
1. No files in the audited paper/project directory were modified (`git status` if applicable).
2. `~/u/mygithub/paper_audits/<paper-slug>/` contains only the report, lightweight `scripts/`, and small summaries (no large files).
3. The report opens with the blank `## Audit Conclusions` section (human-generated line only), contains no drafted corrigendum/email prose or polish nits, has checkable evidence and blank `Follow-up / Decision` cells, and cleanly separates executed vs. read-only checks, public vs. author-provided code, and `unverified` items.

Hand the audit folder and report paths to the user and stop. On follow-up audits, add a new dated report in the same `<paper-slug>` folder and re-check prior `Suspected` items first.
