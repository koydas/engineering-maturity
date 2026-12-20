"""Weighted, explainable score with explicit coverage and bounded uncertainty."""
from __future__ import annotations
import hashlib
import json
import re
from .rules import artifacts, evaluate, result
from .maturity import MODEL, MAX_LEVEL, LEVELS, auto_level, next_action, validate_review

AXES = ("system", "signal")


def profile_hash(profile):
    return hashlib.sha256(json.dumps(profile, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def validate_profile(profile):
    if profile.get("schema_version") != 1 or not profile.get("repositories"):
        raise ValueError("Expected schema_version 1 and at least one repository")
    ids = set()
    names = set()
    for project in profile["repositories"]:
        name = project["name"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name) or name in names or any(part in (".", "..") for part in name.split("/")):
            raise ValueError(f"Invalid or duplicate repository: {name}")
        names.add(name)
        if any(not re.fullmatch(r"[A-Za-z0-9_.-]+\.ya?ml", w) for w in project.get("quality_workflows", [])):
            raise ValueError("Invalid quality workflow filename")
        if type(project.get("weight", 1)) is not int or project.get("weight", 1) < 1:
            raise ValueError("Repository weight must be a positive integer")
        for rule in profile.get("rules", []) + project.get("rules", []):
            validate_rule(rule)
            key = (name, rule["id"])
            if key in ids:
                raise ValueError(f"Duplicate rule: {key}")
            ids.add(key)
    for rule in profile.get("cross_repo_rules", []):
        validate_rule(rule)
        if ("ecosystem", rule["id"]) in ids or not rule.get("requires") or not set(rule["requires"]) <= names:
            raise ValueError("Invalid cross-repository rule")
        ids.add(("ecosystem", rule["id"]))


def validate_rule(rule):
    if rule["axis"] not in AXES or type(rule["weight"]) is not int or rule["weight"] <= 0 or rule["effort"] not in (1, 2, 3):
        raise ValueError(f"Invalid axis, weight or effort in {rule['id']}")
    if rule.get("kind") == "paths" and (not rule.get("groups") or not all(rule["groups"])):
        raise ValueError(f"Empty path group in {rule['id']}")
    if "artifact_level" in rule and (rule.get("kind") != "paths" or type(rule["artifact_level"]) is not int or rule["artifact_level"] not in (1, 2)):
        raise ValueError("Artifact evidence is capped at level 2")


def summary(rows):
    possible = sum(r["points"] * MAX_LEVEL for r in rows)
    earned = sum(r["points"] * (r["level"] or 0) for r in rows)
    unknown = sum(r["points"] * MAX_LEVEL for r in rows if r["level"] is None)
    known = possible - unknown
    pct = lambda n, d: round(100 * n / d, 1) if d else None
    reviewed = sum(r["points"] * MAX_LEVEL for r in rows if r.get("evidence_method") == "operator_review")
    return {"score": pct(earned, possible), "observed_only": pct(earned, known),
            "reviewed_coverage": pct(reviewed, possible),
            "coverage": pct(known, possible), "lower_bound": pct(earned, possible),
            "upper_bound": pct(earned + unknown, possible), "earned": earned,
            "possible": possible, "unknown": unknown}


def cross_evaluate(rule, repos):
    parts = [artifacts(repos.get(name, {}), groups) for name, groups in rule["requires"].items()]
    statuses = {p["status"] for p in parts}
    status = "gap" if "gap" in statuses else "unknown" if "unknown" in statuses else "pass"
    return result(status, "; ".join(f"{name}: {p['detail']}" for name, p in zip(rule["requires"], parts)),
                  [url for p in parts for url in p["evidence"]])


def row_for(name, rule, weight, outcome, revisions, repo_urls, record=None, captured_at=None):
    level = auto_level(rule, outcome["status"])
    method = "automatic" if level is not None else "unverified"
    review_error = None
    if record is not None or rule["kind"] == "review":
        review_error = validate_review(record, revisions, repo_urls, captured_at)
        if review_error is None and outcome["status"] == "gap" and record["level"] > 0:
            review_error = "A positive review cannot override a confirmed predicate failure at this revision."
        if review_error is None:
            level = record["level"]
            method = "operator_review"
            outcome = result("gap" if level == 0 else "pass", "Operator judgement: " + record["rationale"],
                             list(dict.fromkeys(outcome["evidence"] + [i["url"] for i in record["evidence"]])))
        elif rule["kind"] == "review":
            outcome = result("unknown", review_error + " " + rule["action"])
    next_level = min(MAX_LEVEL, (level or 0) + 1)
    next_effort = max(rule["effort"], 3 if next_level >= 4 else 2 if next_level == 3 else 1)
    return {"repo": name, "id": rule["id"], "axis": rule["axis"], "dimension": rule.get("dimension", rule["axis"]),
            "label": rule["label"], "effort": rule["effort"], "action": rule["action"],
            "points": weight * rule["weight"], **outcome, "level": level,
            "level_label": LEVELS[level] if level is not None else "Unverified",
            "evidence_method": method, "review_error": review_error, "revisions": revisions,
            "next_level": next_level, "next_effort": next_effort, "next_action": next_action(rule["axis"], level)}


def score(profile, snapshot):
    validate_profile(profile)
    if snapshot.get("schema_version") != 1:
        raise ValueError("Unsupported snapshot schema")
    repos = snapshot["repos"]
    reviews = snapshot.get("reviews", {})
    rows = []
    for project in profile["repositories"]:
        name = project["name"]
        for rule in profile.get("rules", []) + project.get("rules", []):
            if rule.get("roles") and project.get("role") not in rule["roles"]:
                continue
            repo = repos.get(name, {})
            outcome = result("unknown", "Operator review required.") if rule["kind"] == "review" else evaluate(rule, repo, project)
            rows.append(row_for(name, rule, project.get("weight", 1), outcome, {name: repo.get("sha")},
                                [repo["url"]] if repo.get("url") else [], reviews.get(f"{name}:{rule['id']}"), snapshot["captured_at"]))
    for rule in profile.get("cross_repo_rules", []):
        sources = {n: repos.get(n, {}) for n in rule["requires"]}
        rows.append(row_for("ecosystem", {**rule, "kind": "cross_repo"}, 1, cross_evaluate(rule, repos),
                            {n: r.get("sha") for n, r in sources.items()}, [r["url"] for r in sources.values() if r.get("url")],
                            reviews.get(f"ecosystem:{rule['id']}"), snapshot["captured_at"]))
    axes = {axis: summary([r for r in rows if r["axis"] == axis]) for axis in AXES}
    for r in rows:
        total = axes[r["axis"]]["possible"]
        # One level at a time (no assumption that the full gap is achievable in one task).
        r["impact"] = round(100 * r["points"] / total, 2) if total and r["level"] != MAX_LEVEL else 0
        r["remaining_impact"] = round(100 * r["points"] * (MAX_LEVEL - (r["level"] or 0)) / total, 2) if total else 0
        r["priority"] = round(r["impact"] / r["next_effort"], 3)
    def rank(predicate, axis):
        return sorted((r for r in rows if r["axis"] == axis and predicate(r)), key=lambda r: (-r["priority"], -r["impact"], r["repo"], r["id"]))
    return {"schema_version": 2, "scoring_model": MODEL, "captured_at": snapshot["captured_at"], "profile_hash": profile_hash(profile),
            "axes": axes, "dimensions": {a: {d: summary([r for r in rows if r["axis"] == a and r["dimension"] == d]) for d in sorted({r["dimension"] for r in rows if r["axis"] == a})} for a in AXES}, "repos": {n: {a: summary([r for r in rows if r["repo"] == n and r["axis"] == a]) for a in AXES} for n in [p["name"] for p in profile["repositories"]] + ["ecosystem"]},
            "priorities": {a: rank(lambda r: r["level"] == 0, a) for a in AXES},
            "opportunities": {a: rank(lambda r: r["level"] is not None and 0 < r["level"] < MAX_LEVEL, a) for a in AXES},
            "unknowns": {a: rank(lambda r: r["level"] is None, a) for a in AXES}, "checks": rows,
            "revisions": {n: r.get("sha") for n, r in repos.items()}}


def compare(current, previous):
    if current.get("scoring_model") != MODEL or previous.get("scoring_model") != MODEL:
        return {"comparable": False, "reason": "Scoring model changed; binary and maturity-ladder scores are not comparable."}
    if current["profile_hash"] != previous["profile_hash"]:
        return {"comparable": False, "reason": "Profile changed; score deltas are not comparable."}
    old = {(r["repo"], r["id"]): r["level"] for r in previous["checks"]}
    changes = [{"repo": r["repo"], "id": r["id"], "before": old.get((r["repo"], r["id"])), "after": r["level"]}
               for r in current["checks"] if old.get((r["repo"], r["id"])) != r["level"]]
    return {"comparable": True, "changes": changes,
            "axes": {a: {"score_before": previous["axes"][a]["score"], "score_after": current["axes"][a]["score"],
                         "coverage_before": previous["axes"][a]["coverage"], "coverage_after": current["axes"][a]["coverage"]} for a in AXES}}
