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

Every invocation writes four files in a **new directory**:

| File | Purpose |
|---|---|
| `index.html` | Offline dashboard: scores, ranked recommendations, repository breakdown, expandable evidence. |
| `report.md` | Human-readable backlog and audit trail. |
| `report.json` | Machine-readable assessment and comparison; suitable for other tooling. |
| `snapshot.json` | Captured public evidence and pinned revisions; replay without GitHub. |

## Compare and replay

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --out reports/next --previous reports/first/report.json
python -m engineering_maturity --profile profiles/koydas.json \
  --snapshot reports/first/snapshot.json --out reports/replay
```

The comparison rejects changed profiles rather than reporting misleading gains. Evidence coverage and score bounds are always shown. A score is not comparable to the original qualitative 83/100 review: this implementation measures transparent proxies, not expert judgment.

## Semantic review (optional, but important)

Architecture correctness, real execution and meaningful impact cannot be inferred from filenames. These checks remain **unknown** until reviewed. Copy `profiles/reviews.example.json` to a local ledger, pin each judgment to the captured SHA, include rationale and evidence, then rerun:

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --snapshot reports/first/snapshot.json --reviews reviews.json --out reports/reviewed
```

A new revision invalidates the earlier judgment. This is attributable operator evidence, not an independent certification.

## How priorities work

Each profile rule declares axis, dimension, weight, estimated effort (1 = small, 2 = medium, 3 = large), action and an evidence predicate. Repository weights multiply rule weights. An unavailable API, truncated tree or inaccessible README is **unknown**, not a failed check.

For each axis, confirmed passes earn their weight; confirmed gaps earn zero. Unknown weights are excluded from the observed score and included in the uncertainty range. Coverage is known weight / total weight. The score is null when coverage is zero. Gap impact is the maximum recoverable weighted points as a percentage of the *total* axis weight; rank = impact / effort. Effort is an estimate from the profile, not measured delivery time. Unknowns have their own investigation queue.

See [methodology](docs/methodology.md) and [ADR-0001](docs/adr/0001-evidence-first-scoring.md).

## Current limitations

- Checks inspect pinned public GitHub trees, README content, repository descriptions and explicitly selected workflow runs. They do not execute the audited code, prove correctness, inspect private repositories, or perform a security audit.
- A README scope marker or link is a discoverability proxy, not a validation of a claim. Cross-repository artifact rules check evidence presence, not semantic contract compatibility. Use an actual contract checker for that.
- Workflow runs are sampled (10 per declared workflow on the default branch); only completed runs matching the pinned commit count. A historical green run never certifies the new revision.
- No LLM judgment, production adoption telemetry, live uptime tests, or external comparative developer benchmark in v0.1.
- The evidence capture is read-only; reports are local and ignored by Git. No issue creation or writes to audited repositories.

## Development

```sh
python -m unittest discover -s tests -v
python -m engineering_maturity --help
```
