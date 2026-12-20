"""Weighted, explainable score with explicit coverage and bounded uncertainty."""
from __future__ import annotations
import hashlib
import json
import re
from .rules import artifacts, evaluate, result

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


def summary(rows):
    possible = sum(r["points"] for r in rows)
    earned = sum(r["points"] for r in rows if r["status"] == "pass")
    unknown = sum(r["points"] for r in rows if r["status"] == "unknown")
    known = possible - unknown
    pct = lambda n, d: round(100 * n / d, 1) if d else None
    return {"score": pct(earned, known), "coverage": pct(known, possible),
            "lower_bound": pct(earned, possible), "upper_bound": pct(earned + unknown, possible),
            "earned": earned, "possible": possible, "unknown": unknown}


def cross_evaluate(rule, repos):
    parts = [artifacts(repos.get(name, {}), groups) for name, groups in rule["requires"].items()]
    statuses = {p["status"] for p in parts}
    status = "gap" if "gap" in statuses else "unknown" if "unknown" in statuses else "pass"
    return result(status, "; ".join(f"{name}: {p['detail']}" for name, p in zip(rule["requires"], parts)),
                  [url for p in parts for url in p["evidence"]])


def review_outcome(rule, repo, record):
    """Operator judgement is keyed to a pinned revision, never inferred from filenames."""
    if not repo.get("sha") or not isinstance(record, dict) or record.get("revision") != repo["sha"]:
        return result("unknown", "No operator-reviewed evidence at this revision. " + rule["action"])
    if record.get("status") not in ("pass", "gap") or not str(record.get("reviewer", "")).strip() or not str(record.get("rationale", "")).strip():
        return result("unknown", "Review record is incomplete; include verdict, reviewer and rationale.")
    evidence = record.get("evidence", [])
    # Only link public GitHub URLs; a review is a documented assertion, not an independent attestation.
    prefix = repo.get("url", "") + "/"
    if not isinstance(evidence, list) or not evidence or not all(isinstance(url, str) and url.startswith(prefix) and prefix.startswith("https://github.com/") for url in evidence):
        return result("unknown", "Review requires at least one evidence URL in the reviewed repository.")
    return result(record["status"], "Operator review (" + record["reviewer"] + "): " + record["rationale"], evidence)


def row_for(name, rule, weight, outcome):
    return {"repo": name, "id": rule["id"], "axis": rule["axis"], "dimension": rule.get("dimension", rule["axis"]),
            "label": rule["label"], "effort": rule["effort"], "action": rule["action"],
            "points": weight * rule["weight"], **outcome}


def score(profile, snapshot):
    validate_profile(profile)
    if snapshot.get("schema_version") != 1:
        raise ValueError("Unsupported snapshot schema")
    repos = snapshot["repos"]
    rows = []
    for project in profile["repositories"]:
        name = project["name"]
        for rule in profile.get("rules", []) + project.get("rules", []):
            if rule.get("roles") and project.get("role") not in rule["roles"]:
                continue
            repo = repos.get(name, {})
            if rule["kind"] == "review":
                outcome = review_outcome(rule, repo, snapshot.get("reviews", {}).get(f"{name}:{rule['id']}"))
            else:
                outcome = evaluate(rule, repo, project)
            rows.append(row_for(name, rule, project.get("weight", 1), outcome))
    for rule in profile.get("cross_repo_rules", []):
        rows.append(row_for("ecosystem", rule, 1, cross_evaluate(rule, repos)))
    axes = {axis: summary([r for r in rows if r["axis"] == axis]) for axis in AXES}
    for r in rows:
        total = axes[r["axis"]]["possible"]
        r["impact"] = round(100 * r["points"] / total, 2) if total else 0
        r["priority"] = round(r["impact"] / r["effort"], 3)
    rank = lambda status, axis: sorted((r for r in rows if r["status"] == status and r["axis"] == axis), key=lambda r: (-r["priority"], -r["impact"], r["repo"], r["id"]))
    return {"schema_version": 1, "captured_at": snapshot["captured_at"], "profile_hash": profile_hash(profile),
            "axes": axes, "repos": {n: {a: summary([r for r in rows if r["repo"] == n and r["axis"] == a]) for a in AXES} for n in [p["name"] for p in profile["repositories"]] + ["ecosystem"]},
            "priorities": {a: rank("gap", a) for a in AXES}, "unknowns": {a: rank("unknown", a) for a in AXES}, "checks": rows,
            "revisions": {n: r.get("sha") for n, r in repos.items()}}


def compare(current, previous):
    if current["profile_hash"] != previous["profile_hash"]:
        return {"comparable": False, "reason": "Profile changed; score deltas are not comparable."}
    old = {(r["repo"], r["id"]): r["status"] for r in previous["checks"]}
    changes = [{"repo": r["repo"], "id": r["id"], "before": old.get((r["repo"], r["id"])), "after": r["status"]}
               for r in current["checks"] if old.get((r["repo"], r["id"])) != r["status"]]
    return {"comparable": True, "changes": changes,
            "axes": {a: {"score_before": previous["axes"][a]["score"], "score_after": current["axes"][a]["score"],
                         "coverage_before": previous["axes"][a]["coverage"], "coverage_after": current["axes"][a]["coverage"]} for a in AXES}}
