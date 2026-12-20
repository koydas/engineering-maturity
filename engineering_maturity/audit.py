"""Decision backlog distinct from score: findings, verification and improvements."""
from urllib.parse import unquote, urlsplit

from .workflow import analyze

PRIORITY = ("P0", "P1", "P2", "P3")
HIGH_RISK = {"architecture", "automation", "reliability", "execution", "coherence"}


def item(row, kind, priority, observation, impact, action, acceptance, evidence=None, **extra):
    references = [f"https://github.com/{name}/tree/{sha}" for name, sha in row["revisions"].items() if sha]
    return {"criterion": f"{row['repo']}:{row['id']}", "repo": row["repo"], "axis": row["axis"],
            "title": row["label"], "kind": kind, "priority": priority,
            "observation": observation, "impact": impact, "action": action,
            "acceptance": acceptance, "evidence": row["evidence"] if evidence is None else evidence,
            "revisions": row["revisions"], "reference_urls": references, "source": "automatic", **extra}


def pinned_tree(name, repo):
    return [f"https://github.com/{name}/tree/{repo['sha']}"] if repo.get("sha") else []


def ci_items(row, repo, workflows, extra=()):
    """Differentiate observed failed verification from absence of qualifying evidence."""
    outputs = []
    for workflow in workflows:
        path = ".github/workflows/" + workflow
        evidence = pinned_tree(row["repo"], repo)
        runs = [r for r in repo.get("ci", {}).get(workflow, [])
                if r.get("head_sha") == repo.get("sha") and r.get("head_branch") == repo.get("branch")]
        completed = sorted((r for r in runs if r.get("status") == "completed"),
                           key=lambda r: r.get("created_at") or "", reverse=True)
        if path not in repo.get("paths", []) and repo.get("tree_complete"):
            alternatives = [p for p in repo["paths"] if p.startswith(".github/workflows/")]
            if alternatives:
                outputs.append(item(row, "verification", "P1", f"Declared {path} does not exist. Other workflows: {', '.join(alternatives)}.",
                                    "Audit policy may be stale; the intended quality gate is not established.",
                                    "Inspect existing workflows; map the profile to an actual test gate or implement the missing gate.",
                                    "Profile references the intended workflow; its real validation succeeds at the next pinned HEAD.", evidence))
            else:
                outputs.append(item(row, "control_gap", "P1", f"No GitHub Actions workflow files at the pinned tree; profile requires {workflow}.",
                                    "No declared GitHub Actions quality gate can catch regressions on PRs before merging.",
                                    "Add a workflow that installs pinned runtime/dependencies and executes the existing real test suite on PRs and default-branch pushes.",
                                    "A deliberately failing test fails the PR check; the corrected test passes. Retain the run at pinned HEAD.", evidence))
        elif completed and completed[0].get("conclusion") in {"failure", "timed_out", "startup_failure"}:
            run = completed[0]
            outputs.append(item(row, "verification_failure", "P1", f"{workflow}: {run['conclusion']} at pinned HEAD.",
                                "The configured quality gate is not green; the underlying code or infrastructure cause is not yet established.",
                                "Inspect the failed job logs; isolate the failing assertion or infrastructure cause and correct it.",
                                "Reproduce the failure, retain the diagnosis and a successful rerun at the corrected revision.",
                                [run["html_url"]] if run.get("html_url") else evidence))
        elif completed and completed[0].get("conclusion") == "success" and repo.get("workflows", {}).get(workflow) is not None \
                and (lambda a: not a["verification"] and a["ignored"])(analyze(repo["workflows"][workflow], extra)):
            ignored = analyze(repo["workflows"][workflow], extra)["ignored"]
            outputs.append(item(row, "control_gap", "P1", f"{workflow} is green at pinned HEAD but its verification does not gate the job: " + "; ".join(f"`{i['command']}` ({i['reason']})" for i in ignored[:3]) + ".",
                                "A failing test or lint cannot fail this workflow, so its green result says nothing about the code.",
                                "Remove the failure-swallowing construct so the command's exit status fails the job.",
                                "Introduce a failing test on a branch: the workflow fails. Retain that run and the green run after reverting.", evidence))
        elif not completed and not runs:
            analysis = analyze(repo["workflows"][workflow], extra) if workflow in repo.get("workflows", {}) else None
            triggers = set(analysis["triggers"]) if analysis else set()
            hint = ("" if not analysis else
                    " The captured definition has no push trigger (" + ", ".join(analysis["triggers"]) + "): it can gate pull requests, but no run exists on the default-branch HEAD by design, so the pinned revision stays unverified." if triggers and "push" not in triggers
                    else " The captured definition has path filters on its triggers (" + ", ".join(analysis["triggers"]) + "), which is a likely cause." if analysis["path_filtered"] else "")
            outputs.append(item(row, "verification", "P1", f"{workflow}: no run at pinned HEAD among the 10 sampled default-branch runs; graded 0 (no credit, lowers observed maturity). Causes not distinguished: path-filtered trigger, workflow never run on this commit, or HEAD outside the sample." + hint,
                                "No gate result exists for the current revision; a regression merged at HEAD would not have been caught by this workflow.",
                                "Check the workflow's trigger filters and run history. If the gate is path-filtered, run it on HEAD (workflow_dispatch) or add an unfiltered quality job; do not mark this satisfied from an older run.",
                                "A completed run of the declared workflow exists at the pinned HEAD and succeeded, or its failure is recorded.", evidence))
        elif not completed or completed[0].get("conclusion") != "success":
            outputs.append(item(row, "verification", "P1", f"{workflow}: no qualifying successful completed run observed at pinned HEAD.",
                                "Current revision quality is unverified; not evidence of a source-code failure.",
                                "Inspect workflow configuration, run availability, branch filters and pending jobs; run the real validation if needed.",
                                "Retain completed validation results tied to the captured revision, or record the actual failure.", evidence))
    return outputs


