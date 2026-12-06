#!/usr/bin/env node
// test-review.mjs: tests the Reviewer itself. One clean record must pass; each broken copy must be caught by
// exactly the rule it breaks, and by nothing else.
// © 2026 Srinivasa M. Kasturi — CC BY 4.0 (text) · Apache-2.0 (code) — linkedin.com/in/skasturi · Excavated with AI
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { review, score, digestOf } from '../engine/review.mjs';
import { loadRules, loadBuilds } from './review.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const BASE = readFileSync(join(ROOT, 'tests/fixtures/base.md'), 'utf8');
const opts = { rulesByTrunk: loadRules(), template: readFileSync(join(ROOT, 'ASHA_intent.md'), 'utf8'), builds: loadBuilds() };
const BUILDS = loadBuilds(); const LATEST = Object.keys(BUILDS).sort().pop();
const PINS = Object.entries(BUILDS[LATEST].trunks).map(([k, v]) => `  ${k}: ${v.version} sha256:${v.sha256}`).join('\n');

const sub = (t, pairs) => pairs.reduce((s, [a, b]) => { if (!s.includes(a)) throw new Error('fixture text not found: ' + a); return s.replace(a, b); }, t);
const OWNER_FAIL = (tier, on) => ['    owner_misuse:\n      status: pass', `    owner_misuse:\n      status: fail\n      tier: ${tier}\n      harm_falls_on: [${on}]`];

