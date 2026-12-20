# Methodology — strict evidence ladder v4

## Two independent axes

System measures demonstrated engineering mechanisms. Signal measures demonstrated communication and discoverability of the engineering work. Improving a README cannot repair a failed invariant. Neither axis claims to measure the developer's rank.

## Level contract

| Level | System | Signal |
|---|---|---|
| 0 | Confirmed gap | Missing evidence marker or failed criterion |
| 1 | Documented | Discoverable |
| 2 | Implemented artifact or reviewed implementation | Concrete evidence links |
| 3 | Executed verification | Independently checkable result |
| 4 | Real representative execution | Measurable real outcome |
| 5 | Sustained, repeatable outcomes | Sustained comparable outcomes |

Automatic predicates award limited evidence credit: path checks default to level 1; explicit source/config artifact checks can reach level 2 (presence, not correctness); cross-repository presence and resolved README evidence links reach level 2; other README/description checks reach level 1. Declared quality CI runs that succeeded at the exact pinned commit reach level 3 for the workflow criterion only. A missing or failing criterion earns 0. An unavailable API or incomplete evidence yields `null`, not level 0. No automatic predicate reaches level 4 or 5. Presence of a test file does not establish executed verification.

## Score and uncertainty

For criterion weight `w` (repository weight × rule weight) and level `l` in [0,5]:

- **Observed maturity (secondary diagnostic):** `100 × Σ(w × l) / (5 × Σw_graded)`; null if none. This describes graded criteria only, including confirmed level-zero gaps, not actual unknown maturity.
- **Graded coverage:** `100 × Σw_graded / Σw`. Indicates the breadth of observations.
- **Operator-reviewed coverage:** `100 × Σw_reviewed / Σw`. Indicates the share with valid revision-bound judgments, not independent certification.
- **Verified-or-higher coverage:** `100 × Σw_level≥3 / Σw`. Indicates evidence graded at verification stage or higher, not verification of every feature.
- **Demonstrated floor (headline):** `100 × Σ(w × l) / (5 × Σw)`, treating ungraded criteria as zero demonstrated credit, never as defects. The denominator is unchanged from v0.2.
- **Unknown-only ceiling:** demonstrated floor plus the maximum credit for currently ungraded criteria only. It is not an upper bound on potential future improvements and not a statistical confidence interval.

All coverage percentages use the full applicable weight, and are null when that weight is zero. Coverage indicators are evidence diagnostics, not statistical confidence. A high observed maturity on low coverage can be misleading. Compare grades on the same weighted cohort of criteria graded at both dates; when no common grade exists, that comparison is null. A coverage shift can raise or lower the conditional observed diagnostic without an engineering change.

A low demonstrated score with little semantic review is not proof of low maturity. It describes how much evidence the selected profile has established. The policy deliberately refuses to give full credit to structural metadata. Scores are not calibrated percentiles or interchangeable with v0.1 binary scores. Profile/model changes invalidate comparisons. v0.3 changes presentation and adds a common-cohort diagnostic, not the ladder, prior demonstrated score or priorities. v0.5 (model v3) and v0.6 (model v4) tighten predicates only (see below); they can lower a score and never raise one, so reports of earlier models are rejected by `--previous`: replay the old snapshot with the current evaluator to rebase.

## Priorities

The primary backlog ranks consequence, not recoverable points. See [risk-based audit](audit.md). A valid attributable finding can cap a grade, with 0 for a confirmed missing protection. Unknowns remain investigations. The following score diagnostics are secondary.

Each level is a separate improvement step. Rank confirmed gaps, partially demonstrated criteria and unverified evidence independently using one level's recoverable points (`100 × w / (5 × Σw)`) divided by estimated next-step effort. The effort floor is medium at level 3 and large for levels 4–5; these are policy estimates. Review dependencies and actual engineering impact manually. The remaining potential points are reported for context but never ranked as one step.

## Structured review ledger

A review may be attached to any rule, including ecosystem rules. `revisions` maps every involved public repository to its captured SHA. `level`, `reviewer`, `rationale` and `evidence` are required. Each evidence entry provides `stage`, `url` in the reviewed repository, and `detail`; all stages from 1 through the claimed level must be represented (stage 0 for a confirmed missing criterion). Stage 2 requires pinned source evidence for each reviewed repository. Stage 4 requires a dated real-execution observation. Stage 5 requires at least two distinct dated evidence URLs, at least 30 days apart. Execution dates cannot postdate the snapshot. See `profiles/reviews.example.json`.

Review judgments can elevate or lower a confirmed partial level, but a positive judgment cannot override a confirmed automatic predicate failure. An invalid or stale review cannot upgrade a result. These schema checks establish attribution and evidence structure, not truth or independent certification; reviewers must inspect the linked evidence and explain the observed outcome. A bare binary pass is invalid. Local snapshots remain replayable; old review records require migration to the structured format. Keep private notes outside Git.

## Reliability rules (models v3 and v4)

Missing evidence never earns credit and never leaves the demonstrated floor higher than the evidence supports; these rules only remove credit that earlier predicates could grant without proof.

- `readme_scope` needs a scope/limitation heading or a leading label (`Status:`, `**Limitations**:`); the same word inside prose no longer counts.
- A review's level-2 implementation evidence must be a file that exists in the captured tree at the pinned SHA; a plausible URL to a missing path invalidates the review (level reverts to unknown, no credit).
- A completed-run gap at HEAD is reported as such: no run among the 10 sampled default-branch runs is graded 0 and listed as a P1 investigation stating that a path-filtered trigger, a never-run commit and a sampling miss are not distinguished. An older green run is never accepted in its place.
- (v4) A green `ci` run earns level 3 only if the captured workflow definition contains a recognised test, lint or validation command in a `run:` step that can fail the job. Definition not captured (an older snapshot) or no recognised command (a deploy-only workflow, a custom script) is unknown: no credit. Recognised commands that are swallowed (`|| true`), under `continue-on-error: true` or `if: false` are a confirmed gap (level 0) and a P1 control gap. The reader is line-based and static; it proves a command is wired in, not that it asserts anything. Declare a repository's own entry point with `verification_patterns`.
- (v4) A missing run at HEAD is annotated when the definition has no `push` trigger (a pull-request-only gate leaves no run on the default-branch HEAD) or has path filters. The grade stays 0: the pinned revision is unverified either way.
- Bundled profiles no longer treat an ADR index (`docs/adr/README.md`) or a `testing.md` document as architecture-decision or test artifacts.

## Boundaries

No execution of audited code, production observation, private repository audit or live LLM judgment is performed automatically. Cross-repository presence is not semantic compatibility. More sophisticated executable evidence adapters should validate specific guarantees and retain outputs with exact source revisions.
