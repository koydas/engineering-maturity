# ADR-0002: Replace binary points with a maturity ladder

- **Date:** 2026-12-20
- **Status:** Accepted for v0.2; supersedes the scoring portion of [ADR-0001](0001-evidence-first-scoring.md).

The presentation decision (graded-only diagnostic secondary) is superseded by [ADR-0007](0007-separate-maturity-and-evidence-coverage.md) in v0.3; the ladder, caps and demonstrated-floor formula remain in effect.

## Context

The first portfolio audit yielded 97.1% system and 98% signal on graded criteria. Artifact presence earned full points and unknowns were excluded from the headline denominator. This creates a ceiling effect and confuses visible indicators with mature engineering. A reviewer needs to know which next step is justified, not just whether a file exists.

## Decision

Use ordinal, cumulative 0–5 levels. Automatic document/metadata/paths cap at 1–2, declared passing CI at pinned HEAD caps at 3, and higher evidence requires a structured revision-bound review. Level 5 requires repeated observations spanning at least 30 days. Use the full weighted denominator for demonstrated points, with separate coverage and graded-only diagnostic. Do not label unknown as a defect. Prioritize one attainable level at a time and distinguish confirmed gaps, partial maturity and unverified evidence.

## Consequences

Scores are considerably lower when the available evidence is mostly structural. A low score with limited review is an evidence floor, not a true estimate of maturity. Profiles and report schemas are model-versioned; v1 and v2 comparisons are rejected. Snapshot v1 evidence can be replayed, but binary review ledgers are not accepted. The threshold and weights are policy decisions, not a statistical benchmark. More sophisticated evidence collectors can reduce dependence on operator review over time.

## Alternatives considered

- Rescale the old binary score: does not solve missing evidence or artifact ceilings.
- Exclude unknowns from the denominator: retained as a secondary diagnostic only; not the headline.
- Use an automatic LLM grade: evidence and reproducibility must precede any reasoning layer.
