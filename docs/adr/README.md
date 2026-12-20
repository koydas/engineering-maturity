# Architecture Decision Records

ADRs capture durable choices and trade-offs. The status records owner approval, not whether code exists. New records remain Proposed until reviewed; an implemented decision can still await explicit acceptance. Preserve historic records and supersession links.

| ADR | Status | Implementation |
|---|---|---|
| [ADR-0001 — Evidence-first diagnostics and separate axes](0001-evidence-first-scoring.md) | Accepted for v0.1; scoring portion superseded by 0002 | Capture and axes retained; original binary score retired |
| [ADR-0002 — Strict maturity ladder](0002-strict-maturity-ladder.md) | Accepted for v0.2; presentation revised by 0007 | Ladder and floor retained |
| [ADR-0003 — Public read-only GitHub capture](0003-public-read-only-github-capture.md) | Proposed | Existing implemented boundary |
| [ADR-0004 — Pinned snapshots and compatible replay](0004-pinned-snapshots-and-compatible-replay.md) | Proposed | Existing implemented boundary |
| [ADR-0005 — Revision-bound operator evidence](0005-revision-bound-operator-evidence.md) | Proposed | Existing implemented review contract |
| [ADR-0006 — Local reports and human-controlled improvement](0006-local-reports-and-human-controlled-improvement.md) | Proposed | Existing implemented boundary |
| [ADR-0007 — Separate observed maturity and evidence coverage](0007-separate-maturity-and-evidence-coverage.md) | Proposed | Implemented in v0.3; headline revised by 0008 |
| [ADR-0008 — Risk-first audit and adverse grade caps](0008-risk-first-audit.md) | Proposed | Implemented in v0.4 |

```mermaid
flowchart TD
    A1[0001 Evidence-first axes] -->|Scoring superseded by| A2[0002 Maturity ladder]
    A1 --> A3[0003 Read-only capture]
    A3 --> A4[0004 Pinned replay]
    A2 --> A5[0005 Operator evidence]
    A4 --> A5
    A2 --> A6[0006 Local reports and priorities]
    A4 --> A6
    A5 --> A6
    A2 -->|Presentation revised by| A7[0007 Maturity and coverage]
    A4 --> A7
    A7 --> A8[0008 Risk-first audit]
    A5 --> A8
```

To add a decision, follow the [ADR procedure](../claude-code.md#adr-procedure). See [architecture](../architecture.md) for implementation boundaries.
