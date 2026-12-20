# Local dashboard

`index.html` is a standalone, static view of `report.json`, rendered by [`engineering_maturity/report.py`](../engineering_maturity/report.py). It can be opened on the Mac without a local server or network. Evidence links may navigate to public GitHub when clicked. No JS framework, remote assets, database or hosted dashboard is required.

## Reading order

1. **System and Signal**: demonstrated floor on the full profile, observed maturity on graded criteria (unknown if none), graded, operator-reviewed and verified-or-higher coverage on full weight; demonstrated floor and unknown-only ceiling. Evidence coverage is not statistical confidence. A high observed grade with low coverage is not proof of broad maturity.
2. **Risk-based audit**: findings, high-consequence investigations and improvements, each with consequence, evidence, action and acceptance. Adverse review grade caps and rejected records are visible.
3. **Comparison**: observed maturity, coverage, demonstrated floor and common-graded cohort before/after, plus counts of newly graded and newly unknown criteria; explicit noncomparability for incompatible reports.
4. **Confirmed evidence gaps**: level-zero criteria with an action and priority. A failed verification criterion is not a proven source-code defect.
5. **Next maturity levels**: partially demonstrated criteria, ranked by points for one incremental level divided by estimated effort. First eight displayed; further items are expandable.
6. **Unverified evidence**: separately expandable investigation queue, not part of confirmed defects.
7. **Dimensions and repositories**: breakdowns by axis with observed maturity, evidence coverage and demonstrated floor.
8. **Audit trail**: per-criterion grade, evidence method, detail, links and review errors when present.

The dashboard displays the assessment; it does not accept review judgments or write to other systems. Use the [review workflow](workflows.md#semantic-review) to revise the local ledger and generate a new report. The complete JSON and Markdown outputs are the portable artifacts; do not patch the generated HTML to change a score.
