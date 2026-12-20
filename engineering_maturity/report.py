"""Markdown and self-contained static HTML reports; repository strings are escaped."""
from __future__ import annotations
from html import escape
from .score import AXES


def fmt(value):
    return "—" if value is None else f"{value:g}%"


def score_text(s):
    return (f"{fmt(s['demonstrated_floor'])} demonstrated floor · {fmt(s['observed_maturity'])} observed · {fmt(s['coverage'])} graded · "
            f"{fmt(s['reviewed_coverage'])} reviewed · {fmt(s['verified_coverage'])} verified or higher")


def comparison_text(axis, delta):
    common = delta["common_graded"]
    return (f"{axis.title()}: observed {fmt(delta['observed_before'])} → {fmt(delta['observed_after'])}; "
            f"graded coverage {fmt(delta['coverage_before'])} → {fmt(delta['coverage_after'])}; "
            f"reviewed {fmt(delta['reviewed_before'])} → {fmt(delta['reviewed_after'])}; "
            f"verified or higher {fmt(delta['verified_before'])} → {fmt(delta['verified_after'])}; "
            f"demonstrated floor {fmt(delta['score_before'])} → {fmt(delta['score_after'])}. "
            f"Common graded criteria ({fmt(common['coverage'])} of weight): "
            f"{fmt(common['before'])} → {fmt(common['after'])}; "
            f"{delta['newly_graded']} newly graded, {delta['newly_unknown']} newly unknown.")


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def markdown_table(rows):
    lines = ["| Repository | Criterion | Level | Next step | Impact (pp) | Effort |", "|---|---|---:|---|---:|---:|"]
    for r in rows:
        level = "?" if r["level"] is None else f"{r['level']}/5"
        action = r["action"] + " " + r["next_action"]
        lines.append("| " + " | ".join(map(cell, [r["repo"], r["label"], level, action, r["impact"], r["next_effort"]])) + " |")
    if not rows:
        lines.append("| — | None | — | — | — | — |")
    return lines


AUDIT_GROUPS = (("findings", "Findings to address"), ("investigations", "Risks to verify"),
                ("improvements", "Improvements"))


def audit_markdown(audit):
    lines = ["## Risk-based audit", "Priorities are consequence-based policy estimates, not score points. P0 critical, P1 high, P2 medium, P3 low. Operator findings are attributed judgments, not independent certification."]
    lines += ["", "; ".join(f"{a.title()}: {status.replace('_', ' ')}" for a, status in audit["axis_status"].items())]
    for key, title in AUDIT_GROUPS:
        lines += ["", f"### {title} ({len(audit[key])})"]
        for entry in audit[key]:
            lines += [f"- **{entry['priority']} · {entry['repo']} · {entry['title']}** ({entry['kind']}, {entry['source']})",
                      f"  - Observation: {entry['observation']}", f"  - Consequence: {entry['impact']}",
                      f"  - Action: {entry['action']}", f"  - Acceptance: {entry['acceptance']}",
                      *[f"  - Evidence: {u}" for u in entry["evidence"]]]
            if not entry["evidence"]:
                lines.extend(f"  - Source to inspect: {u}" for u in entry["reference_urls"])
            if "grade_cap" in entry:
                lines.append(f"  - Grade cap: {entry['grade_cap']}/5 ({entry['reviewer']})")
        if not audit[key]:
            lines.append("- None observed; not proof of absence.")
    if audit["rejected_findings"]:
        lines += ["", "### Rejected findings", *[f"- {r['id']}: {r['reason']}" for r in audit["rejected_findings"]]]
    return lines + [""]


