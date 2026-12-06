#!/usr/bin/env python3
"""compose.py: compose, split, verify and repin ASHA trunk modules.

ASHA 0.5 · © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI
Rebuilt for 0.5 from the rules in §13 and A-07, M-01 to M-04. The original 0.4 script was not available.

Pin convention: sha256 over the block text between its two marker lines, with
leading and trailing whitespace stripped, UTF-8. (This matches the two 0.4 pins
that still verify: lean_agile and knowledge_flow.)

Usage
  python3 compose.py verify  ASHA_intent.md            # A-07, M-01..M-04; exit 1 on any ERROR
  python3 compose.py repin   ASHA_intent.md [-o OUT]   # recompute pins and marker digests
  python3 compose.py split   ASHA_intent.md OUTDIR     # -> OUTDIR/core.md + OUTDIR/trunks/<id>.md
  python3 compose.py compose OUTDIR/core.md OUTDIR/trunks -o ASHA_intent.md

Standard library only. Reads files, never runs or fetches anything.
"""
import argparse, hashlib, pathlib, re, sys

OPEN = re.compile(r'^<!-- asha:trunk (?P<attrs>.*?) -->$', re.M)
ATTR = re.compile(r'(\w+)=(\S+)')
CORE_INV = re.compile(r'^\s*-?\s*INV-0[1-9]\b', re.M)
INV_DEF = re.compile(r'^\s*-?\s*(INV-([A-Z]+)-\d+)\b', re.M)
SIG_DEF = re.compile(r'^\s*-?\s*SIG-[A-Z]+-\d+\b', re.M)
PLACEHOLDER = '<!-- asha:slot id={id} -->'
KINDS = {'practice', 'perspective', 'reference'}


def digest(block: str) -> str:
    return hashlib.sha256(block.strip().encode('utf-8')).hexdigest()


def blocks(text):
    """Yield (attrs, start, end, body) for each marked trunk block."""
    for m in OPEN.finditer(text):
        attrs = dict(ATTR.findall(m.group('attrs')))
        close = f'<!-- /asha:trunk id={attrs.get("id")} -->'
        end = text.find(close, m.end())
        if end < 0:
            raise SystemExit(f'ERROR: no closing marker for trunk {attrs.get("id")}')
        yield attrs, m.start(), end + len(close), text[m.end():end]


def front_matter(text):
    trunks = re.search(r'^trunks:\s*\[(.*?)\]', text, re.M)
    names = [t.strip() for t in trunks.group(1).split(',')] if trunks else []
    pins = {}
    pm = re.search(r'^trunk_pins:\n((?:  \S.*\n)+)', text, re.M)
    if pm:
        for line in pm.group(1).splitlines():
            k, rest = line.strip().split(':', 1)
            ver, _, h = rest.strip().partition(' sha256:')
            pins[k] = (ver, h)
    return names, pins


def verify(text):
    out = []
    err = lambda r, m: out.append(('ERROR', r, m))
    warn = lambda r, m: out.append(('WARNING', r, m))
    names, pins = front_matter(text)
    found = {}
    status = re.search(r'^status:\s*(\S+)', text, re.M)
    strict = bool(status and status.group(1) in ('approved', 'active'))
    for a, _, _, body in blocks(text):
        tid = a.get('id'); found[tid] = a
        h = digest(body)
        if a.get('sha256') != h:
            (err if strict else warn)('M-01', f'{tid}: marker digest {a.get("sha256","")[:12]}… ≠ block {h[:12]}…')
        if tid in pins:
            ver, ph = pins[tid]
            if ph != h:
                (err if strict else warn)('M-01', f'{tid}: pin {ph[:12]}… ≠ block {h[:12]}…')
            if ver != a.get('version'):
                err('M-01', f'{tid}: pin version {ver} ≠ marker version {a.get("version")}')
        if CORE_INV.search(body):
            err('M-02', f'{tid}: block defines a core invariant INV-01..INV-09')
        if a.get('kind') not in KINDS:
            err('M-03', f'{tid}: kind {a.get("kind")} not one of {sorted(KINDS)}')
        for inv, pre in INV_DEF.findall(body):
            if pre != a.get('prefix'):
                err('M-03', f'{tid}: {inv} uses prefix {pre}, trunk prefix is {a.get("prefix")}')
        if a.get('kind') == 'perspective' and (INV_DEF.search(body) or SIG_DEF.search(body)):
            err('M-04', f'{tid}: perspective trunk defines INV or SIG lines')
    for n in names:
        if n == 'business_logic':
            continue  # trunk 1, the core
        if n not in found: err('A-07', f'{n}: listed in trunks: but no block')
        if n not in pins: err('A-07', f'{n}: listed in trunks: but no pin')
    for n in found:
        if n not in names: err('A-07', f'{n}: block present but not listed in trunks:')
        if n not in pins: err('A-07', f'{n}: block present but no pin')
    for n in pins:
        if n not in found: err('A-07', f'{n}: pin present but no block')
    return out


