#!/usr/bin/env python3
"""builds.py: keep rules/builds.json, the list of published ASHA builds the Reviewer checks records against (rule VB-01).

ASHA 0.5 · © 2026 Srinivasa M. Kasturi — CC BY 4.0 (text) · Apache-2.0 (code) — linkedin.com/in/skasturi · Excavated with AI

Usage
  python3 tools/builds.py --add             add (or refresh) the build stamped in ASHA_intent.md
  python3 tools/builds.py --check           exit 1 if ASHA_intent.md's build is missing from builds.json or differs from it
  python3 tools/builds.py --from-git REF    add the build stamped in ASHA_intent.md at a git commit (for past builds)

Standard library only. Reads the template's front matter: asha_version, asha_build, trunk_pins.
"""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEST = ROOT / 'rules' / 'builds.json'


def read_build(text):
    ver = re.search(r'^asha_version:\s*(\S+)', text, re.M).group(1)
    build = re.search(r'^asha_build:\s*(\S+)', text, re.M).group(1)
    pins = {}
    block = re.search(r'^trunk_pins:\n((?:  \S.*\n)+)', text, re.M).group(1)
    for line in block.splitlines():
        k, rest = line.strip().split(':', 1)
        v, _, h = rest.strip().partition(' sha256:')
        pins[k] = {'version': v, 'sha256': h}
    return build, {'asha_version': ver, 'trunks': pins}


def load():
    return json.loads(DEST.read_text(encoding='utf-8')) if DEST.exists() else {}


def save(d):
    DEST.write_text(json.dumps(dict(sorted(d.items())), indent=2) + '\n', encoding='utf-8')


def main():
    a = sys.argv[1:]
    builds = load()
    if '--from-git' in a:
        ref = a[a.index('--from-git') + 1]
        text = subprocess.run(['git', 'show', f'{ref}:ASHA_intent.md'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        b, entry = read_build(text); builds[b] = entry; save(builds); print(f'added build {b} from {ref}')
    elif '--add' in a:
        b, entry = read_build((ROOT / 'ASHA_intent.md').read_text(encoding='utf-8')); builds[b] = entry; save(builds); print(f'added build {b}')
    elif '--check' in a:
        b, entry = read_build((ROOT / 'ASHA_intent.md').read_text(encoding='utf-8'))
        if builds.get(b) != entry:
            print(f'rules/builds.json does not match build {b} in ASHA_intent.md. Run python3 tools/builds.py --add'); sys.exit(1)
        print(f'rules/builds.json matches build {b}.')
    else:
        print(__doc__); sys.exit(2)


if __name__ == '__main__':
    main()
