# ADR-0001: Evidence-first diagnostics, two independent axes

- **Date:** 2026-12-20
- **Status:** Accepted for v0.1; scoring portion superseded by [ADR-0002](0002-strict-maturity-ladder.md).

## Context

Popularity metrics conflate visibility with system quality. LLM-only judgment is poorly reproducible and can reward polished descriptions, while simplistic static metrics miss system boundaries. The operator needs a concrete, prioritized improvement backlog more than an absolute grade.

## Decision

Capture public evidence read-only at pinned commit SHAs. Evaluate transparent, versioned predicates and report independent system and signal axes. Treat unavailable evidence as unknown; report coverage and bounds. Rank confirmed gaps by recoverable weighted score points per estimated effort. Keep snapshots, reports and comparison local.

## Alternatives rejected

- One popularity or monetary score: not diagnostic.
- Unverifiable LLM scoring as the default: results vary and may confuse claims with proof.
- Mark unknown as failure: unfairly penalizes missing API access and incomplete captures.
- Auto-create issues in audited repositories: introduces writes and premature remediation without review.

## Consequences

Reproducible scoring and inspectable evidence come at the cost of limited semantic judgment. A high score only means that declared observable checks pass. Deeper independent verification requires new evidence adapters, and profile changes invalidate score comparisons.
