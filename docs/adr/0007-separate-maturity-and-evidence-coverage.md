# ADR-0007: Separate observed maturity from evidence coverage

- **Date:** 2026-12-20
- **Status:** Proposed (implemented in v0.3; owner acceptance pending)

The headline presentation is revised by [ADR-0008](0008-risk-first-audit.md) in v0.4; observed maturity and evidence coverage remain available.

## Context

The v0.2 full-denominator score combines incomplete evidence with the grade of observed criteria. A low value can therefore conceal whether the engineering evidence is weak or simply unexamined. Conversely, a graded-only score can improve when low-grade observations disappear.

## Decision

Display the weighted observed maturity of graded criteria as the headline for each independent axis, with graded, operator-reviewed and level-3-or-higher coverage. Keep the full-denominator demonstrated floor, unknown-only ceiling, strict 0–5 ladder, weights and next-level priorities unchanged. Never assign an unknown criterion a grade or infer actual maturity. Schema 3 makes these metrics explicit while retaining legacy field meanings and comparing compatible schema-2 records. Compare observed scores on the common graded cohort and disclose coverage transitions. This revises the presentation portion of [ADR-0002](0002-strict-maturity-ladder.md), not its rubric.

## Rationale

The headline answers how far the observed criteria have progressed. The floor and coverage show how much evidence supports it. The common cohort isolates grade movement from shifts in which criteria could be measured.

## Alternatives considered

- Use the full-denominator floor alone: obscures the distinction between maturity and observation.
- Impute grades for unknowns or award higher automatic grades: inflates claims without evidence.
- Collapse breadth and review depth into a confidence percentage: implies calibration that the tool does not have.

## Consequences

A headline may rise or fall without a system change when evidence availability changes; never interpret it in isolation. The common cohort also does not establish causality because review quality can change. Zero graded weight produces a null observed score, not a zero maturity grade. Old floor scores remain comparable under the same profile and ladder. No audited code is executed or modified.

## Open questions

Which independently executed evidence adapters should reduce the remaining unknown and low-depth criteria?

Contracts: [methodology](../methodology.md#score-and-uncertainty), [report format](../report-format.md), [dashboard](../dashboard.md).
