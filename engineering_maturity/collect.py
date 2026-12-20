"""Collect public, read-only GitHub evidence via gh; never execute repository code."""
from __future__ import annotations

import base64
import json
import subprocess
from datetime import datetime, timezone
from urllib.parse import quote

class CollectionError(Exception):
    pass


def gh_api(endpoint: str) -> dict:
    try:
        result = subprocess.run(["gh", "api", "--method", "GET", endpoint],
                                capture_output=True, text=True, timeout=45, check=True)
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        # Never retain raw stderr: it may contain local/authentication details.
        raise CollectionError(type(exc).__name__) from exc


def capture_repo(repo: dict, api=gh_api) -> dict:
    name = repo["name"]
    base = f"repos/{name}"
    out = {"name": name, "errors": {}, "tree_complete": False, "paths": [], "ci": {}}
    try:
        meta = api(base)
        if meta.get("private") or meta.get("visibility") != "public":
            raise CollectionError("not a public repository")
        branch = meta["default_branch"]
        commit = api(f"{base}/commits/{quote(branch, safe='')}")
        sha = commit["sha"]
        out.update(sha=sha, branch=branch, description=meta.get("description"), url=meta["html_url"])
        tree_sha = commit["commit"]["tree"]["sha"]
        tree = api(f"{base}/git/trees/{tree_sha}?recursive=1")
        out["paths"] = sorted(x["path"] for x in tree["tree"] if x["type"] == "blob")
        out["tree_complete"] = not tree.get("truncated", True)
    except (CollectionError, KeyError, TypeError) as exc:
        out["errors"]["tree"] = str(exc)
        return out
    readme = next((p for p in out["paths"] if p.lower() == "readme.md"), None)
    if readme:
        try:
            raw = api(f"{base}/contents/{quote(readme, safe='/')}?ref={sha}")
            out["readme"] = {"path": readme, "text": base64.b64decode(raw["content"]).decode()}
        except (CollectionError, KeyError, ValueError, TypeError) as exc:
            out["errors"]["readme"] = type(exc).__name__
    for workflow in repo.get("quality_workflows", []):
        path = f".github/workflows/{workflow}"
        if path not in out["paths"]:
            continue
        try:
            endpoint = f"{base}/actions/workflows/{quote(workflow, safe='')}/runs?branch={quote(branch, safe='')}&per_page=10"
            runs = api(endpoint)["workflow_runs"]
            out["ci"][workflow] = [{k: r.get(k) for k in ("head_sha", "conclusion", "status", "html_url", "created_at", "head_branch")} for r in runs if r.get("head_branch") == branch]
        except (CollectionError, KeyError, TypeError) as exc:
            out["errors"][f"ci:{workflow}"] = type(exc).__name__
        try:
            raw = api(f"{base}/contents/{quote(path, safe='/')}?ref={sha}")
            out.setdefault("workflows", {})[workflow] = base64.b64decode(raw["content"]).decode()[:200_000]
        except (CollectionError, KeyError, ValueError, TypeError) as exc:
            out["errors"][f"workflow:{workflow}"] = type(exc).__name__
    return out


def capture(profile: dict, api=gh_api) -> dict:
    return {"schema_version": 1, "captured_at": datetime.now(timezone.utc).isoformat(),
            "repos": {repo["name"]: capture_repo(repo, api) for repo in profile["repositories"]}}
