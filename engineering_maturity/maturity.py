"""Strict maturity rubric. Automatic predicates prove at most what they observe."""
from datetime import date
from urllib.parse import unquote, urlsplit

MODEL = "evidence-ladder-v3"
MAX_LEVEL = 5
LEVELS = ("Absent", "Documented", "Implemented", "Verified", "Live validated", "Sustained")
SYSTEM_NEXT = (
    "Document the requirement and its acceptance/failure criteria.",
    "Link the implementation at the captured revision; review the actual behavior.",
    "Run an independent test of the claimed behavior at this revision and retain results.",
    "Validate a representative real execution; retain context, outcome and limitations.",
    "Retain at least two dated, distinct observations spanning 30 days or more.",
)
SIGNAL_NEXT = (
    "Make the purpose or evidence discoverable.",
    "Make the claim specific and link it to concrete implementation evidence.",
    "Provide an independently checkable outcome or reproduction, not just a link.",
    "Demonstrate a real use case and measurable outcome with its limits.",
    "Show sustained, dated, comparable outcomes spanning at least 30 days.",
)


def auto_level(rule, status):
    if status == "unknown":
        return None
    if status == "gap":
        return 0
    kind = rule["kind"]
    if kind == "ci":
        return 3
    if kind in ("cross_repo", "readme_evidence"):
        return 2
    if kind == "paths":
        return rule.get("artifact_level", 1)
    return 1


def next_action(axis, level):
    if level == MAX_LEVEL:
        return "Maintain evidence and repeat the measurement when the revision changes."
    return (SYSTEM_NEXT if axis == "system" else SIGNAL_NEXT)[level or 0]


def evidence_url(value, repo_urls):
    if not isinstance(value, str):
        return False
    u = urlsplit(value)
    return u.scheme == "https" and u.netloc == "github.com" and any(value.startswith(base + "/") for base in repo_urls)


def validate_review(record, revisions, repo_urls, captured_at=None, paths=None):
    """Require a cumulative, explicit human judgement pinned to every relevant revision."""
    if not isinstance(record, dict) or not revisions or not all(revisions.values()) or record.get("revisions") != revisions:
        return "No current revision-bound review."
    level = record.get("level")
    if type(level) is not int or not 0 <= level <= MAX_LEVEL:
        return "Review must specify an integer level from 0 to 5; binary verdicts are not accepted."
    if not all(isinstance(record.get(k), str) and record[k].strip() for k in ("reviewer", "rationale")):
        return "Review requires reviewer and rationale."
    items = record.get("evidence")
    if not isinstance(items, list) or not items:
        return "Review requires structured evidence."
    for item in items:
        if not isinstance(item, dict) or type(item.get("stage")) is not int or not 0 <= item["stage"] <= level or not evidence_url(item.get("url"), repo_urls) or not isinstance(item.get("detail"), str) or not item["detail"].strip():
            return "Each evidence entry requires a valid stage, repository URL and specific detail."
    required = set(range(1, level + 1)) if level else {0}
    if not required <= {i["stage"] for i in items}:
        return "Evidence must cover every stage claimed, including lower stages."
    if level >= 2:
        pins = {name: f"https://github.com/{name}/blob/{sha}/" for name, sha in revisions.items()}
        def pinned_file(name, pin, url):
            if not url.startswith(pin):
                return False
            # A path that does not exist in the captured tree is not implementation evidence.
            return paths is None or unquote(urlsplit(url).path[len(urlsplit(pin).path):]) in paths.get(name, ())
        if not all(any(i["stage"] == 2 and pinned_file(name, pin, i["url"]) for i in items) for name, pin in pins.items()):
            return "Implementation evidence must link to a captured source file at the pinned revision for each reviewed repository."
    if level >= 4:
        try:
            dated = [date.fromisoformat(i["observed_at"]) for i in items if i["stage"] in (4, 5)]
            if captured_at and any(d > date.fromisoformat(captured_at[:10]) for d in dated):
                return "Execution evidence cannot postdate the snapshot."
        except (KeyError, ValueError, TypeError):
            return "Live and sustained validation require dated observations."
    if level == 5:
        try:
            observations = [(date.fromisoformat(i["observed_at"]), urlsplit(i["url"]).path) for i in items if i["stage"] == 5]
            if len({u for _, u in observations}) < 2 or (max(d for d, _ in observations) - min(d for d, _ in observations)).days < 30:
                return "Sustained maturity requires distinct observations spanning at least 30 days."
        except (KeyError, ValueError, TypeError):
            return "Sustained maturity requires dated observations."
    return None


def review_queue(report, existing):
    """Generate a revision-bound review ledger template without pre-awarding a verdict."""
    queue = {}
    for axis in ("system", "signal"):
        groups = (report["unknowns"][axis], report["priorities"][axis], report["opportunities"][axis])
        for row in (r for group in groups for r in group):
            key = f"{row['repo']}:{row['id']}"
            record = dict(existing[key]) if row["evidence_method"] == "operator_review" else {
                "revisions": row["revisions"], "level": None, "reviewer": "", "rationale": "", "evidence": []}
            queue[key] = {**record, "current_level": row["level"], "next_level": row["next_level"],
                          "criterion": row["label"], "action": row["action"], "next_evidence": row["next_action"],
                          "reference_urls": row["evidence"]}
    # Retain completed reviewed judgements, so reusing the generated ledger cannot erase them.
    for row in report["checks"]:
        key = f"{row['repo']}:{row['id']}"
        if row["evidence_method"] == "operator_review" and key not in queue:
            queue[key] = existing[key]
    return queue
