"""Static, line-based reading of a captured GitHub Actions workflow definition.

Nothing is executed or fetched here. The reader answers one question: does a green run of this
workflow imply that a test, lint or validation command ran and its failure would have failed
the job? Anything it cannot recognise stays unrecognised (no credit), never assumed to verify."""
from __future__ import annotations

import re

VERIFY = re.compile(
    r"(?i)(?<![\w./-])(?:"
    r"(?:npm|pnpm|yarn)\s+(?:--prefix\s+\S+\s+)?(?:run\s+)?(?:test|lint|typecheck|check|e2e)\b"
    r"|pytest\b|python3?\s+-m\s+(?:unittest|pytest|mypy)\b|node\s+--test\b|dotnet\s+test\b"
    r"|go\s+(?:test|vet)\b|cargo\s+(?:test|clippy)\b|ruff\b|mypy\b|eslint\b|tsc\b|vitest\b|jest\b"
    r"|playwright\s+test\b|kubeconform\b|kubectl\s+kustomize\b|helm\s+lint\b|yamllint\b|shellcheck\b"
    r"|make\s+(?:test|check|lint)\b)")
SWALLOW = re.compile(r"(?:\|\|\s*(?:true|:|exit\s+0|echo\b[^|&;]*)\s*$|;\s*true\s*$|\|\|\s*true\b)")
RUN = re.compile(r"^(\s*)(-\s+)?run:\s*(.*?)\s*$")
MAX_TEXT = 200_000


def indent(line):
    return len(line) - len(line.lstrip(" "))


def meaningful(line):
    return bool(line.strip()) and not line.lstrip().startswith("#")


def step_bounds(lines, i, key_indent, dash):
    start = i
    if not dash:
        for j in range(i - 1, -1, -1):
            if meaningful(lines[j]) and re.match(r"^\s*-\s", lines[j]) and indent(lines[j]) < key_indent:
                start = j
                break
        else:
            return i, i + 1
    base = indent(lines[start])
    end = start + 1
    while end < len(lines) and (not meaningful(lines[end]) or indent(lines[end]) > base):
        end += 1
    return start, end


def commands(lines, i, key_indent, value):
    if value[:1] in ("|", ">"):
        block = []
        for line in lines[i + 1:]:
            if meaningful(line) and indent(line) <= key_indent:
                break
            block.append(line.strip())
        return [c for c in block if c and not c.startswith("#")]
    return [value.strip("\"'")] if value else []


def triggers(lines):
    names, filtered = [], False
    for i, line in enumerate(lines):
        m = re.match(r"^[\"']?on[\"']?:\s*(.*?)\s*$", line)
        if not m:
            continue
        if m.group(1):
            names = [t for t in re.split(r"[\s,\[\]]+", m.group(1)) if t]
            break
        block = []
        for nxt in lines[i + 1:]:
            if meaningful(nxt) and indent(nxt) == 0:
                break
            block.append(nxt)
        tops = [indent(b) for b in block if re.match(r"^\s+[A-Za-z_]+:", b)]
        if tops:
            base = min(tops)
            names = [re.match(r"^\s+([A-Za-z_]+):", b).group(1) for b in block if indent(b) == base and re.match(r"^\s+[A-Za-z_]+:", b)]
        filtered = any(re.match(r"^\s+paths(?:-ignore)?:", b) for b in block)
        break
    return names, filtered


def analyze(text, extra=()):
    """Return recognised verification commands, ignored ones with the reason, and triggers."""
    lines = text[:MAX_TEXT].splitlines()
    verified, ignored = [], []
    for i, line in enumerate(lines):
        m = RUN.match(line)
        if not m or not meaningful(line):
            continue
        key_indent = len(m.group(1)) + (len(m.group(2)) if m.group(2) else 0)
        start, end = step_bounds(lines, i, key_indent, bool(m.group(2)))
        step = lines[start:end]
        step_reason = None
        if any(re.match(r"^\s*(?:-\s+)?continue-on-error:\s*true\b", s) for s in step):
            step_reason = "step has continue-on-error: true"
        elif any(re.match(r"^\s*(?:-\s+)?if:\s*(?:false|\$\{\{\s*false\s*\}\})\s*$", s) for s in step):
            step_reason = "step is disabled with if: false"
        for command in commands(lines, i, key_indent, m.group(3)):
            if not (VERIFY.search(command) or any(p in command for p in extra)):
                continue
            label = command[:120]
            if step_reason:
                ignored.append({"command": label, "reason": step_reason})
            elif SWALLOW.search(command):
                ignored.append({"command": label, "reason": "failure is swallowed (|| true)"})
            else:
                verified.append(label)
    names, filtered = triggers(lines)
    return {"verification": list(dict.fromkeys(verified)), "ignored": ignored, "triggers": names, "path_filtered": filtered}
