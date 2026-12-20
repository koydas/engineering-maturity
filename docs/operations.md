# Operating Engineering Maturity

## Prerequisites and first run

Use Python 3.11+ from a checkout. Live collection also requires an authenticated GitHub CLI (`gh auth status`). No package installation is needed when invoking the module from the repository root.

```sh
python -m engineering_maturity --profile profiles/koydas.json --out reports/first
open reports/first/index.html  # macOS
```

Keep output directories unique; the tool rejects an existing directory. Reports contain captured public README text, paths, evidence URLs and optionally operator notes. They are local by default. Review ledgers may contain private analysis; do not publish them without reviewing disclosure. The repository ignores `reports/` and the default `reviews.json` and `findings.json`.

## CLI options

| Option | Behavior |
|---|---|
| `--profile` | Required JSON policy profile. |
| `--snapshot` | Replay a captured JSON snapshot, bypassing GitHub. |
| `--reviews` | Replace the snapshot's review ledger with the supplied JSON ledger for the new assessment. Preserve accepted records when editing the ledger. |
| `--findings` | Load a local revision-bound findings ledger; valid adverse findings may cap criterion grades. |
| `--previous` | Compare against a previous `report.json` if scoring model and profile match. |
| `--out` | Output directory, default `reports/latest`; must not already exist. |

`python -m engineering_maturity --help` lists the command contract. If installed from the project, `engineering-maturity` is also a console entry point.

## Troubleshooting

| Symptom | Interpretation and action |
|---|---|
| Low observed maturity or low demonstrated floor, low reviewed coverage | Low evidence depth may be limiting the assessment. Review the evidence queue; do not award a pass just for a document or filename. Unknown does not imply a defect. |
| `tree` error or incomplete tree | Check authentication/public visibility and API availability. Replay retains the known/unknown distinction. Capture again into a new directory when access is restored. |
| `ci:<workflow>` error | Check Actions read access, declared workflow filename and branch. A pending run is not a failed test; absent current-revision evidence is reported distinctly. |
| Review stale/invalid | Verify revision map, stage evidence, pinned source links, dates, and rationale. Reassess the candidate rather than manipulating the SHA. |
| Comparison rejected | Profile, criterion identities/weights, scoring model or report compatibility changed. Establish a new baseline or replay both snapshots under the same policy/model. |
| Output directory exists | Choose another output directory; history is intentionally not overwritten. |

Live collection may succeed with incomplete evidence; a zero process exit is not a quality gate. Inspect coverage and evidence statuses in the report. Unexpected argument/file/JSON/config errors fail the command. No automatic fix, actor registration or background scheduler runs.

For exact schema and review steps, see [report format](report-format.md) and [workflows](workflows.md).
