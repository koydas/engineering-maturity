# ADR-0003: Public read-only GitHub capture and isolated deterministic core

- **Date:** 2026-12-20
- **Status:** Proposed (documents implemented v0.1/v0.2 boundary; owner acceptance pending)

## Context

Engineering evidence is hosted in independent repositories. An assessment should not need execution rights, a checkout of arbitrary source code, or the ability to alter repository state. GitHub access can be incomplete, truncated or unavailable.

## Decision

Use an isolated `gh api --method GET` collector for explicit public profile repositories. Reject private visibility. Read source paths and root README at pinned revisions, plus a bounded sample of declared workflow runs. Pass a normalized local snapshot to a pure scoring core. Never execute audited code, retrieve secrets, create issues or modify repository state.

## Rationale

The collection constraint reduces permissions and makes offline evaluation independently testable. Evidence availability is explicit; a network failure cannot masquerade as a successful check.

## Alternatives considered

- Clone and execute every project: broader security and runtime surface; not needed for v0.2 structural evidence.
- Embed a GitHub SDK in scoring: couples policy evaluation and external state; avoid.
- Ask a model to inspect the repositories directly: harder to reproduce and audit; not in this product boundary.

## Consequences

Public evidence is limited to collected fields; code semantics and test logs are not collected automatically. A sequential scan is not an atomic multi-repo capture. New providers or executable attestation require an explicit adapter contract and independent authorization where applicable.

## Open questions

How should a future evidence adapter retrieve independently generated contract/test attestations without executing untrusted repositories?

Implementation and failure modes: [provider](../github-provider.md), [architecture](../architecture.md).