def criterion_item(row):
    """Unverified high-consequence behavior comes before low-impact documentation polish."""
    axis, level = row["axis"], row["level"]
    risk = axis == "system" and row["dimension"] in HIGH_RISK
    priority = "P1" if risk else ("P2" if axis == "system" or row["dimension"] == "credibility" else "P3")
    observation = row["detail"]
    if level == 0:
        kind = "signal_gap" if axis == "signal" else "evidence_gap"
        return item(row, kind, priority, "Required criterion unmet: " + observation,
                    "Declared criterion is unmet; a software defect is not established by an artifact or review grade alone.",
                    row["action"], "Demonstrate the criterion with concrete revision-bound evidence; verify the behavior, not only a filename.")
    if level is None or (axis == "system" and level < 3):
        return item(row, "verification", priority, observation,
                    "The required behavior or guarantee is not verified at this revision.",
                    row["action"] + " Inspect the implementation and exercise a representative failure case before proposing a fix.",
                    "Record the expected invariant, actual observed result, exact revision and supporting source/test/run; if it fails, record a finding with a regression check.")
    if level < 5:
        return item(row, "improvement", "P2" if risk else "P3", observation,
                    "Evidence supports a partial maturity level; this is an improvement opportunity, not a proven defect.",
                    row["action"] + " " + row["next_action"],
                    "Retain specific evidence for the next level, including measurable outcome and limitations where applicable.")
    return None


def valid_pins(urls, revisions, repos):
    """Require an actually captured path at every involved immutable commit."""
    for name, sha in revisions.items():
        prefix = f"/{name}/blob/{sha}/"
        paths = set(repos.get(name, {}).get("paths", []))
        if not sha or not any(u.scheme == "https" and u.netloc == "github.com" and
                              u.path.startswith(prefix) and unquote(u.path[len(prefix):]) in paths
                              for u in urls):
            return False
    return bool(revisions)


