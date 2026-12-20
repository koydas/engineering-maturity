# Methodology

## Separate the two decisions

System rules establish that engineering mechanisms have observable, versioned artifacts, and that declared CI succeeded at the captured revision where available. Signal rules measure whether a reader can find usage, limitations and links to concrete source material. They are deliberately independent: improving a README cannot repair a failed system invariant.

## Rules and evidence

- `paths`: AND of groups, each group OR of glob patterns. Pass requires all groups to be matched in the pinned tree. Missing paths are gaps only when the tree is complete.
- `ci`: every workflow in the repository profile needs a successful latest completed run at the pinned default-branch SHA; a pending run or API failure is unknown. No completed run in the sampled history is a gap in evidence availability, not proof of a code defect.
- `description`, `readme_setup`, `readme_scope`, `readme_evidence`: presentation/discoverability proxies. README links check existence of relative paths, not link semantics or external URL availability.
- `cross_repo_rules`: all configured repository/path groups must be observed. They identify the presence of an integration boundary; they **do not** execute compatibility tests.

Rule weights are policy, not empirical measurements. Repository weight prioritizes strategically important projects. Choose these before capture and retain the profile hash for comparable runs.

## Score contract

Each rule is pass, gap or unknown. The score is `100 * passed_weight / (passed_weight + gap_weight)` and null if no known observations exist. Coverage is `100 * known_weight / total_weight`. Conservative and optimistic bounds use the full denominator and count unknown weight as zero or full credit respectively.

To prioritize, use `100 * rule_weight * repo_weight / total_axis_weight / effort`. This is recoverable score points per estimated effort, not engineering ROI. Review technical importance and dependencies manually; do not optimize scores at the expense of actual reliability. Rank unknowns separately as evidence acquisition tasks.

## Next iterations

1. Add executable evidence adapters for external contract checks, measured model evaluations and production observations. Treat absence of these sources as unknown, never invent evidence.
2. Add a trend dashboard across comparable snapshots and optional read-only issue export for operator review.

No agent autonomy, live model usage, adoption or security assessment is implied by the current artifact checks.

## Semantic review ledger

`review` rules deliberately remain unknown until a person (or an explicitly reviewed external assessment) records a pass/gap, reviewer, rationale and at least one public GitHub evidence link in that repository. The record must name the exact captured revision; a new commit makes it stale. See `profiles/reviews.example.json`. This is an attributable operator assertion, not proof that an independent audit was performed. Keep the ledger outside Git if it contains internal notes.

Use `--reviews path/to/reviews.json` alongside `--snapshot` to add judgments to already captured evidence. The resulting snapshot includes those judgments so replay is reproducible. Do not award a pass merely for having a README or an ADR.
