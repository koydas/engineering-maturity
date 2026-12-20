# Product overview

Engineering Maturity helps an operator decide where to invest the next unit of engineering effort across a portfolio of independent repositories. It is a diagnostic harness, not an evaluator of individual ability or salary.

## Product boundary

- **System**: what the available evidence demonstrates about architecture, reliability, automation, maintainability and integration boundaries.
- **Signal**: whether a reader can find concrete, credible evidence of the engineering work and reproduce or understand its claims.

The operator declares the repositories, weights and criteria in a profile. GitHub owns the source artifacts and run history; the assessment owns only a local pinned snapshot and derived reports. A changed repository does not silently change a previously captured report.

## Scope

| Capability | Status |
|---|---|
| Public GitHub capture through read-only API calls | Implemented (v0.1) |
| Local offline evaluation and HTML/Markdown/JSON reports | Implemented (v0.1) |
| Two independent axes and strict 0–5 ladder | Implemented (v0.2) |
| Graded coverage, operator-reviewed coverage and next-level priorities | Implemented (v0.2) |
| Structured, revision-bound operator judgments and review queue | Implemented (v0.2) |
| Observed maturity separate from demonstrated floor and evidence depth | Implemented (v0.3) |
| Risk-based findings, investigations, acceptance criteria and adverse grade caps | Implemented (v0.4) |
| Comparable previous-report deltas and common graded cohort | Implemented (v0.3; compares compatible v0.2 reports) |
| Executable attestation of code, contract tests and benchmark results | Not implemented |
| Automated semantic investigation using models | Not implemented |
| Longitudinal operational telemetry, adoption or security audit | Not implemented |
| Issue creation, automatic remediation or public dashboard publication | Not implemented |

## User workflow

Capture once. Address the risk-based findings and investigations before metric opportunities; every item has observation, consequence, action and acceptance. Review the confirmed gaps, partial evidence and unverified criteria separately. Investigate the most valuable next-level evidence; save attributable judgments only after inspecting the relevant artifact and outcome. Replay the snapshot to see the revised evidence floor. Capture again after engineering changes; compare only under an identical scoring model and profile.

## Success criteria

- The demonstrated floor cannot rise merely because unknown criteria disappeared from a denominator. The conditional observed diagnostic always shows coverage, and comparisons include the common graded cohort.
- An artifact cannot automatically receive a mature-operation grade.
- A reader can trace every graded criterion to its source and the method of assessment.
- Recommendations distinguish engineering defects from missing verification and estimate only one level of recoverable points at a time.

See [methodology](methodology.md), [workflows](workflows.md) and [operations](operations.md).
