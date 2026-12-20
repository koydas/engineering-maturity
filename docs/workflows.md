# Operator workflows

## Capture and inspect

```mermaid
flowchart TD
    P[Select profile] --> C[Capture public evidence at revisions]
    C --> S[Save snapshot]
    S --> E[Evaluate deterministic rules]
    E --> R[Grade and render local report]
    R --> G[Confirmed evidence gaps]
    R --> M[Next maturity opportunities]
    R --> U[Unverified evidence]
    G --> O[Operator chooses next work]
    M --> O
    U --> O
```

The CLI runs capture, evaluation and report writing in one invocation. The snapshot can then be replayed without the network. A high-priority item is an investigation or improvement proposal; the tool never creates a ticket or edits the audited repository automatically.

## Semantic review

```mermaid
flowchart TD
    Q[Generated review queue] --> H[Inspect evidence and record judgement]
    H --> V[Validate revision map and stage structure]
    V -->|Valid review| R[Apply reviewed level]
    V -->|Invalid or stale| A[Retain automatic level or unknown]
    R --> E[Re-evaluate same snapshot]
    A --> E
    E --> N[New local report and queue]
```

Copy the generated `review-queue.json` to a local review ledger. For each criterion you actually investigated, fill its level, reviewer, rationale and evidence stages. The `current_level`, `next_level` and `reference_urls` entries are guidance, not proof. A blank level does not authorize an award. The [review schema example](../profiles/reviews.example.json) demonstrates a structured level-3 record; level-4/5 need dated execution evidence. A valid positive review cannot override a confirmed predicate failure.

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --snapshot reports/first/snapshot.json --reviews reviews.json \
  --out reports/reviewed
```

## Deep audit

Follow [the risk-based audit procedure](audit.md) to inspect high-consequence failure paths and capture revision-bound findings. Re-run with `--findings findings.json` to include them. Do not invent source defects from filenames.

## Measure progress

After a change to an audited repository, capture again under the same profile and scoring model and supply a previous report:

```sh
python -m engineering_maturity --profile profiles/koydas.json \
  --previous reports/reviewed/report.json --out reports/next
```

A new commit invalidates affected revision-bound judgments; review new evidence rather than copying old grades. The comparison reports changes in criterion levels and axis scores/coverage when compatible, including observed maturity on the common graded cohort and counts of newly graded/unknown criteria. A change in observed maturity alone can result from sampling different criteria rather than changed grades. A changed profile/model requires a new baseline, not a numerical delta. Never equate a coverage increase or decrease with an engineering improvement without examining the changed evidence.