def markdown(report):
    lines = ["# Engineering maturity assessment", f"Captured: {report['captured_at']}",
             "Maturity ladder v3 (stricter predicates than v2): 0 absent, 1 documented, 2 implemented, 3 verified, 4 live validated, 5 sustained.",
             "Observed maturity describes only graded criteria; unknowns are excluded, not assumed to pass. It is not an estimate of actual whole-system maturity.",
             "Evidence coverage describes breadth (graded) and depth (reviewed, verified or higher), not statistical confidence. The demonstrated floor uses the full denominator.", ""]
    if report.get("audit"):
        lines += audit_markdown(report["audit"])
    for axis in AXES:
        s = report["axes"][axis]
        lines += [f"## {axis.title()} — {score_text(s)}", "",
                  f"Verified or higher: {fmt(s['verified_coverage'])} of criterion weight. "
                  f"Demonstrated floor to unknown-only ceiling: {fmt(s['demonstrated_floor'])}–{fmt(s['upper_bound'])}.", "",
                  "### Confirmed evidence gaps", ""]
        lines += markdown_table(report["priorities"][axis])
        lines += ["", "### Next maturity levels (partially demonstrated)", ""]
        lines += markdown_table(report["opportunities"][axis])
        lines += ["", "### Missing evidence (not confirmed defects)", ""]
        lines += markdown_table(report["unknowns"][axis])
    lines += ["", "## Dimension scores", "| Axis | Dimension | Observed | Graded | Reviewed | Verified or higher | Demonstrated floor |", "|---|---|---:|---:|---:|---:|---:|"]
    for axis in AXES:
        lines += [f"| {axis} | {d} | {fmt(v['observed_maturity'])} | {fmt(v['coverage'])} | {fmt(v['reviewed_coverage'])} | {fmt(v['verified_coverage'])} | {fmt(v['demonstrated_floor'])} |" for d,v in report["dimensions"][axis].items()]
    lines += ["", "## Repository scores", "| Repository | System | Signal |", "|---|---|---|"]
    lines += [f"| {name} | {score_text(v['system'])} | {score_text(v['signal'])} |" for name,v in report["repos"].items()]
    if report.get("comparison"):
        comparison = report["comparison"]
        lines += ["", "## Previous assessment", ""]
        lines += [comparison_text(a, d) for a, d in comparison["axes"].items()] if comparison["comparable"] else [comparison["reason"]]
    lines += ["", "## All evidence"]
    for r in report["checks"]:
        level = "unverified" if r["level"] is None else f"{r['level']}/5 {r['level_label']}"
        lines += [f"- **{r['repo']} / {r['label']} — {level} ({r['evidence_method']})**: {r['detail']}", *[f"  - {url}" for url in r["evidence"]]]
        if r.get("review_error"):
            lines.append(f"  - Review: {r['review_error']}")
    return "\n".join(lines) + "\n"


def h(value):
    return escape(str(value), quote=True)


def html_table(rows):
    html = ['<div class="scroll"><table><thead><tr><th>Repository</th><th>Criterion and next step</th><th>Level</th><th>Next-level impact</th><th>Effort</th></tr></thead><tbody>']
    for r in rows:
        level = "?" if r["level"] is None else f"{r['level']}/5 → {r['next_level']}/5"
        html += [f'<tr><td>{h(r["repo"])}</td><td><strong>{h(r["label"])}</strong><p>{h(r["next_action"])}</p><small>{h(r["action"])}<br>{h(r["detail"])}</small></td><td>{level}</td><td>{r["impact"]} pp</td><td>{r["next_effort"]}</td></tr>']
    if not rows:
        html += ['<tr><td colspan="5">None.</td></tr>']
    return html + ['</tbody></table></div>']

def audit_html(audit):
    html = ['<h2>Risk-based audit</h2><p>Priorities are consequence-based policy estimates, not score points. P0 critical · P1 high · P2 medium · P3 low. Operator findings are attributed judgments, not independent certification.</p>']
    html.append("<p><strong>" + h(" · ".join(f"{a.title()}: {status.replace('_', ' ')}" for a, status in audit["axis_status"].items())) + "</strong></p>")
    for key, title in AUDIT_GROUPS:
        html.append(f'<h3>{h(title)} ({len(audit[key])})</h3>')
        if not audit[key]:
            html.append('<p>None observed; not proof of absence.</p>')
        for entry in audit[key]:
            # Keep the evidence and acceptance visible within each expandable finding.
            expanded = ' open' if key == "findings" and entry["priority"] in ("P0", "P1") else ''
            html.append(f'<details{expanded}><summary>{h(entry["priority"])} · {h(entry["repo"])} · {h(entry["title"])}</summary>'
                        f'<small>{h(entry["kind"])} · {h(entry["source"])}</small>'
                        f'<p><strong>Observation:</strong> {h(entry["observation"])}</p>'
                        f'<p><strong>Consequence:</strong> {h(entry["impact"])}</p>'
                        f'<p><strong>Action:</strong> {h(entry["action"])}</p>'
                        f'<p><strong>Acceptance:</strong> {h(entry["acceptance"])}</p>')
            if "grade_cap" in entry:
                html.append(f'<p>Grade cap: {entry["grade_cap"]}/5 · Reviewer: {h(entry["reviewer"])}</p>')
            html += [f'<p><a href="{h(u)}">Evidence: {h(u)}</a></p>' for u in entry["evidence"] if u.startswith("https://github.com/")]
            if not entry["evidence"]:
                html += [f'<p><a href="{h(u)}">Source to inspect: {h(u)}</a></p>' for u in entry["reference_urls"]]
            html.append('</details>')
    if audit["rejected_findings"]:
        html.append('<h3>Rejected findings</h3>')
        html += [f'<p>{h(r["id"])}: {h(r["reason"])}</p>' for r in audit["rejected_findings"]]
    return html


