# Engineering Maturity — Claude instructions

@AGENTS.md

Start with `README.md`, then [architecture](docs/architecture.md), [methodology](docs/methodology.md) and [ADRs](docs/adr/README.md).

**v0.2 is implemented:** public read-only evidence capture, deterministic 0–5 grading, structured operator review, local reports and a revision-bound review queue. A low demonstrated score is an evidence floor, not a verdict on the engineering system or its author.

Keep capture isolated from scoring and reporting. The scoring core must not execute audited code or invoke an LLM. Operator reviews are attributable assertions subject to schema and revision checks; do not present them as independently verified evidence. Never publish personal snapshots or reviews without explicit operator authorization.

Executable contract/test attestation, automated semantic investigation, live operational telemetry, issue export and historical trends beyond pairwise comparison are **not implemented**. Consult [overview](docs/overview.md#scope) before changing the product boundary.
