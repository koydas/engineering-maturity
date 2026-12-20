# Architecture

A local, read-only CLI with an I/O boundary at capture and deterministic evaluation over an immutable-in-practice input snapshot. No daemon, database, LLM or audited-code execution is required.

## Ownership and components

| Component | Implementation | Responsibility |
|---|---|---|
| CLI | [`__main__.py`](../engineering_maturity/__main__.py) | Validate profile, select capture or replay, optionally incorporate reviews and compare, write a new output directory. |
| Collector | [`collect.py`](../engineering_maturity/collect.py) | Public repository metadata, pinned commit/tree, README and declared workflow-run sample; retain incomplete-state errors. |
| Predicates | [`rules.py`](../engineering_maturity/rules.py) | Deterministic evidence presence, metadata, README and workflow outcomes. No network. |
| Maturity policy | [`maturity.py`](../engineering_maturity/maturity.py) | Automatic grade caps, next evidence guidance, revision-bound review validation and review-queue template. |
| Scoring | [`score.py`](../engineering_maturity/score.py) | Profile validation, repository/axis/dimension aggregation, priority queues, independent observed maturity and evidence coverage, common-cohort deltas. |
| Diagnostic audit | [`audit.py`](../engineering_maturity/audit.py) | Classify findings, verification and improvements independently of metric points; validate attributed adverse findings at pinned revisions. |
| Presentation | [`report.py`](../engineering_maturity/report.py) | Derived local Markdown and standalone HTML from the report; presentation cannot change the verdict. |

```mermaid
flowchart TD
    Profile[Profile JSON] --> CLI[CLI]
    CLI -->|Live capture| Collector[GitHub collector]
    GH[Public GitHub] -->|GET only| Collector
    Collector --> Snapshot[Snapshot v1]
    CLI -->|Offline replay| Snapshot
    Ledger[Optional operator ledger] --> Snapshot
    Profile --> Score[Scoring core]
    Snapshot --> Score
    Score --> Rules[Deterministic predicates]
    Rules --> Score
    Score --> Maturity[Maturity and review validation]
    Maturity --> Score
    Previous[Optional previous report] --> Compare[Comparison]
    Score --> Compare
    Compare --> Report[Report v4]
    Report --> Output[Local Markdown and HTML]
    Report --> Queue[Review queue template]
    Snapshot --> Files[New local output directory]
    Report --> Files
    Output --> Files
    Queue --> Files
```

## Trust boundaries

- The collector explicitly refuses non-public repositories and invokes `gh api --method GET`. It never clones, installs or executes the target.
- Pin the default branch commit; read the tree at that commit's tree SHA and README at the commit SHA. CI is sampled by workflow and default branch; only current-revision completed runs can establish a qualifying check.
- Repository text is data. The README predicates inspect tokens and links; there is no instruction interpretation, remote link fetching or model call.
- The operator review ledger binds a judgment to the relevant revision(s), includes rationale and cumulative evidence stages, and is stored inside a derived replay snapshot. Validation is structural, not an independent verification of claim truth.
- Reports are output artifacts, not the authoritative GitHub state. Never report an absent workflow run as proof of a software defect.
- No remote mutation follows from evaluation. A proposed remediation remains an operator decision.

## Reproducibility

The same snapshot and profile produce the same grade and priority rules; output paths and optional previous comparison are separate orchestration concerns. Each snapshot records the capture timestamp and repository SHA. Report schema v4 adds risk-based audit and adverse grade caps while retaining the v2 scoring model and profile hash, v3 observed-maturity and coverage fields, and v2-compatible comparisons. Snapshot schema v1 remains reusable. The capture itself is sequential and is not an atomic portfolio-wide GitHub snapshot.

See [domain model](domain-model.md), [provider](github-provider.md), [report contract](report-format.md) and [ADRs](adr/README.md).
