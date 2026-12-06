#!/usr/bin/env python3
"""extract_rules.py: copy the asha-rules blocks of the core and each trunk into rules/<id>.jsonl (the core is business_logic).

ASHA 0.5 · © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI

The trunk file is the source of truth; rules/ is a generated copy so a Reviewer
(the SPA, CI, or any other tool) can load rules without parsing Markdown.

Usage
  python3 tools/extract_rules.py           # write rules/*.jsonl
  python3 tools/extract_rules.py --check   # exit 1 if rules/ is out of date or a rule line is not valid JSON

Standard library only.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FENCE = re.compile(r'^```asha-rules\n(.*?)^```', re.M | re.S)


def rules_for(path):
    text = path.read_text(encoding='utf-8')
    out = []
    for block in FENCE.findall(text):
        for n, line in enumerate(block.splitlines(), 1):
            if not line.strip():
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                raise SystemExit(f'ERROR {path.name}: asha-rules line {n} is not JSON: {e}')
            out.append(line.strip())
    return '\n'.join(out) + '\n' if out else ''


def main():
    check = '--check' in sys.argv
    stale = []
    (ROOT / 'rules').mkdir(exist_ok=True)
    sources = [(ROOT / 'core' / 'core.md', 'business_logic')] + [(f, f.stem) for f in sorted((ROOT / 'trunks').glob('*.md'))]
    for f, name in sources:
        want = rules_for(f)
        dest = ROOT / 'rules' / f'{name}.jsonl'
        if check:
            if not dest.exists() or dest.read_text(encoding='utf-8') != want:
                stale.append(dest.name)
        elif want:
            dest.write_text(want, encoding='utf-8')
    if check:
        if stale:
            print('rules/ out of date: ' + ', '.join(stale) + '. Run python3 tools/extract_rules.py')
            sys.exit(1)
        print('rules/ matches trunks/.')


if __name__ == '__main__':
    main()
