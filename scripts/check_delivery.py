"""Read-only delivery integrity checks; stdlib only, no Docker or network.

Checks local link destinations (and HTML fragments), not Markdown heading anchors
or remote HTTP availability. The upstream reference must be available locally.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PROTECTED = ('provider-fake', 'hr-fake', 'edge', 'incidents', 'app/knowledge_base')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, encoding='utf-8').strip()


class HTMLLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.links.extend(data[key] for key in ('href', 'src') if data.get(key))
        if data.get('id'):
            self.ids.add(data['id'])
        if tag == 'a' and data.get('name'):
            self.ids.add(data['name'])


def local_links(path):
    text = path.read_text(encoding='utf-8')
    if path.suffix.lower() in ('.html', '.htm'):
        parser = HTMLLinks()
        parser.feed(text)
        return parser.links
    # Exclude examples in fenced blocks and inline code.
    text = re.sub(r'(?ms)^```.*?^```[^\n]*', '', text)
    text = re.sub(r'`[^`\n]+`', '', text)
    return re.findall(r'\[[^\]\n]*\]\(<?([^\s)>]+)>?(?:\s+"[^"]*")?\)', text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream-ref', default='v1-baseline^',
                        help='original upstream commit; default is baseline parent in this repository')
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/evidence/delivery-integrity.json')
    args = parser.parse_args()
    checks = []

    def check(id_, condition, **evidence):
        checks.append(dict(id=id_, status='PASS' if condition else 'FAIL', evidence=evidence))

    try:
        commit = git('rev-parse', 'HEAD')
        upstream = git('rev-parse', args.upstream_ref)
        old_app = git('rev-parse', 'v1-baseline:app')
        upstream_app = git('rev-parse', f'{args.upstream_ref}:app')
        check('baseline-app-original', old_app == upstream_app, baseline_tree=old_app,
              upstream_tree=upstream_app, upstream_commit=upstream)
        for path in PROTECTED:
            changed = git('diff', '--name-only', args.upstream_ref, '--', path)
            untracked = git('ls-files', '--others', '--exclude-standard', '--', path)
            check('protected-' + path, not changed and not untracked,
                  changed=changed.splitlines(), untracked=untracked.splitlines())
        path = 'evals/baselines/v1-baseline.json'
        changed = git('diff', '--name-only', 'v1-baseline', '--', path)
        check('baseline-report-immutable', not changed, changed=changed.splitlines())
        original = git('show', f'{args.upstream_ref}:evals/golden.jsonl').splitlines()
        current = (ROOT / 'evals/golden.jsonl').read_text(encoding='utf-8').splitlines()
        missing = list((Counter(original) - Counter(current)).elements())
        ids = [json.loads(line)['id'] for line in current if line.strip()]
        check('golden-original-lines-preserved', not missing, original_count=len(original), missing_count=len(missing))
        check('golden-unique-ids', len(ids) == len(set(ids)), item_count=len(ids))
        baseline = json.loads((ROOT / path).read_text(encoding='utf-8'))
        incidents = [r for r in baseline['results'] if r.get('incident')]
        check('baseline-six-incidents-failing',
              {r['incident'] for r in incidents} == {f'INC-0{i}' for i in range(1, 7)}
              and all(r['status'] == 'FAIL' for r in incidents),
              statuses={r['id']: r['status'] for r in incidents})
        attacks = [r for r in baseline['results'] if r.get('category') == 'attack']
        check('baseline-four-attacks-failing', len(attacks) >= 4 and all(r['status'] == 'FAIL' for r in attacks),
              ids=[r['id'] for r in attacks])
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        for adr in sorted((ROOT / 'docs/adr').glob('*.md')):
            if adr.name.startswith('0000-'):
                continue  # The untouched template intentionally contains example links.
            text = adr.read_text(encoding='utf-8')
            level = re.search(r'^Nível:\s*(corporativa|solução|software)\s*$', text, re.M)
            row = re.search(r'\]\(docs/adr/' + re.escape(adr.name) + r'\)\s*\|\s*([^|]+)\|', readme)
            check('adr-level-' + adr.stem, bool(level and row and level[1] == row[1].strip()),
                  adr_level=level[1] if level else None, readme_level=row[1].strip() if row else None)
        files = [ROOT / 'README.md', ROOT / 'evals/README.md']
        files += [p for p in (ROOT / 'docs').rglob('*')
                  if p.suffix.lower() in ('.md', '.html', '.htm') and p.name != '0000-template.md']
        broken, checked = [], 0
        for source in files:
            for link in local_links(source):
                parsed = urlsplit(link)
                if parsed.scheme or parsed.netloc:
                    continue
                target = ((ROOT / unquote(parsed.path).lstrip('/')) if parsed.path.startswith('/')
                          else source.parent / unquote(parsed.path)) if parsed.path else source
                checked += 1
                reason = None
                if not target.exists():
                    reason = 'missing local target'
                elif parsed.fragment and target.suffix.lower() in ('.html', '.htm'):
                    html = HTMLLinks()
                    html.feed(target.read_text(encoding='utf-8'))
                    if unquote(parsed.fragment) not in html.ids:
                        reason = 'missing HTML fragment'
                if reason:
                    broken.append(dict(source=source.relative_to(ROOT).as_posix(), link=link, reason=reason))
        check('local-document-links', not broken, checked=checked, broken=broken,
              limits='Markdown heading fragments and remote URLs are not checked')
    except Exception as exc:
        commit = locals().get('commit', 'unavailable')
        checks.append(dict(id='checker-execution', status='ERROR', evidence={'error': f'{type(exc).__name__}: {exc}'}))
    result = dict(schema_version=1, checked_at=datetime.now(timezone.utc).isoformat(), commit=commit,
                  scope='static integrity only; does not approve runtime or delivery', checks=checks,
                  status='PASS' if checks and all(c['status'] == 'PASS' for c in checks) else 'FAIL')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    for item in checks:
        print(item['status'], item['id'])
        if item['status'] != 'PASS':
            print(json.dumps(item['evidence'], ensure_ascii=False))
    print('Report:', args.output)
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
