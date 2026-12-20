# ADR-0008: Prioritize actual engineering risk and adverse findings

- **Date:** 2026-12-20
- **Status:** Proposed (implemented in v0.4; owner acceptance pending)

## Context

Optimizing recoverable points favors easily documented proxies over important operational failure modes. Artifact presence cannot prove correctness and absence of evidence is not a defect. An actual missing protection must reduce the supported criterion grade.

## Decision

Restore the demonstrated floor as headline, retaining conditional observed maturity and coverage. Add a separate risk-based audit with observed gaps, failed verification, investigations and improvements; each entry contains observation, impact, evidence, action and acceptance. Add a local revision-bound adverse finding ledger whose validated defects cap affected criteria (0 for a proven absent control), never increasing credit. Keep the score denominator, ordinal ladder and score diagnostics. Supersede the headline presentation portion of [ADR-0007](0007-separate-maturity-and-evidence-coverage.md), not its coverage metrics.

## Rationale

Operators should address high-consequence uncertainty and proven weak controls before documenting low-value metrics. A concrete counterexample must override unsupported credit even where CI or a file exists.

## Alternatives considered

- Rank all work by score gain: encourages metric optimization.
- Infer bugs from incomplete observations: confuses uncertainty with failure.
- Execute arbitrary audited code or automatically publish findings: violates the existing read-only boundary.

## Consequences

The tool prioritizes risk using policy severity, not calibrated probabilities. Operator findings need substantive inspection; structural validation is not proof that claims are correct. Invalid or stale findings cannot alter scores. Default automation remains limited to observed artifacts and runs; semantic evaluation remains deliberate.

## Open questions

Which safe independent test adapters can produce structured evidence for specific cross-repository guarantees?

See [audit](../audit.md) and [report format](../report-format.md).
