# Domain model and contracts

## Entities

| Entity | Identity | Responsibility |
|---|---|---|
| Profile | Canonical JSON SHA-256 hash | Declares repositories, roles, relative weights and rule definitions. |
| Repository snapshot | Repository name + captured commit SHA | Observed tree, metadata, README, declared workflow-run samples and collection errors. |
| Criterion | `(repo, id)` or `(ecosystem, id)` | Weighted observation/predicate or explicit review question; belongs to exactly one axis and dimension. |
| Outcome | Criterion at pinned revision(s) | `pass`, `gap` or `unknown` evidence predicate status; level is a separate maturity field. |
| Review | Criterion key + required revision map | Attributable judgment, rationale, level and cumulative evidence entries. |
| Finding | Local ID + criterion and pinned revisions | Observation, consequence, severity, correction, acceptance and source; a reviewed defect can restrict a criterion grade. |
| Assessment | Snapshot timestamp, profile hash, scoring model | Aggregated grades, coverage, backlog and revisions. |
| Review queue | Assessment's ungraded or partial criteria | Templates with current/next levels and reference URLs; no preselected verdict. |

## Invariants

- Rule identifiers are unique within each repository, and ecosystem rule IDs are unique within the ecosystem namespace.
- Repository weights and rule weights are positive integers. Effort is the policy estimate 1–3. A path rule may declare `artifact_level` 1 or 2, never higher.
- An automatic observation has `level` 0–3 or `null` for unknown. Explicit structured operator reviews may reach level 5. `status` describes the predicate/review result; `level` is the scoring input and must not be replaced with a Boolean pass.
- Every applicable criterion has the same full, five-level denominator independent of available evidence. Unknown earns no demonstrated credit, but is not grouped with confirmed level-zero gaps.
- A review is stale if any revision differs. An invalid review cannot upgrade the automatic grade, and a positive review cannot override a confirmed automatic predicate failure.
- A valid adverse finding caps a criterion at the claimed level (0 for a proven absent required protection); never awards positive credit. Stale, incomplete or unpinned findings are rejected.
- Observed maturity excludes ungraded weight and is null for no graded evidence. Coverage metrics use full weight. The full-denominator demonstrated floor stays separate and drives secondary metric priority points.
- A comparison requires compatible scoring model, identical profile hash and criterion identities/weights. It measures the intersection of graded criteria separately, to expose changes in evidence coverage.

## Level transitions

```mermaid
flowchart LR
    U[Unknown evidence] -->|Inspect evidence| L0[0 Absent]
    U -->|Inspect evidence| L1[1 Documented]
    U -->|Inspect evidence| L2[2 Implemented]
    L0 --> L1
    L1 --> L2
    L2 --> L3[3 Verified]
    L3 --> L4[4 Live validated]
    L4 --> L5[5 Sustained]
```

This describes the intended improvement ladder, not a mandatory state machine. On each capture the criterion is graded from current evidence; a fresh review can assign any supported level or regress. A missing review remains unknown for a review-only question. An incomplete upgrade does not erase a valid automatic observation. More details: [methodology](methodology.md) and [rules](rules.md).
