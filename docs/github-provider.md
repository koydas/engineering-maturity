# GitHub provider

The reference adapter uses an authenticated `gh` CLI and JSON REST responses. No GitHub client library or repository clone is required. The operator must provide a working GitHub CLI session with read access to public repository data and Actions history. Authentication is not configured by this tool.

## Requests

For each profile repository `owner/name`, the collector reads:

| Endpoint | Purpose |
|---|---|
| `GET repos/{owner}/{name}` | Confirm public visibility, default branch, description and browser URL. |
| `GET repos/{owner}/{name}/commits/{branch}` | Pin the source revision and root tree SHA. |
| `GET repos/{owner}/{name}/git/trees/{tree_sha}?recursive=1` | Collect blob paths and the truncated flag. |
| `GET repos/{owner}/{name}/contents/{readme}?ref={sha}` | Read root `README.md` case-insensitively if present in the tree. |
| `GET repos/{owner}/{name}/contents/.github/workflows/{workflow}?ref={sha}` | Read each declared quality workflow definition at the pinned SHA (truncated to 200 000 characters) for static analysis. Never executed. |
| `GET repos/{owner}/{name}/actions/workflows/{workflow}/runs?branch={branch}&per_page=10` | Sample runs for each configured workflow whose file exists. |

Every invocation uses GET, a 45-second subprocess timeout and a bounded workflow page; requests are sequential. The CLI retains only the fields required by the report. It does not retrieve workflow logs, test artifacts, PR history or secret values. Raw `gh` stderr is not retained. A failed repository fetch marks the tree incomplete rather than treating every path as absent; a README, workflow-run or workflow-definition failure is retained separately (`errors["workflow:<file>"]`), and a green run with an uncaptured definition earns no credit.

## Known limits

- A truncated recursive tree does not prove missing paths; matching visible files can still support a positive structural predicate.
- A green run on another commit, branch or unrelated workflow cannot establish the declared quality check at the pinned revision.
- The workflow sample is not a complete history. A missing current-revision run is a gap in observed evidence, not proof that the source is broken; a pending current-revision run or inaccessible endpoint is unknown.
- Repository metadata can change after commit pinning. This version captures metadata and workflows during a sequential observation, not a globally synchronized transaction.
- No provider other than GitHub is implemented. An adapter may be added later without changing the deterministic grading model.

See [operations](operations.md#troubleshooting) and [ADR-0003](adr/0003-public-read-only-github-capture.md).
