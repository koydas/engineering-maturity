# Local dashboard

`index.html` is a standalone, static view of `report.json`, rendered by [`engineering_maturity/report.py`](../engineering_maturity/report.py). It can be opened on the Mac without a local server or network. Evidence links may navigate to public GitHub when clicked. No JS framework, remote assets, database or hosted dashboard is required.

## Reading order

1. **System and Signal**: demonstrated points on the full denominator, graded and operator-reviewed coverage, graded-only diagnostic, and ceiling if currently unknown criteria were fully demonstrated. A low floor with low review depth is not a verdict on actual system maturity.
2. **Comparison**: changes in grade and coverage, or explicit noncomparability after model/profile changes.
3. **Confirmed evidence gaps**: level-zero criteria with an action and priority. A failed verification criterion is not a proven source-code defect.
4. **Next maturity levels**: partially demonstrated criteria, ranked by points for one incremental level divided by estimated effort. First eight displayed; further items are expandable.
5. **Unverified evidence**: separately expandable investigation queue, not part of confirmed defects.
6. **Dimensions and repositories**: breakdowns by axis with demonstrated score and coverage.
7. **Audit trail**: per-criterion grade, evidence method, detail, links and review errors when present.

The dashboard displays the assessment; it does not accept review judgments or write to other systems. Use the [review workflow](workflows.md#semantic-review) to revise the local ledger and generate a new report. The complete JSON and Markdown outputs are the portable artifacts; do not patch the generated HTML to change a score.
