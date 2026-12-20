"""Structural documentation gates; semantic review remains an operator responsibility."""
from pathlib import Path
import re
import subprocess
import sys
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def prose(path):
    """Ignore fenced examples so placeholder links and commands are not interpreted."""
    lines, fence = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
        elif fence is None:
            lines.append(line)
    return '\n'.join(lines)


def headings(path):
    result = set()
    for title in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", prose(path), flags=re.M):
        # Simple GitHub-style slugs; local docs use unique, plain headings.
        result.add(re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-"))
    return result


class DocumentationTests(unittest.TestCase):
    def test_adr_index_and_metadata(self):
        folder = ROOT / 'docs/adr'
        records = sorted(folder.glob('[0-9][0-9][0-9][0-9]-*.md'))
        index = (folder / 'README.md').read_text()
        self.assertGreaterEqual(len(records), 2)
        numbers = [p.name[:4] for p in records]
        self.assertEqual(numbers, [f'{n:04d}' for n in range(1, len(records)+1)])
        for record in records:
            with self.subTest(adr=record.name):
                body = record.read_text()
                self.assertIn(f'({record.name})', index)
                self.assertRegex(body, rf'^# ADR-{record.name[:4]}:')
                self.assertRegex(body, r'(?m)^- \*\*Date:\*\* \d{4}-\d{2}-\d{2}$')
                self.assertRegex(body, r'(?m)^- \*\*Status:\*\* (Proposed|Accepted|Superseded)')
                for section in ('Context', 'Decision', 'Consequences'):
                    self.assertIn(f'## {section}', body)

    def test_local_markdown_references(self):
        paths = list((ROOT/'docs').rglob('*.md')) + [ROOT/'README.md', ROOT/'AGENTS.md', ROOT/'CLAUDE.md', ROOT/'CHANGELOG.md']
        for path in paths:
            for target in re.findall(r'\]\(([^\s)]+)\)', prose(path)):
                with self.subTest(path=path.relative_to(ROOT), target=target):
                    link = urlsplit(target)
                    if link.scheme or link.netloc:
                        continue
                    resolved = (path.parent / unquote(link.path)).resolve() if link.path else path
                    self.assertTrue(resolved.is_relative_to(ROOT), f'Outside repository: {target}')
                    self.assertTrue(resolved.exists(), f'Broken local link: {target}')
                    if link.fragment and resolved.suffix == '.md':
                        self.assertIn(unquote(link.fragment), headings(resolved))

    def test_documentation_policy_and_portable_skill(self):
        agents=(ROOT/'AGENTS.md').read_text()
        self.assertEqual(agents.count('<!-- ai-dev-tools:documentation-sync:v1 -->'),1)
        self.assertEqual(agents.count('<!-- /ai-dev-tools:documentation-sync -->'),1)
        self.assertIn('`UPDATED` with file paths, `N/A` with a concrete reason, or `BLOCKED`', agents)
        self.assertIn('@AGENTS.md', (ROOT/'CLAUDE.md').read_text().splitlines())
        self.assertEqual((ROOT/'.claude/skills/new-adr/SKILL.md').read_bytes(), (ROOT/'.agents/skills/new-adr/SKILL.md').read_bytes())
        self.assertEqual((ROOT/'.claude/skills/deep-audit/SKILL.md').read_bytes(), (ROOT/'.agents/skills/deep-audit/SKILL.md').read_bytes())

    def test_operations_covers_cli_flags(self):
        cmd = subprocess.run([sys.executable, '-m', 'engineering_maturity', '--help'], cwd=ROOT, check=True, capture_output=True, text=True)
        options = set(re.findall(r'--[a-z][a-z-]*', cmd.stdout))
        guide = (ROOT/'docs/operations.md').read_text()
        for option in options:
            self.assertIn(option, guide)

    def test_docs_index_covers_guides(self):
        index=(ROOT/'docs/README.md').read_text()
        for guide in (ROOT/'docs').glob('*.md'):
            if guide.name!='README.md':
                self.assertIn(f'({guide.name})',index)


if __name__ == '__main__':
    unittest.main()
