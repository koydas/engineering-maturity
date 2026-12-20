# Changelog

## Unreleased

## 0.6.0 — 2026-12-20

- Capture each declared quality workflow definition at the pinned SHA (`snapshot.workflows`) and read it statically. Model `evidence-ladder-v4`: a green run earns level 3 only if a recognised test/lint/validation command in a failing-capable `run:` step exists. Deploy-only or custom-script workflows and uncaptured definitions are unknown (no credit); swallowed (`|| true`, `continue-on-error`, `if: false`) verification is a level-0 gap and a P1 control gap.
- Optional repository `verification_patterns` to declare a repository's own test entry point.
- No-run-at-HEAD investigations name a missing push trigger or path filters as the likely cause; grade unchanged.
- Breaking for comparisons: v2 and v3 reports are rejected; recapture to credit CI.

## 0.5.0 — 2026-12-20

- Scoring model `evidence-ladder-v3`: predicates only get stricter; no score can rise relative to v2 on the same snapshot. Reports of model v2 are rejected by `--previous`.
- `readme_scope` requires a scope/limitation heading or label, not a word in prose.
- Level-2 review evidence must resolve to a captured path at the pinned revision; otherwise the review is invalid and earns nothing.
- A missing run at pinned HEAD is graded 0 and reported as a P1 investigation with its ambiguous causes; no older run substitutes.
- Bundled profiles: an ADR index or `testing.md` no longer satisfies architecture or test criteria.

## Pre-0.5 unreleased

- Align documentation with the ecosystem conventions: indexed architecture records, component and operational guides, versioned report contract, documentation synchronization instructions, and portable ADR skill.
- Add offline documentation contract checks. No scoring or capture behavior changes.

## 0.4.0 — 2026-12-20

- Restore the full-profile demonstrated floor as headline; add consequence-ranked findings, investigations and improvements with acceptance criteria.
- Distinguish absent CI control, profile drift, actual failed CI and unverified runs.
- Accept pinned, actionable adverse findings; confirmed absent controls cap affected grades at 0. Retain evidence coverage, scoring ladder and v2/v3 comparison compatibility.

## 0.3.0 — 2026-12-20

- Lead with observed maturity on graded criteria while showing graded, reviewed and verification-stage coverage and the unchanged demonstrated floor.
- Extend report schema to 3 with explicit metric fields; retain legacy score meanings and compatible schema-2 comparisons.
- Compare common graded criteria separately from changing coverage. Keep criterion grades, evidence ladder, weights and backlog priorities unchanged.

## 0.2.0 — 2026-12-20

- Replace binary passing scores with the strict evidence ladder and full weighted denominator.
- Add separate graded, reviewed and unverified evidence states, level-based priority queues, and revision-bound structured reviews.
- Add review queue templates and dimension breakdowns; reject comparison with the v0.1 scoring model.

## 0.1.0 — 2026-12-20

- Introduce public read-only GitHub capture, profiles, two independent scorecards, offline replay and local HTML/Markdown/JSON reports.
