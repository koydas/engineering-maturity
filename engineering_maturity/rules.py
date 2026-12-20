"""Small, transparent evidence predicates. Absence of inaccessible evidence is unknown."""
from __future__ import annotations

import fnmatch
import posixpath
import re
from urllib.parse import unquote, urlsplit

from .workflow import analyze


def result(status, detail, evidence=()):
    return {"status": status, "detail": detail, "evidence": list(evidence)}


def file_url(repo, path):
    from urllib.parse import quote
    if not repo.get("sha") or not repo.get("url"):
        return None
    return f"{repo['url']}/blob/{repo['sha']}/{quote(path, safe='/')}"


def artifacts(repo, groups):
    paths = repo.get("paths", [])
    matches = [[p for p in paths if any(fnmatch.fnmatchcase(p, g) for g in alternatives)]
               for alternatives in groups]
    evidence = [file_url(repo, p) for group in matches for p in group[:3]]
    missing = [" | ".join(g) for g, m in zip(groups, matches) if not m]
    if not missing:
        return result("pass", "Required artifacts found; semantics not independently verified.", [e for e in evidence if e])
    complete = repo.get("tree_complete", False)
    return result("gap" if complete else "unknown", "Missing or unobserved: " + "; ".join(missing), [e for e in evidence if e])


def readme_check(repo, kind):
    readme = repo.get("readme")
    if not readme:
        status = "unknown" if not repo.get("tree_complete") or "readme" in repo.get("errors", {}) or any(p.lower() == "readme.md" for p in repo.get("paths", [])) else "gap"
        return result(status, "README not available.")
    content = readme["text"]
    link = file_url(repo, readme["path"])
    if kind == "readme_setup":
        found = bool(re.search(r"(?im)^#{1,4}\s+.*\b(quick start|quickstart|getting started|get started|installation|usage|development|try it|run locally|how it works|playground)\b", content))
        found = found or bool(re.search(r"(?im)^\s*(?:git clone|python -m|pip install|npm (?:ci|install|run)|docker (?:compose|run)|go run)\b", content))
        detail = "Navigation to usage/setup or runnable command marker; instructions are not executed."
    elif kind == "readme_scope":
        words = r"(status|limitations?|assumptions?|non-goals?|not implemented|experimental|prototype|design only|reference implementations?|not a framework)"
        # A heading or a leading label; the word "status" inside prose (HTTP status) is not a scope statement.
        found = bool(re.search(rf"(?im)^(?:#{{1,4}}\s+.*\b{words}\b|\s*[-*]?\s*\**{words}\**\s*:)", content))
        detail = "Scope/limitation heading or label; accuracy is not independently verified."
    elif kind == "readme_evidence":
        paths = set(repo.get("paths", []))
        found_paths = set()
        for target in re.findall(r"\]\(([^\s)]+)\)", content):
            u = urlsplit(target)
            if u.scheme or u.netloc or target.startswith("#"):
                continue
            path = posixpath.normpath(unquote(u.path))
            if path in paths and path != readme["path"]:
                found_paths.add(path)
            elif path not in (".", ".."):
                # A relative directory link is useful when it resolves to its own README.
                candidate = path.rstrip("/") + "/README.md"
                if candidate in paths:
                    found_paths.add(candidate)
        found = len(found_paths) >= 2
        detail = f"{len(found_paths)} distinct README links to existing repository files; target contents are not graded."
        if not found and not repo.get("tree_complete"):
            return result("unknown", detail, [link] if link else [])
    else:
        raise ValueError(f"unknown README rule {kind}")
    return result("pass" if found else "gap", detail, [link] if link else [])


def ci_check(repo, workflows, extra=()):
    paths = set(repo.get("paths", []))
    if not workflows:
        return result("unknown", "No quality workflow declared in the profile.")
    evidence = []
    unknown, gaps, verified = [], [], []
    for workflow in workflows:
        path = f".github/workflows/{workflow}"
        if path not in paths:
            (gaps if repo.get("tree_complete") else unknown).append(f"{workflow}: missing")
            continue
        if workflow not in repo.get("ci", {}):
            unknown.append(f"{workflow}: runs unavailable")
            continue
        runs = repo["ci"][workflow]
        # A green deployment or old run does not prove the pinned source was tested.
        current = [r for r in runs if r.get("head_sha") == repo.get("sha") and r.get("head_branch") == repo.get("branch")]
        completed = sorted((r for r in current if r.get("status") == "completed"), key=lambda r: r.get("created_at") or "", reverse=True)
        if completed:
            latest = completed[0]
            if latest.get("html_url"):
                evidence.append(latest["html_url"])
            if latest.get("conclusion") != "success":
                gaps.append(f"{workflow}: {latest.get('conclusion') or 'unknown conclusion'} at HEAD")
            else:
                text = repo.get("workflows", {}).get(workflow)
                if text is None:
                    unknown.append(f"{workflow}: definition not captured, so a green run does not show that anything was verified (recapture)")
                    continue
                found = analyze(text, extra)
                if found["verification"]:
                    verified.append(f"{workflow}: " + "; ".join(found["verification"][:3]))
                elif found["ignored"]:
                    gaps.append(f"{workflow}: verification present but ignored ({'; '.join(i['command'] + ' — ' + i['reason'] for i in found['ignored'][:3])})")
                else:
                    unknown.append(f"{workflow}: green run but no recognised test/lint/validation command in its run steps (custom script? declare it in verification_patterns)")
        elif current:
            unknown.append(f"{workflow}: HEAD run pending")
        else:
            gaps.append(f"{workflow}: no completed run at pinned HEAD in the sampled history (graded 0: a path-filtered or never-triggered workflow is indistinguishable from an absent one without the run on HEAD)")
    if gaps:
        return result("gap", "; ".join(gaps + unknown), evidence)
    if unknown:
        return result("unknown", "; ".join(unknown), evidence)
    return result("pass", "Latest completed run at pinned HEAD succeeded and each declared workflow runs a recognised verification command (" + " | ".join(verified) + "); what it asserts is not inferred.", evidence)


def evaluate(rule, repo, project):
    kind = rule["kind"]
    if kind == "paths":
        return artifacts(repo, rule["groups"])
    if kind == "ci":
        return ci_check(repo, project.get("quality_workflows", []), project.get("verification_patterns", ()))
    if kind.startswith("readme_"):
        return readme_check(repo, kind)
    if kind == "description":
        if "description" not in repo:
            return result("unknown", "Repository metadata unavailable.")
        return result("pass" if str(repo.get("description") or "").strip() else "gap", "Repository has a description." if repo.get("description") else "Repository description missing.", [repo["url"]])
    raise ValueError(f"unknown rule kind {kind}")
