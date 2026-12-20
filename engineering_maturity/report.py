"""Markdown and self-contained static HTML reports; repository strings are escaped."""
from __future__ import annotations
from html import escape
from .score import AXES


def fmt(value):
    return "—" if value is None else f"{value:g}%"


def score_text(s):
    return f"{fmt(s['score'])} demonstrated · {fmt(s['coverage'])} graded coverage"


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


def markdown(report):
    lines = ["# Engineering maturity assessment", f"Captured: {report['captured_at']}",
             "Maturity ladder v2: 0 absent, 1 documented, 2 implemented, 3 verified, 4 live validated, 5 sustained.",
             "Demonstrated points use the full denominator. Unknowns earn no demonstrated credit; not a confirmed defect or proof of low maturity.", ""]
    for axis in AXES:
        lines += [f"## {axis.title()} — {score_text(report['axes'][axis])}", "", "### Confirmed evidence gaps", ""]
        lines += markdown_table(report["priorities"][axis])
        lines += ["", "### Next maturity levels (partially demonstrated)", ""]
        lines += markdown_table(report["opportunities"][axis])
        lines += ["", "### Missing evidence (not confirmed defects)", ""]
        lines += markdown_table(report["unknowns"][axis])
    lines += ["", "## Dimension scores", "| Axis | Dimension | Demonstrated | Graded coverage |", "|---|---|---:|---:|"]
    for axis in AXES:
        lines += [f"| {axis} | {d} | {fmt(v['score'])} | {fmt(v['coverage'])} |" for d,v in report["dimensions"][axis].items()]
    lines += ["", "## Repository scores", "| Repository | System | Signal |", "|---|---|---|"]
    lines += [f"| {name} | {score_text(v['system'])} | {score_text(v['signal'])} |" for name,v in report["repos"].items()]
    if report.get("comparison"):
        lines += ["", "## Previous assessment", "", str(report["comparison"])]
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

def dashboard(report):
    html = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Engineering maturity</title>',
            '<style>:root{color-scheme:light dark;font-family:system-ui}body{max-width:1120px;margin:32px auto;padding:0 20px}h1{font-size:2rem}h2{margin-top:32px}p{line-height:1.55}section,details{border:1px solid #8885;border-radius:12px;padding:16px;margin:12px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}.metric{font-size:2.4rem;font-weight:700}small{opacity:.8}table{border-collapse:collapse;width:100%;text-align:left}th,td{border-bottom:1px solid #8884;padding:10px;vertical-align:top}td:nth-child(3),td:nth-child(4){font-variant-numeric:tabular-nums}progress{width:100%;accent-color:#269466;height:12px}summary{cursor:pointer;font-weight:bold}.gap{color:#bf7931}.pass{color:#269466}.unknown{color:#888}a{overflow-wrap:anywhere}.scroll{overflow-x:auto}</style>',
            '<h1>Engineering maturity</h1>', f'<p>Snapshot {h(report["captured_at"])}. The maturity score is demonstrated evidence divided by the full possible points. Unknowns are not confirmed defects. Levels: 0 absent · 1 documented · 2 implemented · 3 verified · 4 live validated · 5 sustained.</p><div class="grid">']
    for axis in AXES:
        s = report["axes"][axis]
        html += [f'<section><h2>{axis.title()}</h2><div class="metric">{fmt(s["score"])}</div><progress value="{s["score"] or 0}" max="100"></progress><p>Graded coverage: {fmt(s["coverage"])}<br>Operator-reviewed weight: {fmt(s["reviewed_coverage"])}<br>Graded-only diagnostic: {fmt(s["observed_only"])}<br>Maximum if all currently unknown criteria reached 5/5: {fmt(s["upper_bound"])}</p></section>']
    html += ['</div>']
    comparison = report.get("comparison")
    if comparison:
        html += ['<h2>Change since previous assessment</h2>']
        if not comparison["comparable"]:
            html += [f'<p>{h(comparison["reason"])}</p>']
        else:
            for axis, delta in comparison["axes"].items():
                html += [f'<p>{axis.title()}: {fmt(delta["score_before"])} → {fmt(delta["score_after"])} · coverage {fmt(delta["coverage_before"])} → {fmt(delta["coverage_after"])}</p>']
            html += [f'<p>{len(comparison["changes"])} criterion level changes.</p>']
    for axis in AXES:
        html += [f'<h2>{axis.title()} priorities</h2><p>Ranked by points for the next maturity level divided by estimated effort (1–3), not all remaining points.</p>', '<h3>Confirmed evidence gaps</h3>']
        html += html_table(report["priorities"][axis])
        opportunities = report["opportunities"][axis]
        html += ['<h3>Next maturity levels</h3>'] + html_table(opportunities[:8])
        if len(opportunities) > 8:
            html += [f'<details><summary>Other maturity opportunities ({len(opportunities)-8})</summary>'] + html_table(opportunities[8:]) + ['</details>']
        html += [f'<details><summary>Unverified evidence ({len(report["unknowns"][axis])})</summary>'] + html_table(report["unknowns"][axis]) + ['</details>']
    html += ['<h2>Dimension breakdown</h2><div class="scroll"><table><tr><th>Axis</th><th>Dimension</th><th>Demonstrated</th><th>Graded coverage</th></tr>']
    for axis in AXES:
        html += [f'<tr><td>{h(axis)}</td><td>{h(d)}</td><td>{fmt(v["score"])}</td><td>{fmt(v["coverage"])}</td></tr>' for d,v in report["dimensions"][axis].items()]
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
