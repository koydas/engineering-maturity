# Profile and rule configuration

The profile is the evaluation policy. The risk-based audit consumes rule actions and consequence dimensions without changing weights; validated findings can cap grades (see [audit](audit.md)). A change in profile changes the meaning and weighting of the score; do not compare earlier scores directly after editing it.

## Profile structure

Start with [`profiles/example.json`](../profiles/example.json). [`profiles/koydas.json`](../profiles/koydas.json) demonstrates an ecosystem-specific selection, repository weights and extra evidence criteria without hard-coding them in the evaluator.

- `schema_version`: currently 1.
- `rules`: common rules evaluated for each repository (optional `roles` limits applicability).
- `repositories`: name in `owner/repo` format, positive integer `weight` (default 1), optional `role`, `quality_workflows` filenames and local `rules`.
- repository `verification_patterns`: optional list (at most 50) of literal substrings of 3–200 characters naming a repository-specific test entry point (for example `scripts/ci.sh`). A `run:` line containing one counts as verification, subject to the same swallowing checks. Part of the profile, so changing it changes the profile hash.
- `cross_repo_rules`: ecosystem rules with a nonempty `requires` map from declared repository names to artifact groups. Their repository multiplier is 1.

Each rule declares `id`, `axis` (`system` or `signal`), `dimension` (defaults to axis), `label`, positive integer `weight`, `effort` 1–3, `action` and its predicate `kind`. Path predicates use `groups`; each group must contain at least one matching alternative. `artifact_level` is optional and restricted to 1 or 2 for `paths` rules.

## Rule kinds

| Kind | Automatic evidence | Maximum automatic level |
|---|---|---:|
| `paths` | AND across groups, OR across glob alternatives; pinned tree paths | 1 by default, explicit implementation-artifact rule 2 |
| `ci` | Latest completed run for every declared workflow at pinned SHA and branch succeeds **and** its captured definition runs a recognised verification command that can fail the job (see [methodology](methodology.md#reliability-rules-models-v3-and-v4)) | 3 |
| `description` | Nonempty repository description | 1 |
| `readme_setup` | Setup heading or command marker | 1 |
| `readme_scope` | Scope or limitation marker | 1 |
| `readme_evidence` | At least two distinct relative links resolving to captured files or a directory's README | 2 |
| `review` | None; explicit review ledger required | Unknown automatically |
| ecosystem cross-repository rule | All declared repository/path groups observable | 2 |

A rule can be structurally satisfied yet remain far from mature. The level caps are part of the [maturity policy](methodology.md), not the number of artifact matches. Globs are matched against captured paths, not file contents; explicitly scope them to implementation rather than fixtures where relevant.

## Example

```json
{
  "id": "reconciliation-contract",
  "axis": "system",
  "dimension": "reliability",
  "kind": "paths",
  "artifact_level": 2,
  "label": "Reconciliation implementation evidence",
  "weight": 25,
  "effort": 2,
  "groups": [["src/reconciliation.py"], ["tests/test_reconciliation.py"]],
  "action": "Review the invariant and retain independent executed verification."
}
```

This proves only the listed files exist, not that a tested invariant is correct. The review owner can use the generated ledger to record deeper evidence; missing or stale review records cannot promote an observation. See [workflows](workflows.md#semantic-review) and [report format](report-format.md).
