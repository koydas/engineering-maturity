# ADR-0004: Pin revisions and reject incompatible comparisons

- **Date:** 2026-12-20
- **Status:** Proposed (documents implemented v0.1/v0.2 boundary; owner acceptance pending)

## Context

A portfolio can evolve during and after an audit. A change in weights, rule definitions or scoring semantics can change the score even if no audited code changes. An audit needs a replayable evidence boundary and a clear baseline identity.

## Decision

Retain the source commit and capture timestamp in snapshot schema 1. Read its pinned tree/README. Store profile hash and scoring-model identifier in report schema 2 (retained in schema 3 by [ADR-0007](0007-separate-maturity-and-evidence-coverage.md)). Permit offline replay of old evidence; compare results only when the scoring model and profile match. Write each assessment to a new local output directory rather than overwrite history.

## Rationale

Replay separates collection noise from policy changes. Explicit comparison rejection prevents numerical improvement claims when the measurement contract has changed.

## Alternatives considered

- Query default branch content during grading: evidence can change while evaluation runs; rejected.
- Compare any two percentage values: hides incompatible weights and rubric changes; rejected.
- Introduce a database now: no measured requirement for persistent service state; local artifacts suffice.

## Consequences

Profile changes require a fresh baseline or replay under a common policy. Repository metadata and workflow samples are observations during capture, not an immutable global transaction. The snapshot does not cryptographically attest external API responses.

## Open questions

How should future collection adapters version and hash their source evidence independently?

Contracts: [report format](../report-format.md), [workflow comparison](../workflows.md#measure-progress).
