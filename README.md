# Engineering Maturity

**Find the next improvement worth doing, not the next metric worth gaming.**

A read-only portfolio assessment harness for independent GitHub repositories. It produces two separate scorecards and ranked backlogs:

- **System** — observable architecture, reliability, automation, maintainability and cross-repository evidence.
- **Signal** — whether a reviewer can find the problem, scope, reproducible usage and concrete evidence of the work.

Neither score estimates developer rank, salary, popularity or commercial value. Stars, followers, commit counts and lines of code are excluded. A passing artifact rule proves the artifact exists, not that the design is correct.

## Quick start

Python 3.11+ and authenticated [GitHub CLI](https://cli.github.com/) are required for live capture. No pip dependencies, LLM or database. Run from the repository root:

```sh
gh auth status
python -m engineering_maturity --profile profiles/koydas.json --out reports/first
open reports/first/index.html  # macOS
```

Copy `profiles/example.json` and replace `OWNER/REPO` with your public repositories, then customize weights, quality workflows, artifact criteria and cross-repository checks. The bundled Koydas profile is an example tailored to nine flagship repositories, not a generic ranking of all GitHub accounts.

Every invocation writes five files in a **new directory**:

| File | Purpose |
|---|---|
| `index.html` | Offline dashboard: scores, ranked recommendations, repository breakdown, expandable evidence. |
| `report.md` | Human-readable backlog and audit trail. |
| `report.json` | Machine-readable assessment and comparison; suitable for other tooling. |
| `snapshot.json` | Captured public evidence and pinned revisions; replay without GitHub. |
| `review-queue.json` | Prioritized revision-bound review ledger template. Fill only based on inspected evidence; no automatic verdicts. |

## Compare and replay

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --out reports/next --previous reports/first/report.json
python -m engineering_maturity --profile profiles/koydas.json \
  --snapshot reports/first/snapshot.json --out reports/replay
```

The comparison rejects changed profiles **and changed scoring models**. Replay a v0.1 snapshot with v0.2 to establish a fresh baseline; do not compare the binary score to the maturity score. Evidence coverage and the unresolved-evidence ceiling are shown separately.

## Semantic review (optional, but important)

Architecture correctness, real execution and meaningful impact cannot be inferred from filenames. These checks remain **unknown** until reviewed. Copy the generated `review-queue.json` (or `profiles/reviews.example.json`) to a local ledger, pin each judgment to the captured SHA(s), specify a level and provide cumulative structured evidence for every level claimed, then rerun:

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --snapshot reports/first/snapshot.json --reviews reviews.json --out reports/reviewed
```

A new revision invalidates the earlier judgment. A binary pass is no longer accepted. This is attributable operator evidence, not an independent certification. An operator review can deepen an automatic finding but cannot override a confirmed predicate failure.

## Evidence ladder (v0.2)

| Level | System evidence | Signal evidence |
|---|---|---|
| 0 | Confirmed absence or failed criterion | Claim/evidence missing |
| 1 | Documented requirement | Discoverable purpose or limitation |
| 2 | Implementation artifact or reviewed implementation | Specific claim linked to implementation |
| 3 | Executed verification of the claimed behavior | Independently checkable outcome or reproduction |
| 4 | Validated in representative real execution | Real use case with a measurable outcome |
| 5 | Sustained results over time | Sustained comparable outcomes over time |

An automatic path or README check is capped at 1 or 2; successful declared CI at the exact pinned revision earns at most 3 for **that workflow criterion**, not proof that every invariant passes. Level 4 and level 5 require explicit revision-bound operator evidence. Level 5 requires distinct dated observations at least 30 days apart. A link or filename alone cannot prove these stages.

## How priorities work

For each axis, the **demonstrated score** is `100 × sum(weight × level) / (5 × sum(weight))`. Unknowns earn no demonstrated points but remain unverified rather than defects. It is an evidence floor, **not an estimate of actual maturity**. Coverage reports the weighted share of graded criteria; operator-reviewed coverage is shown separately. The diagnostic on graded criteria alone is not the headline score. The unknown ceiling assumes only the currently unknown criteria receive full credit; it is not a confidence interval.

The backlog separates confirmed level-0 gaps, partial maturity (next level), and unknown evidence. Rank by **one** incremental level's weighted points divided by estimated effort. Advancing beyond level 3 is treated as large effort; actual engineering ROI remains an operator decision.

See [methodology](docs/methodology.md) and [ADR-0002](docs/adr/0002-strict-maturity-ladder.md).

## Documentation

- [Overview and product boundary](docs/overview.md)
- [Architecture and domain model](docs/architecture.md) · [domain model](docs/domain-model.md)
- [Methodology and rules](docs/methodology.md) · [profile and predicate contracts](docs/rules.md)
- [Operator workflows](docs/workflows.md) · [operations](docs/operations.md) · [dashboard](docs/dashboard.md)
- [Report and snapshot schema](docs/report-format.md) · [GitHub provider](docs/github-provider.md)
- [Development and testing](docs/development.md) · [agent tooling](docs/claude-code.md)
- [Architecture decision records](docs/adr/README.md) — decision history, dependencies and status.

See the [complete documentation index](docs/README.md).

## Current limitations

- Checks inspect pinned public GitHub trees, README content, repository descriptions and explicitly selected workflow runs. They do not execute the audited code, prove correctness, inspect private repositories, or perform a security audit.
- A README scope marker or link is a discoverability proxy, not a validation of a claim. Cross-repository artifact rules check evidence presence, not semantic contract compatibility. Use an actual contract checker for that.
- Workflow runs are sampled (10 per declared workflow on the default branch); only completed runs matching the pinned commit count. A historical green run never certifies the new revision.
- No LLM judgment, production adoption telemetry, live uptime tests, or external comparative developer benchmark in v0.2.
- The evidence capture is read-only; reports are local and ignored by Git. No issue creation or writes to audited repositories.

## Development

```sh
python -m unittest discover -s tests -v
python -m engineering_maturity --help
```