def repin(text):
    for a, _, _, body in list(blocks(text)):
        tid, h = a['id'], digest(body)
        text = re.sub(rf'(<!-- asha:trunk id={tid} .*?sha256=)\w+', rf'\g<1>{h}', text, count=1)
        text = re.sub(rf'^(  {tid}: \S+ sha256:)\w+', rf'\g<1>{h}', text, count=1, flags=re.M)
    return text


def split(text, outdir):
    out = pathlib.Path(outdir); (out / 'trunks').mkdir(parents=True, exist_ok=True)
    core, last = [], 0
    for a, s, e, body in blocks(text):
        core += [text[last:s], PLACEHOLDER.format(id=a['id'])]; last = e
        manifest = (f"---\ntrunk_id: {a['id']}\ntrunk_version: {a.get('version')}\n"
                    f"requires_core: 0.5\nkind: {a.get('kind')}\nstatus: draft\n"
                    f"tag: {a.get('prefix')}\ninv_prefix: {a.get('prefix')}\nparent: none\n---\n")
        (out / 'trunks' / f"{a['id']}.md").write_text(manifest + body.strip() + '\n', encoding='utf-8')
    core.append(text[last:])
    (out / 'core.md').write_text(''.join(core), encoding='utf-8')


def compose(core_path, trunk_dir):
    text = pathlib.Path(core_path).read_text(encoding='utf-8')
    for f in sorted(pathlib.Path(trunk_dir).glob('*.md')):
        raw = f.read_text(encoding='utf-8')
        fm, body = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S).groups()
        m = dict(l.split(': ', 1) for l in fm.splitlines())
        tid, h = m['trunk_id'], digest(body)
        if m['kind'] not in KINDS: raise SystemExit(f'ERROR M-03: {tid} kind {m["kind"]}')
        slot = PLACEHOLDER.format(id=tid)
        if slot not in text:
            print(f'skip {tid}: no slot in core', file=sys.stderr); continue
        block = (f"<!-- asha:trunk id={tid} version={m['trunk_version']} kind={m['kind']} "
                 f"prefix={m['inv_prefix']} sha256={h} -->\n{body.strip()}\n<!-- /asha:trunk id={tid} -->")
        text = text.replace(slot, block)
        text = re.sub(rf'^(  {tid}: )\S+ sha256:\w+', rf'\g<1>{m["trunk_version"]} sha256:{h}', text, count=1, flags=re.M)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['verify', 'repin', 'split', 'compose'])
    ap.add_argument('paths', nargs='+')
    ap.add_argument('-o', '--out')
    a = ap.parse_args()
    rd = lambda p: pathlib.Path(p).read_text(encoding='utf-8')
    if a.cmd == 'verify':
        res = verify(rd(a.paths[0]))
        for lvl, rule, msg in res: print(f'{lvl:7} {rule}  {msg}')
        n = sum(1 for r in res if r[0] == 'ERROR')
        print(f'{n} error(s), {len(res) - n} warning(s). A structural pass proves the file is complete, not that the system obeys it.')
        sys.exit(1 if n else 0)
    if a.cmd == 'repin':
        pathlib.Path(a.out or a.paths[0]).write_text(repin(rd(a.paths[0])), encoding='utf-8')
    elif a.cmd == 'split':
        split(rd(a.paths[0]), a.paths[1])
    elif a.cmd == 'compose':
        t = compose(a.paths[0], a.paths[1])
        pathlib.Path(a.out).write_text(t, encoding='utf-8') if a.out else sys.stdout.write(t)


if __name__ == '__main__':
    main()