const cases = [
  ['clean record passes', BASE, []],
  ['section missing', sub(BASE, [['social_value:\n  applies', 'social_values:\n  applies']]), ['SV-01']],
  ['section missing, pin present', sub(BASE, [['social_value:\n  applies', 'social_values:\n  applies'], ['trunks:', 'trunk_pins:\n  social_value: 0.3.8 sha256:' + '0'.repeat(64) + '\ntrunks:']]), ['SV-01', 'VB-01']],   // the planted pin is made up, and VB-01 says so
  ['invariant missing', sub(BASE, [['- INV-SV-09:', '- INV-SV-99:']]), ['SV-02']],
  ['required key is a placeholder', sub(BASE, [['  release_unit: a web page on the library site', '  release_unit: <what ships>']]), ['SV-03']],
  ['agent as attester', sub(BASE, [['  attested_by: Patron advisory board chair\n  attester', '  attested_by: Claude (AI reviewer)\n  attester']]), ['SV-04']],
  ['pass with a failing gate', sub(BASE, [OWNER_FAIL('conflict', 'third party')]), ['SV-05']],
  ['failing gate without a tier', sub(BASE, [['  verdict: pass', '  verdict: fail'], ['    owner_misuse:\n      status: pass', '    owner_misuse:\n      status: fail']]), ['SV-05']],
  ['fail while benefit unknown', sub(BASE, [['  verdict: pass', '  verdict: fail'], ['    claimed: readers find books faster', '    claimed: UNKNOWN']]), ['SV-05']],
  ['accepted, harm on someone who did not consent', sub(BASE, [['  verdict: pass', '  verdict: accepted_with_benefit'], OWNER_FAIL('clearance', 'third party')]), ['SV-05']],
  ['accepted, harm on someone who consented', sub(BASE, [['  verdict: pass', '  verdict: accepted_with_benefit'], OWNER_FAIL('clearance', 'user')]), []],
  ['accepted with a conflict-tier failure', sub(BASE, [['  verdict: pass', '  verdict: accepted_with_benefit'], OWNER_FAIL('conflict', 'user')]), ['SV-05']],
  ['accepted, contested, one view against', sub(BASE, [['  verdict: pass', '  verdict: accepted_with_benefit'], OWNER_FAIL('clearance', 'user'), ['    contested: no', '    contested: yes'],
    ['        attested_by: Patron advisory board chair\n  verdict', '        attested_by: Patron advisory board chair\n      - perspective: authors\n        judgement: harm_outweighs — fewer browsing sales\n        attested_by: Authors guild rep\n  verdict']]), ['SV-05']],
  ['value not in its list', sub(BASE, [['          enforcement: default_on', '          enforcement: sometimes']]), ['SV-06']],
  ['unknown gate tag', sub(BASE, [['(SV: no_recall) No onward', '(SV: no_recal) No onward']]), ['SV-07']],
  // 30 · versions and pins must be real (VB-01)
  ['unknown build', sub(BASE, [['asha_build: 2026-11-28', 'asha_build: 2026-12-31']]), ['VB-01']],
  ['no build stamp', sub(BASE, [['asha_build: 2026-11-28\n', '']]), ['VB-01']],
  ['made-up ASHA version', sub(BASE, [['asha_version: 0.5.0', 'asha_version: 0.6.0']]), ['VB-01']],
  ['pins copied from the template pass', sub(BASE, [['asha_build: 2026-11-28', `asha_build: ${LATEST}\ntrunk_pins:\n${PINS}`]]), []],
  ['invented trunk version', sub(BASE, [['asha_build: 2026-11-28', `asha_build: ${LATEST}\ntrunk_pins:\n${PINS.replace(/social_value: \S+/, 'social_value: 0.4.0')}`]]), ['VB-01']],
  ['invented pin', sub(BASE, [['asha_build: 2026-11-28', `asha_build: ${LATEST}\ntrunk_pins:\n${PINS.replace(/(earth: \S+ sha256:)\w+/, '$1' + 'a'.repeat(64))}`]]), ['VB-01']],
  // 31 · INV-01 to INV-09 never renumbered (A-04)
  ['fixed invariant missing', sub(BASE, [['- INV-04: (Q) The same query on the same catalogue gives the same three picks · enforced: detect · verified by: pending\n', '']]), ['A-04']],
  ['fixed invariant renumbered', sub(BASE, [['- INV-03: (I)', '- INV-03: (C)']]), ['A-04']],
  ['fixed invariant defined twice', sub(BASE, [['- INV-05: (L)', '- INV-01: (C) A second first promise\n- INV-05: (L)']]), ['A-04']],
  ['a range in a summary row is not a definition', BASE + '\n## 9. Reconciliation\n| Line | Verdict |\n|---|---|\n| INV-01 … INV-09 | 1 Declared |\n', []],
  ['INV-02 tagged (A) when there is no agent', sub(BASE, [['- INV-02: (3A)', '- INV-02: (A)']]), []],
  // 35 · sources for Closed at and ticked event classes (EV-01, EV-02)
  ['Closed at without a source', BASE + '\n## 9. Reconciliation\n- Closed at: 2026-12-04T10:00:00-05:00\n', ['EV-01']],
  ['Closed at with a source', BASE + '\n## 9. Reconciliation\n- Closed at: 2026-12-04T10:00:00-05:00[^1]\n', []],
  ['Closed at in a describe record', sub(BASE, [['mode: declare', 'mode: describe']]) + '\n## 9. Reconciliation\n- Closed at: 2026-12-04T10:00:00-05:00[^1]\n', ['EV-01']],
  ['ticked event class without a source', BASE + '\n## 7. Event and evidence contract\n- [x] (C) Identity and authorization evaluated\n', ['EV-02']],
  ['ticked event class with a source', BASE + '\n## 7. Event and evidence contract\n- [x] (C) Identity and authorization evaluated — access log in Splunk\n- [ ] (A) Action attempted\n', []],
  // 32 · low-risk exits (SV-08)
  ['exits take gates out of a pass', sub(BASE, [['  intended_function_harms_others: no\n', '  intended_function_harms_others: no\n  low_risk:\n    read_only: yes\n    acts_in_world: no\n    public_data_only: yes\n'],
    ['    owner_misuse:\n      status: pass\n', ''], ['    runtime_safety:\n      status: N/A — acts_in_world is no\n', ''], ['    custody:\n      status: N/A — nothing is held between maker and user\n', '']]), []],
  ['exit contradicts a failing gate', sub(BASE, [['  verdict: pass', '  verdict: fail'], ['  intended_function_harms_others: no\n', '  intended_function_harms_others: no\n  low_risk:\n    read_only: yes\n'], OWNER_FAIL('conflict', 'third party')]), ['SV-08']],
  ['FVA total out of the wrong maximum', sub(BASE, [['  total: 62/90', '  total: 62/75']]), ['FV-03']],
  ['FVA total above its maximum', sub(BASE, [['  total: 62/90', '  total: 95/90']]), ['FV-03']],
  ['V·17 without the word instrument', sub(BASE, [['  lowest_three: [V·05, V·14, V·03]', '  lowest_three: [V·05, V·14, V·17]']]), ['FV-05']],
  ['V·16 in FVA 0.1', sub(BASE, [['  fva_version: 0.2', '  fva_version: 0.1'], ['  total: 62/90', '  total: 50/75'], ['  lowest_three: [V·05, V·14, V·03]', '  lowest_three: [V·05, V·16, V·03] # instrument']]), ['FV-05']],
  ['instrument primitive without the word', sub(BASE, [['(V: Speed) A reader', '(V: Courage) A reader']]), ['FV-05']],
  ['not a primitive name', sub(BASE, [['(V: Speed) A reader', '(V: Velocity) A reader']]), ['FV-05']],
  ['same observation twice', sub(BASE, [['(V: Knowledge) Each suggestion', '(V: Time) A reader gets three suggestions in under a second, shown on the first screen.\n\n(V: Knowledge) Each suggestion']]), ['FV-06']],
  ['agent as FVA assessor', sub(BASE, [['  assessed_by: Reference librarian (did not build it)', '  assessed_by: GPT scoring agent']]), ['FV-02']],
];