def dashboard(report):
    html = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Engineering maturity</title>',
            '<style>:root{color-scheme:light dark;font-family:system-ui}body{max-width:1120px;margin:32px auto;padding:0 20px}h1{font-size:2rem}h2{margin-top:32px}p{line-height:1.55}section,details{border:1px solid #8885;border-radius:12px;padding:16px;margin:12px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}.metric{font-size:2.4rem;font-weight:700}small{opacity:.8}table{border-collapse:collapse;width:100%;text-align:left}th,td{border-bottom:1px solid #8884;padding:10px;vertical-align:top}td:nth-child(3),td:nth-child(4){font-variant-numeric:tabular-nums}progress{width:100%;accent-color:#269466;height:12px}summary{cursor:pointer;font-weight:bold}.gap{color:#bf7931}.pass{color:#269466}.unknown{color:#888}a{overflow-wrap:anywhere}.scroll{overflow-x:auto}</style>',
            '<h1>Engineering maturity</h1>', f'<p>Snapshot {h(report["captured_at"])}. The demonstrated floor keeps every applicable criterion. Observed maturity describes graded criteria only. Unknowns are not confirmed defects. Evidence coverage measures breadth and depth, not statistical confidence. Levels: 0 absent · 1 documented · 2 implemented · 3 verified · 4 live validated · 5 sustained.</p><div class="grid">']
    for axis in AXES:
        s = report["axes"][axis]
        floor = s["demonstrated_floor"]
        observed = s["observed_maturity"]
        meter = f'<progress aria-label="Demonstrated maturity floor" value="{floor}" max="100"></progress>' if floor is not None else ""
        if observed is None: meter += "<p>No graded criteria.</p>"
        html += [f'<section><h2>{axis.title()}</h2><small>Demonstrated maturity · full profile</small><div class="metric">{fmt(floor)}</div>{meter}<p><strong>Evidence coverage</strong><br>Graded: {fmt(s["coverage"])}<br>Operator-reviewed: {fmt(s["reviewed_coverage"])}<br>Verified or higher: {fmt(s["verified_coverage"])}</p><p><strong>Observed maturity: {fmt(observed)}</strong><br>Unknown-only ceiling: {fmt(s["upper_bound"])} (not a confidence interval)</p></section>']
    html += ['</div>']
    if report.get('audit'):
        html += audit_html(report['audit'])
    comparison = report.get("comparison")
    if comparison:
        html += ['<h2>Change since previous assessment</h2>']
        if not comparison["comparable"]:
            html += [f'<p>{h(comparison["reason"])}</p>']
        else:
            for axis, delta in comparison["axes"].items():
                html += [f'<p>{h(comparison_text(axis, delta))}</p>']
            html += [f'<p>{len(comparison["changes"])} criterion level changes.</p>']
    for axis in AXES:
        html += [f'<h2>{axis.title()} score diagnostics</h2><p>Secondary metric diagnostics ranked by points for the next maturity level divided by effort; use the risk-based audit for remediation priorities.</p>', '<h3>Confirmed evidence gaps</h3>']
        html += html_table(report["priorities"][axis])
        opportunities = report["opportunities"][axis]
        html += ['<h3>Next maturity levels</h3>'] + html_table(opportunities[:8])
        if len(opportunities) > 8:
            html += [f'<details><summary>Other maturity opportunities ({len(opportunities)-8})</summary>'] + html_table(opportunities[8:]) + ['</details>']
        html += [f'<details><summary>Unverified evidence ({len(report["unknowns"][axis])})</summary>'] + html_table(report["unknowns"][axis]) + ['</details>']
    html += ['<h2>Dimension breakdown</h2><div class="scroll"><table><tr><th>Axis</th><th>Dimension</th><th>Observed</th><th>Graded</th><th>Reviewed</th><th>Verified or higher</th><th>Demonstrated floor</th></tr>']
    for axis in AXES:
        html += [f'<tr><td>{h(axis)}</td><td>{h(d)}</td><td>{fmt(v["observed_maturity"])}</td><td>{fmt(v["coverage"])}</td><td>{fmt(v["reviewed_coverage"])}</td><td>{fmt(v["verified_coverage"])}</td><td>{fmt(v["demonstrated_floor"])}</td></tr>' for d,v in report["dimensions"][axis].items()]
    html += ['</table></div>']
    html += ['<h2>Repository breakdown</h2><div class="scroll"><table><tr><th>Repository</th><th>System</th><th>Signal</th></tr>']
    html += [f'<tr><td>{h(n)}</td><td>{h(score_text(v["system"]))}</td><td>{h(score_text(v["signal"]))}</td></tr>' for n,v in report["repos"].items()]
    html += ['</table></div><h2>Audit trail</h2>']
    for r in report["checks"]:
        level = "Unverified" if r["level"] is None else f"{r['level']}/5 {r['level_label']}"
        html += [f'<details><summary><span class="{h(r["status"])}">{h(level)}</span> · {h(r["repo"])} · {h(r["label"])}</summary><p>{h(r["detail"])} ({h(r["evidence_method"])})</p><ul>']
        if r.get("review_error"):
            html += [f'<li>Review: {h(r["review_error"])}</li>']
        # External URLs are generated from public GitHub metadata, not from arbitrary README strings.
        html += [f'<li><a href="{h(url)}">{h(url)}</a></li>' for url in r["evidence"] if url.startswith('https://github.com/')]
        html += ['</ul></details>']
    return "\n".join(html) + "\n</html>\n"
