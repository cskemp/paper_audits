---
name: post-publication-review
description: >-
  Read-only error audit of an already-published paper or research project (the user's own or others'), covering the published PDF, supplements, code/data, and preprints. Produces a claims ledger and a numbered findings file with severity and impact on conclusions; never edits paper/project files or drafts corrigendum prose. Use when asked to audit or check a published paper or project for errors.
---

# Post-Publication Error Audit

A rigorous, read-only audit of any already-published paper or research project (your own or another group's) to identify objective errors in the published record and assess their impact on conclusions. Never declare a paper "error-free"; report what you checked, how, what you could not check, and what you found.

## Hard Rules

1. **Do not edit paper or project artifacts.** Never modify PDFs, manuscripts, bibliographies, supplements, code, or data in the workspace or local archives. Run code only in an isolated copy in `/tmp` or scratch.
2. **Do not draft corrigendum text, author emails, or replacement prose.** Report *what* is wrong, *where*, *evidence*, and *impact on conclusions*. (Technical evidence such as corrected algebra, counterexamples, and verification outputs is allowed.)
3. **Errors only, no editorial polish.** Do not report style preferences, readability nits, venue formatting, or optional extensions unless an omission causes a factual, mathematical, or methodological error.
4. **Never verify citations, external facts, or existing errata from memory.** Use `search_web` to find sources, but verify quotes, numbers, and definitions in the opened source, not a search summary; mark inaccessible items `unverified`. Inaccessibility alone is never an error, but an anomaly supported by accessible evidence can be reported as `Suspected`.
5. **Separate real errors from non-errors.** Dependency/environment bitrot, expected random-seed variance, and reasonable modeling judgment calls are not errors. A modeling choice **is** a reportable error when the paper makes an unqualified claim that fails under an equally or more defensible choice, and the paper does not disclose that dependence. Show that the choice changes whether the claim as stated is true; a different result under another defensible model is not enough by itself.
6. **Respect sensitive data boundaries.** Verify against aggregate outputs, tables, and code; never open raw participant data containing identifiers, audio/video, or unredacted free text.

## Audit Folder

Create or reuse `~/u/mygithub/paper_audits/<paper-slug>/` (e.g., `firstauthor_year_shorttitle`), containing only:

- `post_publication_review_<YYYY-MM-DD>.md` and `claims_ledger_<YYYY-MM-DD>.md` (append `_v2`, etc. to both if same-day files exist);
- `scripts/`: small verification scripts stating the paper version checked; scripts that use the audited repo take its path as an argument and state its URL and commit;
- small summary logs, including any output a finding relies on.

Everything else (PDFs, cloned repos, datasets, checkpoints, bulky outputs) goes in `/tmp` or scratch. Never `git commit` or push unless asked.

## Setup

1. **Gather artifacts, public materials first:** Version of Record (VoR) PDF/HTML, supplements, preregistration, released code/data (follow links/DOIs in the paper and use `search_web`), and public preprints or author source files.
2. **Always stop and ask about materials before auditing, even if nothing appears to be missing.** List what you retrieved and what is missing, incomplete, or blocked (paywall, anti-bot check, failed download); never bypass anti-bot checks. Ask for the missing items and whether anything else would be useful (e.g., VoR or SI PDF, preregistration, private code or data if the user is an author). Wait for the reply.
3. **Check the post-publication record.** Search by title and DOI for errata, corrigenda, retractions, preprint revisions, PubPeer threads, commentaries, and replications.
4. **Record versions:** DOI, venue/year, filenames/hashes, repo URL/commit or local path, audit tier (e.g., `VoR PDF only`, `VoR + public code`), and unavailable items.
5. **Use fresh context.** If this conversation recently worked on the paper or code, finish Steps 1–2 with the user, then delegate the rest to a fresh subagent (`invoke_subagent`, `TypeName: "self"`) given only the artifact paths, this skill, and a note that Steps 1–2 are done.

## Claims Ledger (before running any code)

Read the abstract, main text, footnotes, captions, and SI in order, and write the ledger from the paper itself, not from what the code happens to compute.

1. **List every load-bearing claim**, including unnumbered prose claims in the Introduction and Discussion. A claim is load-bearing if a main conclusion, a comparison with a rival account, or a headline number would change if it were false. Always include:
   - claims of equivalence, impossibility, necessity, uniqueness, or universality ("equivalent to", "only if", "for all", "cannot", "predicts no");
   - every claim about what a rival or baseline account predicts;
   - headline empirical results and the attributed prior findings they depend on.
2. **Record for each claim:** ID, short verbatim quote, location, category, what it affects (`Headline`: a main claim or the argument for it; `Secondary`: a supporting claim), method, outcome, and a pointer to the evidence. Keep rows atomic—one claim, defect category, or cited source per row—so verified and unverified items do not share an outcome.
3. **Record method and outcome separately as you work.** Method: `derived` (independently), `executed`, `source-checked`, `read-only` (plausibility only), or `none`. Outcome: `supported`, `contradicted` (`Confirmed` finding), or `unresolved` (including `Suspected` findings); add any finding number. Judge the claim as stated: running code or opening a source does not by itself support it, and `read-only` or `none` always means `unresolved`. Every `derived` claim, including `supported` ones, must link to a saved derivation in `scripts/` or a log.

## What to Check

Cover all eight categories, but finish the ledger's `Headline` claims and all rival-account claims before spending time on typos, links, and bibliography details. Read the linked checklist section before starting each category. Read every page of the PDFs: `read_file` may return only the first 10 by default, so set the page range, and use high resolution for equations, figures, and dense tables.

1. **Math:** equations, derivations, proofs, constraints, notation, and identifiability. [Section A](./references/error-checklists.md)
2. **Theory:** whether the focal theory and its rivals are formalized faithfully, and whether prose claims about them hold. Apply the independent-derivation procedure in [Section B](./references/error-checklists.md) to every equivalence, universal, impossibility, uniqueness, or rival-account claim. **Reproducing the paper's own code does not count as checking its theory.**
3. **Code:** compare code against the reported equations, exclusions, preprocessing, priors, and tests. If a run from scratch or stored intermediates takes under an hour, execute it and compare regenerated numbers, tables, and figures against the VoR. [Section C](./references/error-checklists.md)
4. **Numbers:** scripted statistical arithmetic and consistency across abstract, text, tables, figures, and supplement, even on PDF-only audits. [Section D](./references/error-checklists.md)
5. **Production:** visually inspect rendered pages of the VoR PDF (`read_file`; extracted text does not count) for typesetting, figure, table, and cross-reference errors, and diff against any preprint or source. [Section E](./references/error-checklists.md)
6. **Citations:** open sources to verify load-bearing claims about prior work (misattributed results, inverted directions, wrong quotes/numbers, wrong paper cited), and flag misleading bibliography errors (wrong DOI/year/authors/broken mappings).
7. **Validity:** artifacts that could manufacture or hide the headline results, claims that outrun the evidence, and undisclosed preregistration deviations. [Adversarial validity checklist](./references/adversarial-validity.md)
8. **Links:** every URL/DOI for data, code, preregistrations, supplements, and demos resolves, is populated, and matches the published version rather than a drifted revision.

## Completeness & Refutation Pass (before finalizing)

1. **Find missed claims.** Give a fresh `"self"` subagent only the paper and SI, tell it not to open the audit folder, and ask it to list the load-bearing claims, including Introduction and Discussion prose. Only after it replies, send it the ledger and linked evidence, and ask which claims are missing and which outcomes the evidence does not support. Add and check what it finds.
2. **Refute findings.** Give another fresh `"self"` subagent each `Critical` and `Substantive` finding, including any from step 1, with its evidence and the artifacts. Ask it to try to refute, downgrade (via sensitivity/impact checks), or merge (when double-counting the same root cause) each finding—checking for misreadings, disclosures elsewhere, bitrot, or faulty scripts—without editing any files. Move refuted findings to non-error notes, mark unsettled ones `Suspected`, apply justified downgrades or merges, and update the ledger.

If subagents are unavailable, do both passes yourself and say so in the report.

## Report & Hand-off

Read [references/report-template.md](./references/report-template.md) and write the report in that format. Before finishing, verify that:

1. no files in the audited paper/project directory were modified (`git status` if applicable);
2. every ledger claim has a method and outcome, and the report's coverage table agrees with the ledger for every category that has ledger claims (Production and Links usually have none; count the items inspected instead);
3. `Audit Conclusions` and all `Follow-up / Decision` cells are blank.

Hand the audit folder, report, and ledger paths to the user and stop. On follow-up audits, add a new dated report in the same folder and re-check prior `Suspected` items and `unresolved` claims first.
