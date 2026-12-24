---
name: post-publication-review
description: >-
  Thorough, read-only post-publication error audit of any already-published paper or research project (the user's own or others'), covering Version of Record PDF, supplements, publicly released (or author-provided) code/data, and/or preprints, with special focus on mathematical, theoretical/formalization, numerical, computational, production, citation, and validity errors. Produces a numbered findings file classifying error severity and impact on conclusions, and never edits paper/project files or drafts corrigendum prose. Use when asked to audit or check a published paper or project for errors.
---

# Post-Publication Error Audit

A rigorous, read-only audit of any already-published paper or research project (your own or another group's) to identify objective errors in the published record and assess their impact on conclusions. Never declare a paper "error-free"; report what you checked, how, what you could not check, and what you found.

## Hard Rules

1. **Do not edit paper or project artifacts.** Never modify PDFs, manuscripts, bibliographies, supplements, code, or data in the workspace or local archives. Run code only in an isolated copy in `/tmp` or scratch.
2. **Do not draft corrigendum text, author emails, or replacement prose.** Report *what* is wrong, *where*, *evidence*, and *impact on conclusions*. (Technical evidence such as corrected algebra, counterexamples, and verification outputs is allowed.)
3. **Errors only, no editorial polish.** Do not report style preferences, readability nits, venue formatting, or optional extensions unless an omission causes a factual, mathematical, or methodological error.
4. **Never verify citations, external facts, or existing errata from memory.** Ground external checks in an opened local file or `search_web`; mark inaccessible items `unverified`, never as errors.
5. **Separate real errors from non-errors.** Dependency/environment bitrot, expected random-seed variance, and reasonable modeling judgment calls are not errors. A modeling choice **is** a reportable error when the paper makes an unqualified claim that fails under an equally or more defensible choice, and the paper does not disclose that dependence.
6. **Respect sensitive data boundaries.** Verify against aggregate outputs, tables, and code; never open raw participant data containing identifiers, audio/video, or unredacted free text.

## Audit Folder

Create or reuse `~/u/mygithub/paper_audits/<paper-slug>/` (e.g., `firstauthor_year_shorttitle`), containing only:

- `post_publication_review_<YYYY-MM-DD>.md` and `claims_ledger_<YYYY-MM-DD>.md` (append `_v2`, etc. to both if same-day files exist);
- `scripts/`: small verification scripts that take the audited repo's path as an argument and state the repo URL and commit they were run against;
- small summary logs, including any output a finding relies on.

Everything else (PDFs, cloned repos, datasets, checkpoints, bulky outputs) goes in `/tmp` or scratch. Never `git commit` or push unless asked.

## Setup

1. **Gather artifacts, public materials first:** Version of Record (VoR) PDF/HTML, supplements, preregistration, released code/data (follow links/DOIs in the paper and use `search_web`), and public preprints or author source files.
2. **Always stop and ask about materials before auditing, even if nothing appears to be missing.** List what you retrieved and what is missing, incomplete, or blocked (paywall, anti-bot check, failed download); never bypass anti-bot checks. Ask for the missing items and whether anything else would be useful (e.g., VoR or SI PDF, preregistration, private code or data if the user is an author). Wait for the reply.
3. **Check the post-publication record.** Search by title and DOI for errata, corrigenda, retractions, preprint revisions, PubPeer threads, commentaries, and replications.
4. **Record versions:** DOI, venue/year, filenames/hashes, repo URL/commit or local path, audit tier (e.g., `VoR PDF only`, `VoR + public code`), and unavailable items.
5. **Use fresh context.** If this conversation recently worked on the paper or code, delegate to a fresh subagent (`invoke_subagent`: `TypeName: "self"` to run checks and write outputs, or `"research"` for read-only inspection) given only the artifacts and this skill. For long or code-heavy papers, split checks across focused subagents and merge the results into one deduplicated table.

## Claims Ledger (before running any code)

Read the abstract, main text, footnotes, captions, and SI in order, and write the ledger from the paper itself, not from what the code happens to compute.

1. **List every load-bearing claim**, including unnumbered prose claims in the Introduction and Discussion. A claim is load-bearing if a main conclusion, a comparison with a rival account, or a headline number would change if it were false. Always include:
   - claims of equivalence, impossibility, necessity, uniqueness, or universality ("equivalent to", "only if", "for all", "cannot", "predicts no");
   - every claim about what a rival or baseline account predicts;
   - headline empirical results and the attributed prior findings they depend on.
2. **Record for each claim:** ID, short verbatim quote, location, category, what it affects (`Headline`, `Secondary`, `Replication`, `Record`), status, and a pointer to the evidence.
3. **Update the status as you work:** `derived` (independently re-derived), `executed` (tested by running code), `source-checked` (cited source opened), `read-only` (read for plausibility only), or `not checked`. If a claim was tested and failed, add the finding number.

## What to Check

Cover all eight categories, but finish the ledger's `Headline` claims and all rival-account claims before spending time on typos, links, and bibliography details. Read the linked checklist section before starting each category.

1. **Math:** equations, derivations, proofs, constraints, notation, and identifiability. [Section A](./references/error-checklists.md)
2. **Theory:** whether the focal theory and its rivals are formalized faithfully, and whether prose claims about them hold. Apply the independent-derivation procedure in [Section B](./references/error-checklists.md) to every equivalence, universal, impossibility, uniqueness, or rival-account claim. **Reproducing the paper's own code does not count as checking its theory.**
3. **Code:** compare code against the reported equations, exclusions, preprocessing, priors, and tests. If a run from scratch or stored intermediates takes under an hour, execute it and compare regenerated numbers, tables, and figures against the VoR. [Section C](./references/error-checklists.md)
4. **Numbers:** scripted statistical arithmetic and consistency across abstract, text, tables, figures, and supplement, even on PDF-only audits. [Section D](./references/error-checklists.md)
5. **Production:** visually inspect the VoR PDF (`read_file`) for typesetting, figure, table, and cross-reference errors, and diff against any preprint or source. [Section E](./references/error-checklists.md)
6. **Citations:** open sources to verify load-bearing claims about prior work (misattributed results, inverted directions, wrong quotes/numbers, wrong paper cited), and flag misleading bibliography errors (wrong DOI/year/authors/broken mappings).
7. **Validity:** artifacts that could manufacture or hide the headline results, claims that outrun the evidence, and undisclosed preregistration deviations. [Adversarial validity checklist](./references/adversarial-validity.md)
8. **Links:** every URL/DOI for data, code, preregistrations, supplements, and demos resolves, is populated, and matches the published version rather than a drifted revision.

## Refutation & Completeness Pass (before finalizing)

1. **Refute findings.** Give a fresh subagent each `Critical` and `Substantive` finding with its evidence and the artifacts, and ask it to try to prove the finding wrong (misreading, disclosed elsewhere in the paper/SI, bitrot, faulty check script). Move refuted findings to the report's non-error notes; mark unresolved ones `Suspected`.
2. **Find missed claims.** Give a second fresh subagent only the paper, SI, and ledger, and ask which load-bearing claims are missing or have a status their evidence does not support. Add and check what it finds.

If subagents are unavailable, do both passes yourself and say so in the report.

## Report & Hand-off

Read [references/report-template.md](./references/report-template.md) and write the report in that format. Before finishing, verify that:

1. no files in the audited paper/project directory were modified (`git status` if applicable);
2. every ledger claim has a status, and the report's coverage table matches the ledger;
3. `Audit Conclusions` and all `Follow-up / Decision` cells are blank.

Hand the audit folder, report, and ledger paths to the user and stop. On follow-up audits, add a new dated report in the same folder and re-check prior `Suspected` items and prior `read-only`/`not checked` claims first.