let failed = 0;
for (const [name, text, want] of cases) {
  const res = await review(text, opts);
  const got = [...new Set(res.findings.filter(f => f.level !== 'INFO').map(f => f.rule))].sort();
  const ok = JSON.stringify(got) === JSON.stringify([...want].sort());
  if (!ok) failed++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${ok ? '' : `: wanted [${want}], got [${got}]`}`);
  if (!ok) for (const f of res.findings.filter(f => f.level !== 'INFO')) console.log(`       ${f.level} ${f.rule} line ${f.line}: ${f.what}`);
}

// answers_digest (AD-01)
{
  const approved = BASE.replace('status: draft', 'status: approved');
  const d = await digestOf(approved);
  const signed = approved.replace('trunks:', `answers_digest: ${d}\ntrunks:`);
  const tests = [
    ['digest matches after attestation', signed, []],
    ['answer changed after attestation', signed.replace('total: 62/90', 'total: 70/90'), ['AD-01']],
    ['approved without a digest', approved, ['AD-01']],
  ];
  for (const [name, text, want] of tests) {
    const res = await review(text, opts);
    const got = [...new Set(res.findings.filter(f => f.level !== 'INFO').map(f => f.rule))].sort();
    const ok = JSON.stringify(got) === JSON.stringify(want);
    if (!ok) failed++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${ok ? '' : `: wanted [${want}], got [${got}]`}`);
  }
}

// depth and scores (0–5)
{
  const check = (name, ok, detail = '') => { if (!ok) failed++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${ok ? '' : ': ' + detail}`); };
  const ids = res => [...new Set(res.findings.filter(f => f.level !== 'INFO').map(f => f.rule))].sort();
  const first = BASE.replace('mode: declare', 'mode: declare\ndepth: first_pass');
  check('first pass cannot give a pass', JSON.stringify(ids(await review(first, opts))) === '["SV-05"]');
  check('first pass ending UNKNOWN is clean', ids(await review(first.replace('  verdict: pass', '  verdict: UNKNOWN'), opts)).length === 0,
    JSON.stringify(ids(await review(first.replace('  verdict: pass', '  verdict: UNKNOWN'), opts))));

  const blank = score(opts.template, opts);
  check('blank template scores 0 in every part', blank.tree === 0 && blank.parts.every(p => p.score === 0), JSON.stringify(blank.parts.map(p => [p.part, p.score])));

  const canopy = first.replace('## 6. Invariants', [
    '## 1. Problem', 'Core: Readers wait too long to find books.[^1]', '',
    '(C) A scraper could harvest reading lists.[^1]', '(L) Staff answer the same question all day.[^1]', '(A) As a reader, we need three picks, so that we find a book fast.[^1]',
    '(3A) It suggests; nothing says it may store history.[^1]', '(S) Every branch library has the same queue.[^1]', '(I) The catalogue, from the library system.[^1]',
    '(Q) Ranking varies between runs.[^1]', '(H: Who We Are) Readers, including children with a guardian.', '',
    '## 2. Why now', '(H: Purposes) Waiting lists grow each week.', '',
    '## 3. Intended result', '(A) Given a query, then three picks. (H: Actions) Readers keep their list.', '',
    '## 5. Constraints', '- (H: Senses) Readers see why each pick was made.', '- (H: How We Work) Staff can answer when it is down.', '- (H: Health) No more than one ask per visit.', '',
    '## 6. Invariants'].join('\n'));
  const s = score(canopy, opts);
  const part = k => s.parts.find(p => p.part === k);
  check('canopy systems with evidence scores 5.0', part('canopy_systems').score === 5, JSON.stringify(part('canopy_systems')));
  check('canopy humanity without evidence scores 3.0', part('canopy_humanity').score === 3, JSON.stringify(part('canopy_humanity').checks));
  const mean = Math.round(s.parts.reduce((a, p) => a + p.score, 0) / s.parts.length * 10) / 10;
  check('tree is the plain mean of the parts', s.tree === mean, `${s.tree} vs ${mean}`);
  check('weakest part is shown', s.weakest && s.weakest.score === Math.min(...s.parts.map(p => p.score)));
  const full = score(canopy.replace('depth: first_pass', 'depth: full'), opts);
  const exitRec = canopy.replace('depth: first_pass', 'depth: full').replace('  intended_function_harms_others: no\n', '  intended_function_harms_others: no\n  low_risk:\n    read_only: yes\n');
  check('a low-risk exit takes its gate out of the score', !score(exitRec, opts).parts.find(p => p.part === 'social_value').checks.some(c => /owner_misuse|SV-Q4/.test(c.id)));
  check('N/A gates are left out of the score', !full.parts.find(p => p.part === 'social_value').checks.some(c => c.id.endsWith('runtime_safety') || c.id.endsWith('custody')));
}

console.log(failed ? `\n${failed} test(s) failed.` : '\nAll Reviewer tests passed.');
process.exit(failed ? 1 : 0);
