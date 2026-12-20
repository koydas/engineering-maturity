---
name: deep-audit
description: Investigate high-consequence Engineering Maturity criteria against pinned source; produce local evidence-bound findings and actionable acceptance checks.
---

1. Read AGENTS.md and docs/audit.md. Inspect the latest report.json, snapshot.json and review-queue.json; select P0/P1 findings/investigations by consequences, not potential points.
2. Use read-only access to exact snapshot SHAs; inspect source, tests, declarations and actual CI logs. Never execute audited code, upload its contents to another model, write issues or modify repos by default.
3. Challenge invariants (crash window, idempotency, concurrency, duplicate delivery, permissions, compatibility, oracle independence). Look for a concrete counterexample. Trace through producer, consumer and verification. Report only observations supported by source or actual execution; tell the operator what remains unverified.
4. Write local findings.json following profiles/findings.example.json. For each defect record expected/observed behavior, evidence at pinned captured source paths, impact, concrete correction, falsifiable acceptance, and explicit grade_cap (0 only for a proven absent protection). For an unresolved risk do not cap a grade. For improvements do not invent a defect.
5. Replay with --findings findings.json and a new --out directory. Review rejected records and resulting grade transitions. Never fabricate evidence, change weights to inflate results, or treat zero findings as an all-clear.
