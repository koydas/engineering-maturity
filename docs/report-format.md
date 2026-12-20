# Report and snapshot format

All files are written under the new output directory by the CLI. The implementation is the authoritative contract; the files use JSON and versioned semantics, not a hosted API.

## `snapshot.json` — schema 1

| Field | Meaning |
|---|---|
| `schema_version` | 1 |
| `captured_at` | Capture timestamp |
| `repos` | Map keyed by `owner/repo`, recording name, revision/branch/URL/description if observed, `paths`, `tree_complete`, `errors`, optional `readme`, `ci` workflow samples, and optional `workflows` (declared quality workflow definition text by file name, v0.6; older snapshots lack it and their green runs are unknown) |
| `reviews` | Optional local review ledger applied by `--reviews`; copied into the derived replay snapshot |

## `report.json` — schema 4

| Field | Meaning |
|---|---|
| `schema_version`, `scoring_model` | 4, `evidence-ladder-v4` (same ladder and weights as v2; stricter predicates, so v2 and v3 reports are not comparable) |
| `captured_at`, `profile_hash`, `revisions` | Evidence timestamp, canonical-policy identity and observed repository SHAs |
| `axes`, `dimensions`, `repos` | Aggregations by the two axes, the axis/dimension, and repository/axis respectively |
| `priorities`, `opportunities`, `unknowns` | Per-axis ordered level-zero, partial, and ungraded criterion records |
| `checks` | Complete criterion records, including rule kind and any adverse grade cap |
| `audit` | `risk-backlog-v1` findings, investigations, improvements axis status and rejected findings, independent of score ranking |
| `comparison` | Optional prior-report result with `comparable` and either `reason` or axis/level changes |

Aggregations expose:

| Field | Meaning |
|---|---|
| `observed_maturity` | Weighted level on graded criteria only; null when none are graded. |
| `coverage`, `reviewed_coverage`, `verified_coverage` | Weighted graded, valid operator-reviewed and level-3-or-higher criteria respectively, divided by full weight. Not statistical confidence. |
| `demonstrated_floor`, `upper_bound` | Full-denominator demonstrated credit and unknown-only ceiling. |
| `score`, `observed_only`, `lower_bound` | Legacy aliases of `demonstrated_floor`, `observed_maturity`, `demonstrated_floor` respectively; meanings unchanged. |
| `earned`, `possible`, `unknown` | Weighted level points, full possible points and points available on ungraded criteria. |

Percentages may be null for empty denominators. A compatible comparison retains legacy floor/coverage changes and adds observed, reviewed and verified before/after, `newly_graded` and `newly_unknown` counts, and `common_graded` with before/after observed scores and intersection coverage on total weight. The common cohort is null-scored if empty. See [methodology](methodology.md#score-and-uncertainty) for formulas.

Criterion records include `repo`, `id`, `axis`, `dimension`, `label`, `effort`, `action`, `points`, predicate `status`, `detail`, `evidence`, `level` (0–5 or null), `level_label`, `evidence_method`, `review_error`, `revisions`, `next_level`, `next_effort`, `next_action`, `impact`, `remaining_impact`, and `priority`. `impact` refers to **one next level**. `evidence_method` distinguishes `automatic`, `operator_review`, and `unverified`. Do not compute maturity from the binary predicate `status`.

Each audit item provides criterion key, repository, axis, title, kind, priority, observation, impact, action, acceptance, evidence, revisions, reference URLs and source. Attributed defects add reviewer, ID and grade_cap. A grade restriction records the cap, responsible finding IDs and prior level when changed. Findings can also be supplied in snapshot schema 1 as optional `findings` and replayed offline; see [audit contract](audit.md).

## Additional artifacts

- `review-queue.json`: criterion-keyed ledger template; includes current/next level, action, next evidence and reference URLs. Existing valid reviews are preserved. A new entry has null `level`, not a pre-awarded judgment.
- `report.md`: readable assessment with complete lists, dimensions and audit trail.
- `index.html`: static [dashboard](dashboard.md).

## Compatibility

The v0.4 evaluator reads schema-1 evidence snapshots (including v0.1 capture) and compares compatible schema-2, schema-3 and schema-4 reports from their criterion records. Report v1 scores used a different formula and cannot be compared with v2, v3 or v4. Legacy binary review records do not satisfy the structured v2 review ledger. A new assessment from an old snapshot must write to a new directory. Future contract changes must preserve explicit version boundaries; do not silently reinterpret old reports.
