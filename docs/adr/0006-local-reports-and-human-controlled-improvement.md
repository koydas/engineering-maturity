# ADR-0006: Keep reports local and action planning operator-controlled

- **Date:** 2026-12-20
- **Status:** Proposed (documents implemented v0.1/v0.2 boundary; owner acceptance pending)

## Context

The product's output is a decision aid. Audits can later contain private operator notes, disputed findings and internal judgments even when collected source artifacts are public. Ranking is not authorization to modify the audited repositories.

## Decision

Generate self-contained static HTML, Markdown, machine-readable JSON, a retained snapshot and a review queue under a new local directory. Separate confirmed gaps, partial maturity opportunities and unknown evidence. Rank the gain from one incremental level per estimated effort, not the total theoretical gain. Let the operator decide which action is worthy of implementation. Do not publish dashboards, create issues or execute fixes automatically.

## Rationale

Local report files suffice for a single-operator assessment without additional service state or exposure. Explicitly separating uncertainty and actionable gaps prevents automated score chasing and premature remediation.

## Alternatives considered

- Public hosted dashboard by default: could publish private annotations or misleading scores; not authorized.
- Generate and file remediation issues immediately: a weighted proxy is not an independently verified defect.
- Rank each criterion by its maximum remaining points: exaggerates benefits attainable in one task.

## Consequences

The user must open the report and choose improvements; ongoing task coordination needs an explicit integration if introduced. Reports are ignored by Git and evidence links may navigate to public GitHub when clicked. A structured review queue provides a portable handoff without assigning grades.

## Open questions

How can a future issue-export adapter preserve explicit human approval and distinguish investigations from confirmed gaps?

See [dashboard](../dashboard.md), [operations](../operations.md) and [methodology](../methodology.md#priorities).
