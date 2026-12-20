# Risk-based audit

The audit is a work backlog, not a game to raise the percentage. The full-profile demonstrated score remains the progress headline; unknown criteria remain in the denominator and verification queue. A confirmed missing protection earns 0/5. A validated adverse finding can cap an already assigned grade; it cannot increase credit.

## Evidence and priority

- Findings: directly observed control gaps, failed verification runs or signal gaps; an explicitly attributed source review may establish an engineering defect. A failing CI run alone does not prove the underlying source is defective.
- Investigations: missing or incomplete evidence, a possible profile mismatch, or failure scenarios not verified. These are not counted as defects. Prioritize high-consequence architecture, automation, reliability, execution and coherence questions at P1.
- Improvements: partially demonstrated mechanisms and signal opportunities. Rank by policy consequence and keep score gain secondary.

P0 is critical, P1 high, P2 medium, P3 low. Automatic diagnostics use policy estimates (P1–P3), not measured risk probability. A reviewer must justify P0/P1 based on the actual impact, exposure, blast radius and available recovery. For equal priorities, System precedes Signal, then ecosystem and runtime/infrastructure scope precede benchmark/template and knowledge-only scope; repository-specific probes precede generic criteria. The axis status is action_required for P0/P1 findings, verification_required for unresolved P0/P1 investigations, or no_high_priority_finding_observed. No score can override an action-required status.

Declared workflow absence on a complete tree with no workflow files is a GitHub Actions control gap; other workflow files imply policy drift to investigate. Pending, unavailable, cancelled or unsampled current-revision runs are not proof of a code failure. A completed failed, timed-out or startup-failed run is a verification failure. These descriptions do not assert branch protection settings or absence of all other CI providers.

## Deep review procedure

1. Open the high-priority criterion and all exact revisions from the snapshot. Read design claims, implementation, consumers and actual tests; look for a counterexample rather than checking file presence.
2. Examine invariants and failure paths: idempotency, concurrent workers, interruption between remote write and local journal commit, retries, permissions, rollback, schema drift and loss of state. For benchmarks, inspect oracle independence, seeds, model changes and confounders. For signal, trace claims through actual results.
3. Record exact expected vs observed behavior and source lines, impact, proposed correction and a falsifiable acceptance check. Distinguish static counterexample, executed reproduction and unresolved hypothesis in the observation. Only call a defect confirmed where the evidence supports it. An unresolved hypothesis is a risk.
4. Add a local entry based on [the example ledger](../profiles/findings.example.json). A defect must specify a grade cap 0–4; use 0 only when the criterion's required protection is proven absent, otherwise cap at the highest still justified level. Risk and improvement entries cannot cap grades.
5. Replay using the original snapshot. A stale revision, duplicate ID, missing field, invalid cap or missing pinned source path for an involved repo is rejected. These checks validate the ledger's structure/provenance, not the claim's truth. Do not copy grades to a later revision without inspecting it.

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --snapshot reports/first/snapshot.json --findings findings.json \
  --out reports/deep-audit
```

The default CLI does not execute audited programs or call an LLM. Review by a human or specifically authorized local coding agent is a separate activity; use a safe sandbox for deliberate execution. A confirmed finding needs source evidence, not a fabricated test result. Keep findings local; no automatic issue or PR creation.

Each entry includes id, criterion (repo + colon + rule ID), revisions, kind, priority, reviewer, title, observation, impact, action, acceptance and evidence URLs. Every involved repository must have a pinned captured file URL; additional GitHub evidence may support the claim. Defects need an explicit integer grade_cap. The smallest accepted cap prevails; higher positive caps cannot assign a grade to an unknown. Zero can establish a confirmed operator-reviewed absence. Existing better grades are restricted; existing worse grades remain. Findings and review ledgers are separate; resolve conflicting evidence manually.
