---
name: new-adr
description: Add or supersede an Engineering Maturity architecture decision record, preserve decision status and update the index and affected contracts.
---

1. Use an ADR for a consequential architecture or policy decision. A wording correction belongs in the existing document, not a new ADR.
2. Inspect `docs/adr/` and increment the highest four-digit number. Never reuse a number.
3. Create `docs/adr/NNNN-kebab-title.md` with `# ADR-NNNN: Title`, `- **Date:** YYYY-MM-DD`, `- **Status:** Proposed`, and Context, Decision, Rationale, Alternatives considered, Consequences and Open questions sections. Cite current implementation evidence; distinguish proposed changes from shipped behavior.
4. Only the owner accepts an ADR. To replace an accepted decision, link the superseding record and preserve its history.
5. Update `docs/adr/README.md`, its dependency diagram and the affected guides: README, overview, architecture, domain model, workflows, rules, methodology, report format, operations and development. Do not edit generated audit reports to make scores look better.
6. Run `python -m unittest discover -s tests -v`, including documentation tests, and report the documentation impact per `AGENTS.md`. Check diagram semantics against the actual code.
7. Keep `.agents/skills/new-adr/SKILL.md` and `.claude/skills/new-adr/SKILL.md` identical.
