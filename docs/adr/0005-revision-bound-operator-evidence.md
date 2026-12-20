# ADR-0005: Require structured revision-bound operator evidence for maturity upgrades

- **Date:** 2026-12-20
- **Status:** Proposed (documents implemented v0.2 review contract; owner acceptance pending)

## Context

A source file, test name, README claim or green workflow does not establish production maturity. An unstructured binary verdict could restore the very ceiling bias that ADR-0002 removes. The assessor needs to preserve attribution and the precise revisions reviewed.

## Decision

Reviews must identify all involved repository SHAs, a level, reviewer, rationale, and evidence for every claimed stage. Stage 2 includes revision-pinned source links; stage 4 requires dated real-execution observations; stage 5 requires distinct dated observations spanning at least 30 days. Reject binary, incomplete, stale or structurally invalid records. A positive review cannot override a confirmed automatic predicate failure. A generated review queue contains guidance but never pre-awards a verdict.

## Rationale

The evidence structure makes the upgrade auditable and repeatable against the same snapshot. Operator judgment explicitly carries semantic responsibility, not an automatic proof derived from the existence of a URL.

## Alternatives considered

- Trust reviewer-entered numeric scores without evidence: unverifiable and easily inflated.
- Automatically promote test presence or CI success to production level: conflates execution environments and scope.
- Require a live model review for every criterion: not reproducible by default and outside current collection boundary.

## Consequences

An updated SHA requires renewed review, even if behavior did not change. Reviewers must inspect the cited evidence; schema validation cannot prove claims. This initially leaves significant unknown coverage. Prioritize executable attestation adapters next where appropriate.

## Open questions

Which executable evidence formats should eventually establish grade-specific verification independently of manual review?

Review details: [methodology](../methodology.md#structured-review-ledger), [workflow](../workflows.md#semantic-review).
