# Report and snapshot format

All files are written under the new output directory by the CLI. The implementation is the authoritative contract; the files use JSON and versioned semantics, not a hosted API.

## `snapshot.json` — schema 1

| Field | Meaning |
|---|---|
| `schema_version` | 1 |
| `captured_at` | Capture timestamp |
| `repos` | Map keyed by `owner/repo`, recording name, revision/branch/URL/description if observed, `paths`, `tree_complete`, `errors`, optional `readme`, and `ci` workflow samples |
| `reviews` | Optional local review ledger applied by `--reviews`; copied into the derived replay snapshot |

## `report.json` — schema 2

| Field | Meaning |
|---|---|
| `schema_version`, `scoring_model` | 2, `evidence-ladder-v2` |
| `captured_at`, `profile_hash`, `revisions` | Evidence timestamp, canonical-policy identity and observed repository SHAs |
| `axes`, `dimensions`, `repos` | Aggregations by the two axes, the axis/dimension, and repository/axis respectively |
| `priorities`, `opportunities`, `unknowns` | Per-axis ordered level-zero, partial, and ungraded criterion records |
| `checks` | Complete criterion records |
| `comparison` | Optional prior-report result with `comparable` and either `reason` or axis/level changes |

Aggregations include `score`, `observed_only`, `coverage`, `reviewed_coverage`, `lower_bound`, `upper_bound`, `earned`, `possible`, `unknown`. Points use the full maturity denominator; the upper bound only assigns full credit to presently unknown criteria. Percentages may be null for empty denominators. See [methodology](methodology.md#score-and-uncertainty) for formulas.

Criterion records include `repo`, `id`, `axis`, `dimension`, `label`, `effort`, `action`, `points`, predicate `status`, `detail`, `evidence`, `level` (0–5 or null), `level_label`, `evidence_method`, `review_error`, `revisions`, `next_level`, `next_effort`, `next_action`, `impact`, `remaining_impact`, and `priority`. `impact` refers to **one next level**. `evidence_method` distinguishes `automatic`, `operator_review`, and `unverified`. Do not compute maturity from the binary predicate `status`.

## Additional artifacts

- `review-queue.json`: criterion-keyed ledger template; includes current/next level, action, next evidence and reference URLs. Existing valid reviews are preserved. A new entry has null `level`, not a pre-awarded judgment.
- `report.md`: readable assessment with complete lists, dimensions and audit trail.
- `index.html`: static [dashboard](dashboard.md).

## Compatibility

The v0.2 evaluator reads schema-1 evidence snapshots (including v0.1 capture). Report v1 scores used a different formula and cannot be compared with report v2. Legacy binary review records do not satisfy the structured v2 review ledger. A new assessment from an old snapshot must write to a new directory. Future contract changes must preserve explicit version boundaries; do not silently reinterpret old reports.
