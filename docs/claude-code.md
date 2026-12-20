# Agent tooling and documentation policy

The repository vendors the canonical [documentation-sync rule](https://github.com/koydas/ai-dev-tools/blob/main/rules/documentation-sync.md) into root `AGENTS.md`. `CLAUDE.md` imports it via `@AGENTS.md`; Claude and compatible Codex/Qwen Code hosts share the same policy. Local rules preserve the product boundary and evidence model.

No ai-dev-tools plugin or model runtime is installed or required by Engineering Maturity. To check policy drift against a matching ai-dev-tools checkout, run `node scripts/check-doc-policy.mjs /path/to/engineering-maturity` from that toolbox checkout. This is an optional independent check, not a dependency of the Python CLI.

## ADR procedure

The `new-adr` skill is available in two identical copies:

- [Claude Code](../.claude/skills/new-adr/SKILL.md)
- [Codex/Qwen Code](../.agents/skills/new-adr/SKILL.md)

They specify numbering, status, template, index and affected contract checks. Use the skill for architectural decisions, not minor wording changes. New ADRs remain Proposed until the owner accepts them; existing decision history is preserved. Model-specific invocation and permission behavior are host-dependent; the skill is shared Markdown, not proof of universal tool compatibility.

## Deep audit skill

Use [Claude Code deep-audit](../.claude/skills/deep-audit/SKILL.md) or [Codex/Qwen deep-audit](../.agents/skills/deep-audit/SKILL.md) for deliberate read-only source review and a local findings ledger. The default CLI does not invoke this skill automatically. See [audit procedure](audit.md).