def operator_items(records, rows, repos):
    """Validate provenance and actionable structure, not the truth of a human verdict."""
    accepted, rejected, seen = [], [], set()
    if not isinstance(records, list):
        return [], [{"id": "ledger", "reason": "Expected a list of findings."}]
    required = ("id", "criterion", "title", "reviewer", "observation", "impact", "action", "acceptance")
    for record in records:
        name = record.get("id", "") if isinstance(record, dict) else ""
        if not isinstance(record, dict) or not all(isinstance(record.get(k), str) and record[k].strip() for k in required):
            rejected.append({"id": name, "reason": "Missing required finding fields."})
            continue
        row = rows.get(record["criterion"])
        urls = record.get("evidence")
        if (name in seen or not row or record.get("revisions") != row["revisions"] or
            record.get("kind") not in ("defect", "risk", "improvement") or record.get("priority") not in PRIORITY or
            (record.get("kind") == "defect" and (type(record.get("grade_cap")) is not int or not 0 <= record["grade_cap"] <= 4)) or
            (record.get("kind") != "defect" and "grade_cap" in record) or
            not isinstance(urls, list) or not urls or not all(isinstance(u, str) and u.startswith("https://github.com/") for u in urls) or
            not valid_pins([urlsplit(u) for u in urls], row["revisions"], repos)):
            rejected.append({"id": name, "reason": "Duplicate, invalid or stale finding: check criterion, priority, kind, revision map and captured source links."})
            continue
        seen.add(name)
        accepted.append({**item(row, {"defect": "reviewed_defect", "risk": "verification", "improvement": "improvement"}[record["kind"]],
                                record["priority"], record["observation"], record["impact"], record["action"],
                                record["acceptance"], urls),
                         "id": name, "title": record["title"], "reviewer": record["reviewer"], "source": "operator_review",
                         **({"grade_cap": record["grade_cap"]} if record["kind"] == "defect" else {})})
    return accepted, rejected


def reviewed_findings(snapshot, rows):
    return operator_items(snapshot.get("findings", []),
                          {f"{r['repo']}:{r['id']}": r for r in rows}, snapshot["repos"])


def build_audit(profile, snapshot, rows, reviewed, rejected):
    projects = {p["name"]: p for p in profile["repositories"]}
    items = []
    for row in rows:
        if row["rule_kind"] == "ci" and row["repo"] in projects:
            details = ci_items(row, snapshot["repos"].get(row["repo"], {}), projects[row["repo"]].get("quality_workflows", []), projects[row["repo"]].get("verification_patterns", ()))
            if details:
                items.extend(details)
                continue
        proposal = criterion_item(row)
        if proposal and not (row.get("audit_grade_cap") == 0 and proposal["kind"] in ("evidence_gap", "signal_gap")):
            items.append(proposal)
    items.extend(reviewed)
    # Cross-system and runtime exposure outrank knowledge-only work at equal severity.
    role_rank = {"runtime": 1, "infrastructure": 1, "benchmark": 2, "template": 2, "knowledge": 3}
    specific = {f"{p['name']}:{rule['id']}" for p in projects.values() for rule in p.get("rules", [])}
    def rank(i):
        scope = 0 if i["repo"] == "ecosystem" else role_rank.get(projects.get(i["repo"], {}).get("role"), 2)
        return (PRIORITY.index(i["priority"]), i["axis"] != "system", scope,
                i["criterion"] not in specific, i["repo"], i["criterion"], i["observation"])
    groups = {"findings": [], "investigations": [], "improvements": []}
    for entry in sorted(items, key=rank):
        group = "investigations" if entry["kind"] == "verification" else "improvements" if entry["kind"] == "improvement" else "findings"
        groups[group].append(entry)
    def status(axis):
        high = lambda i: i["axis"] == axis and i["priority"] in ("P0", "P1")
        if any(high(i) for i in groups["findings"]):
            return "action_required"
        if any(high(i) for i in groups["investigations"]):
            return "verification_required"
        return "no_high_priority_finding_observed"
    return {"model": "risk-backlog-v1", **groups, "axis_status": {a: status(a) for a in ("system", "signal")},
            "rejected_findings": rejected}
