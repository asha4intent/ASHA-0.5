// review.mjs: the ASHA 0.5 Reviewer engine.
// © 2026 Srinivasa M. Kasturi — CC BY 4.0 (text) · Apache-2.0 (code) — linkedin.com/in/skasturi · Excavated with AI
//
// Plain code decides every finding. No model, no network, no file access: give it text, get findings.
// Runs the same in a browser (the ASHA SPA) and in Node (tools/review.mjs, CI).
//
//   import { review, digestOf } from './review.mjs'
//   const result = await review(recordText, { rulesByTrunk, template })
//
// rulesByTrunk: { social_value: [rule, ...], ... } from rules/*.jsonl
// template:     the text of ASHA_intent.md (optional; used to name the allowed values in messages)
//
// Every finding is written for a person: what is wrong, where, and what to do. The rule id comes last.
// A structural pass proves the record is complete, not that the system obeys it.

export const LEVELS = { E: 'ERROR', S: 'ERROR', W: 'WARNING', I: 'INFO' };

const GATE_NO = {
  harmed_parties: 'G1', default_dose: 'G2', contraindications: 'G3', owner_misuse: 'G4',
  side_effects: 'G5', multiplier: 'G6', cognitive_harm: 'G7', no_recall: 'G8', composition: 'G9',
  runtime_safety: 'G10', human_interface: 'G11', redress: 'G12', relationships: 'G13', custody: 'G14',
};
const TIERS = ['conflict', 'clearance', 'flow'];
const FVA_MAX = { '0.1': 75, '0.2': 90 };
const FVA_IDS = { '0.1': 15, '0.2': 18 };
const AGENTY = /\b(AI|agent|LLM|GPT|Claude|Copilot|Gemini|chatbot|bot|model|assistant|automat\w*)\b/i;

// ---------- reading a record ----------

function stripComment(s) {
  let q = null;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === q) q = null; continue; }
    if (c === '"' || c === "'") { if (i === 0 || /[\s:\[{,]/.test(s[i - 1])) q = c; continue; }
    if (c === '#' && (i === 0 || /\s/.test(s[i - 1]))) return s.slice(0, i).replace(/\s+$/, '');
  }
  return s.replace(/\s+$/, '');
}

const KV = /^("?)([A-Za-z_][\w.\-]*)\1\s*:(?:\s+(.*))?$/;

function node(k, v, line, p) { return { k, v: v == null ? '' : v, line, kids: [], p }; }

function splitTop(s) {
  const out = []; let depth = 0, q = null, cur = '';
  for (const c of s) {
    if (q) { cur += c; if (c === q) q = null; continue; }
    if (c === '"') { q = c; cur += c; continue; }
    if ('[{('.includes(c)) depth++;
    if (']})'.includes(c)) depth--;
    if (c === ',' && depth === 0) { out.push(cur); cur = ''; continue; }
    cur += c;
  }
  if (cur.trim()) out.push(cur);
  return out;
}

function parseFlowMap(str, into, line) {
  const end = str.lastIndexOf('}');
  const inner = str.slice(str.indexOf('{') + 1, end < 0 ? undefined : end);
  for (const part of splitTop(inner)) {
    const m = part.trim().match(/^([A-Za-z_][\w.\-]*)\s*:\s*(.*)$/);
    if (m) into.kids.push(node(m[1], m[2].trim(), line, into));
    else if (into.kids.length) into.kids[into.kids.length - 1].v += ',' + part;
  }
}

function parseYamlish(lines, a, b, root) {
  const stack = [{ ind: -1, n: root }];
  for (let i = a; i < b; i++) {
    const s = stripComment(lines[i]);
    if (!s.trim()) continue;
    const ind = s.length - s.trimStart().length;
    const t = s.trim();
    while (stack.length > 1 && stack[stack.length - 1].ind >= ind) stack.pop();
    const parent = stack[stack.length - 1].n;
    if (t === '-' || t.startsWith('- ')) {
      const item = node(null, '', i + 1, parent);
      parent.kids.push(item);
      stack.push({ ind, n: item });
      const rest = t.slice(1).trim();
      if (!rest) continue;
      if (rest.startsWith('{')) { parseFlowMap(rest, item, i + 1); continue; }
      const m = rest.match(KV);
      if (m) {
        const kv = node(m[2], (m[3] || '').trim(), i + 1, item);
        item.kids.push(kv);
        if (kv.v.startsWith('{')) parseFlowMap(kv.v, kv, i + 1);
        else if (!kv.v) stack.push({ ind: ind + 2, n: kv });
      } else item.v = rest;
      continue;
    }
    const m = t.match(KV);
    if (m) {
      const kv = node(m[2], (m[3] || '').trim(), i + 1, parent);
      parent.kids.push(kv);
      if (kv.v.startsWith('{')) parseFlowMap(kv.v, kv, i + 1);
      stack.push({ ind, n: kv });
    } else if (parent !== root) {
      parent.v = (parent.v ? parent.v + ' ' : '') + t;
    }
  }
}

export function parseRecord(text) {
  const lines = text.replace(/\r\n?/g, '\n').split('\n');
  let fmEnd = -1;
  if (lines[0] && lines[0].trim() === '---') {
    for (let i = 1; i < lines.length; i++) if (lines[i].trim() === '---') { fmEnd = i; break; }
  }
  const segments = [];
  if (fmEnd > 0) segments.push([1, fmEnd]);
  const bodyFrom = fmEnd > 0 ? fmEnd + 1 : 0;
  const fenced = new Set();
  let open = -1, lang = '';
  for (let i = bodyFrom; i < lines.length; i++) {
    const t = lines[i].trim();
    if (!t.startsWith('```')) { if (open >= 0) fenced.add(i); continue; }
    if (open < 0) { open = i + 1; lang = t.slice(3).trim(); }
    else { if (lang === 'yaml') segments.push([open, i]); open = -1; }
  }
  const root = node('(record)', '', 0, null);
  for (const [a, b] of segments) parseYamlish(lines, a, b, root);
  return { lines, fmEnd, bodyFrom, fenced, root };
}

// ---------- small helpers ----------

function* walk(n) { for (const c of n.kids) { yield c; yield* walk(c); } }
// Lookups skip trunk_pins: its keys name every trunk, and a pin is never the trunk's block.
const find = (n, k) => { if (!n) return null; for (const c of walk(n)) if (c.k === k && !(c.p && c.p.k === 'trunk_pins')) return c; return null; };
const kid = (n, k) => (n ? n.kids.find(c => c.k === k) || null : null);
const unquote = v => v.replace(/^"(.*)"$/, '$1').replace(/^'(.*)'$/, '$1');
const val = n => (n ? unquote(String(n.v).trim()) : '');
const isPlaceholder = v => !v || /<[^>]*>/.test(v) || /^(TBD|\[\s*\]|…|\.\.\.)$/i.test(v);
const isUnknown = v => /^UNKNOWN\b/i.test(v);
const first = v => (String(v).trim().match(/^[A-Za-z_][\w/\-]*/) || [''])[0];
const short = (v, n = 60) => (v.length > n ? v.slice(0, n - 1) + '…' : v);
const filled = n => !!n && (n.kids.length > 0 || !isPlaceholder(val(n)));
const listOf = n => {
  if (!n) return [];
  if (n.kids.length) return n.kids.map(c => val(c)).filter(Boolean);
  const v = val(n).replace(/^\[|\]$/g, '');
  return v ? splitTop(v).map(s => s.trim()).filter(Boolean) : [];
};
function path(n) {
  const parts = [];
  for (let c = n; c && c.p; c = c.p) if (c.k) parts.unshift(c.k);
  return parts.join(' → ');
}
function spanEnd(n) { let m = n.line; for (const c of walk(n)) m = Math.max(m, c.line); return m; }
const norm = s => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const stripCode = s => s.replace(/`[^`]*`/g, '');
// INV-SV-01, INV-SV-02, INV-SV-03, INV-SV-05 -> "INV-SV-01 to INV-SV-03, INV-SV-05"
function ranges(ids) {
  const out = []; let start = 0;
  const num = id => +(id.match(/(\d+)$/) || [0, NaN])[1];
  const pre = id => id.replace(/\d+$/, '');
  for (let i = 1; i <= ids.length; i++) {
    if (i < ids.length && pre(ids[i]) === pre(ids[i - 1]) && num(ids[i]) === num(ids[i - 1]) + 1) continue;
    out.push(i - 1 > start ? `${ids[start]} to ${ids[i - 1]}` : ids[start]); start = i;
  }
  return out.join(', ');
}

function choicesFromTemplate(tpl, key, allowed) {
  if (!tpl) return null;
  for (const n of walk(tpl.root)) {
    if (n.k !== key) continue;
    const m = val(n).match(/^<([^>]*)>/);
    if (!m || !m[1].includes('|')) continue;
    const opts = m[1].split('|').map(s => first(s)).filter(o => allowed.includes(o));
    if (opts.length) return opts;
  }
  return key === 'tier' ? TIERS : null;
}

// Low-risk exits (social_value.low_risk) take gates out up front: read_only yes -> G4; acts_in_world no -> G10;
// public_data_only yes -> G14, unless the product is physical or a device.
export function exitsOf(rec) {
  const b = find(rec.root, 'social_value'); const out = new Map();
  const lr = kid(b, 'low_risk'); if (!lr) return out;
  const yn = k => first(val(kid(lr, k)));
  const kind = first(val(kid(b, 'product_kind')));
  if (yn('read_only') === 'yes') out.set('owner_misuse', 'read_only: yes');
  if (yn('acts_in_world') === 'no') out.set('runtime_safety', 'acts_in_world: no');
  if (yn('public_data_only') === 'yes' && !['physical', 'device'].includes(kind)) out.set('custody', 'public_data_only: yes');
  return out;
}

export function depthOf(rec) {
  const d = first(val(kid(rec.root, 'depth')));
  return d === 'first_pass' ? 'first_pass' : 'full';
}

// ---------- scores (0–5): every part on its own, then the tree ----------

export const PART_LABELS = {
  canopy_systems: 'Canopy · systems (CLA3ASIQ)', canopy_humanity: 'Canopy · humanity (HUMS)',
  business_logic: 'Trunk 1 · Business logic', lean_agile: 'Trunk 2 · Lean and Agile', knowledge_flow: 'Trunk 3 · Knowledge flow',
  field_values: 'Trunk 4 · Field_Values', agent_staff: 'Trunk 5 · Agent as Staff', social_value: 'Trunk 6 · Social value',
  earth: 'Trunk 7 · Earth', info_commons: 'Trunk 8 · Information commons',
};
const STATUS_SCORE = { pass: 5, covered: 5, partial: 3, fail: 1, gap: 1, UNKNOWN: 0 };
const EVIDENCE = /\[\^\w+\]|https?:\/\/|\bevidence\b|\bsources?\b|\bmeasured by\b|\battested by\b|\bverified by:\s*(?!pending|<|UNKNOWN)\S|\bref(erence)?\b|\.(md|pdf|json|csv)\b/i;

export function checksFrom(templateText) {
  const lines = templateText.replace(/\r\n?/g, '\n').split('\n'); const out = [];
  let on = false;
  for (const l of lines) {
    const tl = l.trim();
    if (tl === '```asha-checks') { on = true; continue; }
    if (on && tl.startsWith('```')) { on = false; continue; }
    if (on && tl) out.push(JSON.parse(tl));
  }
  return out;
}

function sections(rec) {
  const s = {};
  let cur = null;
  for (let i = rec.bodyFrom; i < rec.lines.length; i++) {
    const m = rec.lines[i].match(/^## (\d+)\./);
    if (m) cur = +m[1]; else if (/^#{1,2} /.test(rec.lines[i])) cur = null;
    if (cur != null) (s[cur] = s[cur] || []).push(i);
  }
  return s;
}
function resolve(root, dotted) {
  const segs = dotted.split('.');
  let n = find(root, segs[0]);
  for (const s of segs.slice(1)) n = n ? find(n, s) : null;
  return n;
}
function content(n) {
  if (!n) return '';
  if (!n.kids.length) return val(n);
  return [...walk(n)].map(c => val(c)).filter(Boolean).join(' ; ');
}
const meaningful = s => s.replace(/<[^>]*>/g, '').replace(/[\s·:;,\-—\[\]{}()|]+/g, ' ').trim().replace(/\b(UNKNOWN|N\/A|TBD)\b/gi, '').trim().length >= 2;

function locate(rec, secs, at) {
  const [kind, rest] = [at.slice(0, at.indexOf(':')), at.slice(at.indexOf(':') + 1)];
  const [what, sec] = rest.includes('@') ? [rest.slice(0, rest.lastIndexOf('@')), +rest.slice(rest.lastIndexOf('@') + 1)] : [rest, null];
  const pool = sec != null ? (secs[sec] || []) : [...Array(rec.lines.length).keys()].slice(rec.bodyFrom);
  const lineAt = i => ({ text: rec.lines[i], line: i + 1 });
  if (kind === 'tag') {
    const tag = `(${what})`;
    for (const i of pool) {
      const l = rec.lines[i]; const p = l.indexOf(tag);
      if (p < 0) continue;
      let ans = l.slice(p + tag.length);
      const nx = ans.search(/\s\((?:[A-Z0-9]{1,2}|H: [^)]+)\)\s/);
      if (nx >= 0) ans = ans.slice(0, nx);
      return { text: ans, line: i + 1 };
    }
    return null;
  }
  if (kind === 'line') {
    for (const i of pool) if (rec.lines[i].trim().startsWith(what)) return { text: rec.lines[i].trim().slice(what.length), line: i + 1 };
    return null;
  }
  if (kind === 'inv' || kind === 'sig') {
    const re = new RegExp(`^\\s*(?:[-*]\\s*|\\|\\s*)${esc(what)}\\b(.*)$`);
    for (const i of pool) { const m = rec.lines[i].match(re); if (m) return { text: m[1], line: i + 1, raw: true }; }
    return null;
  }
  if (kind === 'key') {
    const n = resolve(rec.root, what);
    if (!n) return null;
    const ev = n.p && n.p.kids.some(c => ['evidence', 'assessment_ref', 'measured_by', 'where'].includes(c.k) && meaningful(val(c)) && !isPlaceholder(val(c)));
    return { text: content(n), line: n.line, node: n, siblingEvidence: ev };
  }
  return null;
}

function scoreCheck(rec, secs, c) {
  if (c.at.startsWith('keys:')) {
    const parts = c.at.slice(5).split(',').map(k => scoreCheck(rec, secs, { ...c, at: 'key:' + k }));
    if (parts.every(p => p.score == null)) return { score: null, line: parts[0].line };
    return { score: Math.min(...parts.filter(p => p.score != null).map(p => p.score)), line: parts[0].line };
  }
  const hit = locate(rec, secs, c.at);
  if (!hit) return { score: 0, line: null };
  const txt = String(hit.text).trim();
  if (c.kind === 'verdict') {
    const v = isUnknown(txt) ? 'UNKNOWN' : first(txt);
    if (v === 'N/A') return { score: null, line: hit.line };
    return { score: isPlaceholder(txt) && !STATUS_SCORE[v] ? 0 : (STATUS_SCORE[v] ?? 0), line: hit.line };
  }
  if (/^N\/A\b/.test(txt)) return { score: null, line: hit.line };
  if (c.kind === 'invariant') {
    if (/<[^>]*>/.test(txt) || isUnknown(txt) || !meaningful(txt)) return { score: 0, line: hit.line };
    if (c.mode === 'describe') {               // a describe scores the document-level verdict, not the promise
      if (/Documented Fail risk|Contradicted by docs/i.test(txt)) return { score: 1, line: hit.line };
      if (/Partly declared/i.test(txt)) return { score: 3, line: hit.line };
      if (/\bDeclared\b/i.test(txt)) return { score: 5, line: hit.line };
      if (/\bUnknown\b/i.test(txt)) return { score: 0, line: hit.line };
      if (/\bN\/A\b/.test(txt)) return { score: null, line: hit.line };
    }
    return { score: /verified by:\s*(?!pending|UNKNOWN)\S/i.test(txt) ? 5 : 3, line: hit.line };
  }
  // Any placeholder left means the answer isn't finished (rule AI-04): it scores 0.
  if (/<[^>]*>/.test(txt) || !meaningful(txt) || isUnknown(txt)) return { score: 0, line: hit.line };
  return { score: EVIDENCE.test(txt) || hit.siblingEvidence ? 5 : 3, line: hit.line };
}

function asked(rec, c) {
  if (!c.when) return true;
  if (c.when.text) return new RegExp(c.when.re, 'i').test(content(resolve(rec.root, c.when.text)));
  const n = resolve(rec.root, c.when.key);
  const v = n ? (isUnknown(val(n)) ? 'UNKNOWN' : first(val(n))) : '';
  if (c.when.in) return c.when.in.includes(v);
  if (c.when.not) return !c.when.not.includes(v);
  return true;
}

// The full pass adds every invariant of each composed trunk and every field of its block, read from the template.
function fullChecks(tpl, trunks, rulesByTrunk, explicit) {
  const have = new Set(explicit.map(c => c.at));
  const covered = path => explicit.some(c => c.at.startsWith('key:') && (c.at.slice(4) === path || c.at.slice(4).startsWith(path + '.') || path.startsWith(c.at.slice(4) + '.')));
  const out = [];
  const push = c => { if (!have.has(c.at)) { have.add(c.at); out.push({ depth: 'full', ...c }); } };
  const fields = (part, blockName, root) => {
    const b = find(root, blockName); if (!b) return;
    for (const ch of b.kids) {
      if (!ch.k || ch.k === 'verdict') continue;
      const kids = (ch.k === 'gates' || ch.k === 'layers') ? ch.kids.filter(g => g.k) : null;
      if (kids) for (const g of kids) { const pth = ch.k === 'gates' ? `${blockName}.gates.${g.k}.status` : `${blockName}.layers.${g.k}`; if (!covered(pth)) push({ id: `${part}:${g.k}`, part, kind: 'verdict', at: 'key:' + pth, ask: g.k }); }
      else { const pth = `${blockName}.${ch.k}`; if (!covered(pth)) push({ id: `${part}:${ch.k}`, part, kind: 'statement', at: 'key:' + pth, ask: ch.k }); }
    }
  };
  for (let i = 1; i <= 9; i++) push({ id: `business_logic:INV-0${i}`, part: 'business_logic', kind: 'invariant', at: `inv:INV-0${i}`, ask: `INV-0${i}` });
  for (let s = 1; s <= 11; s++) push({ id: `business_logic:§${s}`, part: 'business_logic', kind: 'statement', at: `line:Core:@${s}`, ask: `§${s} Core sentence` });
  if (tpl) for (const blk of ['position', 'participants', 'agent', 'execution', 'evidence_store']) {
    const b = kid(tpl.root, blk); if (!b) continue;
    for (const ch of b.kids) if (ch.k && !covered(`${blk}.${ch.k}`)) push({ id: `business_logic:${blk}.${ch.k}`, part: 'business_logic', kind: 'statement', at: `key:${blk}.${ch.k}`, ask: `${blk} → ${ch.k}` });
  }
  if (tpl && !covered('floor')) push({ id: 'business_logic:floor', part: 'business_logic', kind: 'statement', at: 'key:floor', ask: 'floor' });
  for (const t of trunks) {
    if (t === 'business_logic') continue;
    for (const r of rulesByTrunk[t] || []) if (r.check === 'invariants_present') for (const id of r.ids) push({ id: `${t}:${id}`, part: t, kind: 'invariant', at: `inv:${id}`, ask: id });
    if (tpl) fields(t, t, tpl.root);
  }
  return out;
}

export function score(text, { template = '', rulesByTrunk = {} } = {}) {
  const rec = parseRecord(text);
  const tpl = template ? parseRecord(template) : null;
  const depth = depthOf(rec);
  const trunks = listOf(kid(rec.root, 'trunks'));
  if (!trunks.includes('business_logic')) trunks.unshift('business_logic');
  const all = template ? checksFrom(template) : [];
  const partsOn = ['canopy_systems', 'canopy_humanity', ...trunks.filter(t => PART_LABELS[t])];
  let checks = all.filter(c => partsOn.includes(c.part));
  if (depth === 'full') checks = checks.concat(fullChecks(tpl, trunks, rulesByTrunk, checks).filter(c => partsOn.includes(c.part)));
  const secs = sections(rec);
  const exits = exitsOf(rec);
  const mode = first(val(kid(rec.root, 'mode')));
  const gateOf = c => (c.at.match(/^key:social_value\.gates\.(\w+)\.status$/) || [])[1];
  checks = checks.filter(c => !(c.part === 'social_value' && exits.has(gateOf(c)))).map(c => ({ ...c, mode }));
  const parts = partsOn.map(part => {
    const mine = checks.filter(c => c.part === part && asked(rec, c));
    const scored = mine.map(c => ({ id: c.id, ask: c.ask, ...scoreCheck(rec, secs, c) })).filter(x => x.score != null);
    const sum = scored.reduce((a, x) => a + x.score, 0);
    const answered = scored.filter(x => x.score > 0).length;
    return {
      part, label: PART_LABELS[part] || part,
      score: scored.length ? Math.round((sum / scored.length) * 10) / 10 : null,
      coverage: scored.length ? Math.round((answered / scored.length) * 100) : null,
      asked: scored.length, answered, checks: scored,
    };
  });
  const rated = parts.filter(p => p.score != null);
  const tree = rated.length ? Math.round((rated.reduce((a, p) => a + p.score, 0) / rated.length) * 10) / 10 : null;
  const weakest = rated.reduce((w, p) => (!w || p.score < w.score ? p : w), null);
  return { depth, parts, tree, weakest: weakest && { part: weakest.part, label: weakest.label, score: weakest.score },
    note: 'A score never decides a verdict. Blocking rules apply whatever the score. First-pass and full scores are never compared.' };
}

// ---------- digest (closes G-M18) ----------

export function digestBasis(text) {
  return text.replace(/\r\n?/g, '\n').split('\n')
    .filter(l => !/^answers_digest:/.test(l))
    .map(l => l.replace(/\s+$/, ''))
    .join('\n').replace(/\n+$/, '');
}

export async function digestOf(text) {
  const bytes = new TextEncoder().encode(digestBasis(text));
  const buf = await globalThis.crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}

// ---------- the review ----------

export async function review(text, { rulesByTrunk = {}, template = '', builds = null } = {}) {
  const rec = parseRecord(text);
  const tpl = template ? parseRecord(template) : null;
  const out = [];
  const add = (level, rule, where, what, fix) => out.push({ level: LEVELS[level] || 'ERROR', rule, line: where || null, what, fix: fix || '' });

  const depth = depthOf(rec);
  const trunksNode = kid(rec.root, 'trunks');
  const trunks = listOf(trunksNode);
  const body = rec.lines.map((l, i) => ({ n: i + 1, l })).slice(rec.bodyFrom);

  const ctx = { builds, mode: first(val(kid(rec.root, 'mode'))) };
  const runOrder = ['business_logic', ...trunks.filter(t => t !== 'business_logic')];
  for (const trunk of runOrder) {
    const rules = rulesByTrunk[trunk];
    if (trunk === 'business_logic' && !rules) continue;
    if (!rules) {
      add('W', 'TRUNK', trunksNode && trunksNode.line, `The record lists a trunk called "${trunk}", and this Reviewer has no rules for it.`, 'Check the spelling in trunks:, or use a Reviewer that knows this trunk.');
      continue;
    }
    const hasBlockRule = b => rules.some(r => r.check === 'block_present' && r.block === b);
    for (const r of rules) {
      // A first pass does not ask for every invariant and field; those findings become notes.
      const later = depth === 'first_pass' && (r.check === 'invariants_present' || r.check === 'required_keys');
      const lv = later ? 'I' : r.level;
      const blk = r.block ? find(rec.root, r.block) : null;
      switch (r.check) {
        case 'block_present':
          if (!blk) add(lv, r.id, trunksNode && trunksNode.line,
            `The ${trunk} trunk is listed in trunks:, but its ${r.block}: section is missing.`,
            `Add the ${r.block}: section from the template, or take ${trunk} out of trunks:.`);
          break;
        case 'invariants_present': {
          const missing = r.ids.filter(id => {
            const re = new RegExp(`^\\s*(?:[-*]\\s*|\\|\\s*)${esc(id)}\\b`);
            return !body.some(x => re.test(x.l));
          });
          if (missing.length === 1) add(lv, r.id, null, `Invariant ${missing[0]} is missing.`,
            `The ${trunk} trunk needs it. Copy it from the template. If you can't fill it in yet, keep the line and mark it UNKNOWN.`);
          else if (missing.length > 1) add(lv, r.id, null,
            `${missing.length} invariants the ${trunk} trunk needs are missing: ${ranges(missing)}.`,
            "Copy them from the template. If you can't fill one in yet, keep the line and mark it UNKNOWN.");
          break;
        }
        case 'required_keys':
          if (!blk) {
            if (!hasBlockRule(r.block)) add(lv, r.id, null, `The ${r.block}: section is missing.`, `Add the ${r.block}: section from the template.`);
            break;
          }
          {
            const absent = [], empty = [];
            for (const k of r.keys) {
              const n = find(blk, k);
              if (!n) absent.push(k);
              else if (!filled(n)) empty.push(n);
              else if (!n.kids.length && isUnknown(val(n)) && !r.allow_unknown) add(lv, r.id, n.line, `${r.block} → ${k} says UNKNOWN, and this field needs a real answer.`, 'Fill it in.');
            }
            const tail = r.allow_unknown ? " If you don't know an answer yet, write UNKNOWN." : '';
            if (absent.length) add(lv, r.id, blk.line,
              absent.length === 1 ? `${r.block} → ${absent[0]} is missing.` : `${r.block} is missing ${absent.length} fields: ${absent.join(', ')}.`,
              (absent.length === 1 ? 'Add it.' : 'Add them from the template.') + tail);
            if (empty.length) add(lv, r.id, empty[0].line,
              empty.length === 1 ? `${r.block} → ${empty[0].k} is still empty or a placeholder.` : `${empty.length} fields in ${r.block} are still empty or placeholders: ${empty.map(n => n.k).join(', ')}.`,
              (empty.length === 1 ? 'Fill it in.' : 'Fill them in.') + tail);
          }
          break;
        case 'no_agent_value': {
          const n = find(blk, r.key); const v = val(n);
          if (v && !isPlaceholder(v) && !isUnknown(v) && AGENTY.test(v)) add(lv, r.id, n.line,
            `${r.block} → ${r.key} names "${short(v)}", which looks like an AI or an agent.`,
            "Only a person can attest. Name the person, or write UNKNOWN until one does.");
          break;
        }
        case 'enum_lines':
          if (!blk) break;
          for (const n of walk(blk)) {
            if (!r.keys.includes(n.k)) continue;
            const v = val(n);
            if (!v || isPlaceholder(v) || n.kids.length) continue;
            const f = isUnknown(v) ? 'UNKNOWN' : first(v);
            if (r.values.includes(f)) continue;
            const opts = choicesFromTemplate(tpl, n.k, r.values);
            add(lv, r.id, n.line,
              `${path(n)} says "${short(v)}", which isn't one of its allowed values.`,
              opts ? `Start the answer with one of: ${opts.join(', ')}.` : `Start the answer with an allowed value; the template lists them for ${n.k}.`);
          }
          break;
        case 'tag_names': {
          const re = new RegExp(`\\(${esc(r.tag)}:\\s*([^)]+)\\)`, 'g');
          for (const x of body) {
            if (rec.fenced.has(x.n - 1)) continue;
            const l = stripCode(x.l);
            for (const m of l.matchAll(re)) {
              const name = m[1].trim();
              if (/[<…]/.test(name)) continue;
              if (!r.names.includes(name)) add(lv, r.id, x.n,
                `"(${r.tag}: ${name})" isn't a name this trunk knows.`,
                `Use one of: ${r.names.join(', ')}.`);
              else if (r.marked.includes(name) && r.word && !l.includes(r.word)) add(lv, r.id, x.n,
                `(${r.tag}: ${name}) is used without the word "${r.word}".`,
                `${name} is an ${r.word} extension, not a core name. Add the word "${r.word}" to that line, or use another name.`);
            }
          }
          break;
        }
        case 'info':
          add('I', r.id, null, r.message, '');
          break;
        case 'builtin':
          BUILTIN[r.name] && BUILTIN[r.name](rec, r, add, depth, ctx);
          break;
        default:
          add('W', r.id, null, `This Reviewer doesn't know the check "${r.check}".`, 'Update the Reviewer, or fix the rule.');
      }
    }
  }

  // answers_digest (AD-01, core): proves the answers were not changed after attestation
  const digest = await digestOf(text);
  const dn = kid(rec.root, 'answers_digest');
  const dv = val(dn);
  const status = first(val(kid(rec.root, 'status')));
  const strict = status === 'approved' || status === 'active';
  if (/^[0-9a-f]{64}$/.test(dv)) {
    if (dv !== digest) add(strict ? 'E' : 'W', 'AD-01', dn.line,
      'The answers changed after the digest was taken. What was attested is not what this file says now.',
      'Review the changes, then attest again so a new digest is recorded.');
  } else if (strict) {
    add('W', 'AD-01', dn ? dn.line : null, `The status is ${status}, but no answers digest was recorded.`, 'Attest the record, so the Reviewer records the digest of what was attested.');
  } else {
    add('I', 'AD-01', dn ? dn.line : null, 'No answers digest yet. One is recorded when a person attests.', '');
  }

  if (depth === 'first_pass') for (const f of out) if (f.level === 'INFO' && /^(Invariant|\d+ invariants|.* is missing|.* fields|.* placeholder)/.test(f.what) && !f.what.startsWith('Asked in the full pass')) f.what = 'Asked in the full pass: ' + f.what;

  const order = { ERROR: 0, WARNING: 1, INFO: 2 };
  out.sort((a, b) => order[a.level] - order[b.level] || (a.line || 0) - (b.line || 0));
  const count = l => out.filter(f => f.level === l).length;
  return {
    findings: out,
    errors: count('ERROR'), warnings: count('WARNING'), infos: count('INFO'),
    digest, trunks, depth,
    note: 'A structural pass proves the record is complete, not that the system obeys it.',
  };
}

// ---------- built-in checks ----------

const FIXED_TAGS = { 'INV-01': ['C'], 'INV-02': ['3A', 'A'], 'INV-03': ['I'], 'INV-04': ['Q'], 'INV-05': ['L'], 'INV-06': ['A'], 'INV-07': ['S'], 'INV-08': ['H: Actions'], 'INV-09': ['H: Health'] };
const lines = (rec, re) => { const out = []; for (let i = rec.bodyFrom; i < rec.lines.length; i++) { if (rec.fenced.has(i)) continue; const m = rec.lines[i].match(re); if (m) out.push({ n: i + 1, m }); } return out; };
const hasSource = s => EVIDENCE.test(s) || /\s[—–-]\s+\S/.test(s) || /\b(source|evidence|record):/i.test(s);

const BUILTIN = {
  versions_real(rec, r, add, depth, ctx) {
    const builds = ctx && ctx.builds;
    if (!builds) return add('I', r.id, null, 'No list of published builds was given, so versions and pins were not checked.', '');
    const vn = kid(rec.root, 'asha_version'); const av = val(vn);
    const known = [...new Set(Object.values(builds).map(b => b.asha_version))];
    const avNum = (av.match(/^\d+\.\d+\.\d+/) || [''])[0];
    if (av && !isPlaceholder(av) && !known.includes(avNum))
      add(r.level, r.id, vn.line, `asha_version says "${short(av)}", and the published versions are: ${known.join(', ')}.`, 'Copy asha_version from the template you filled in. Never write it by hand.');
    const bn = kid(rec.root, 'asha_build'); const ab = val(bn).split(/\s+/)[0];   // a date: not first(), which reads words
    if (!ab || isPlaceholder(val(bn))) return add('W', r.id, null, 'The record has no build stamp, so it is read as an earlier build, and its trunk versions and pins cannot be checked.', 'Copy asha_build from the template you filled in.');
    const build = builds[ab];
    if (!build) return add(r.level, r.id, bn.line, `asha_build says ${ab}, which is not a published build. Published builds: ${Object.keys(builds).join(', ')}.`, 'Copy asha_build from the template you filled in. Never write it by hand.');
    const pn = kid(rec.root, 'trunk_pins');
    if (!pn) return;
    if (!pn.kids.length) {
      if (isUnknown(val(pn))) add('I', r.id, pn.line, `trunk_pins says UNKNOWN. Copy them from the template of build ${ab}, so they can be checked.`, '');
      return;
    }
    for (const p of pn.kids) {
      const want = build.trunks[p.k];
      const [ver, , hash] = val(p).replace(' sha256:', ' sha256: ').split(/\s+/);
      if (!want) { add(r.level, r.id, p.line, `trunk_pins lists "${p.k}", which build ${ab} does not have.`, 'Remove it, or fix the name.'); continue; }
      if (ver !== want.version) add(r.level, r.id, p.line, `trunk_pins says ${p.k} ${ver}, but build ${ab} has ${p.k} ${want.version}.`, 'Copy the pins from the template of the build you filled in. Never write a version by hand.');
      else if ((hash || '') !== want.sha256) add(r.level, r.id, p.line, `The ${p.k} pin does not match build ${ab}'s pin.`, 'Pins are copied from the template, never computed or written by hand. Copy it again.');
    }
  },
  core_invariants(rec, r, add, depth) {
    const defs = {};
    // A definition is the id followed by its tag or a colon; a range such as "INV-01 … INV-09" is not.
    for (const x of lines(rec, /^\s*(?:[-*]\s*|\|\s*)(INV-0[1-9])\b(?=\s*[:(])(.*)$/)) (defs[x.m[1]] = defs[x.m[1]] || []).push(x);
    const need = depth === 'first_pass' ? ['INV-02', 'INV-08'] : Object.keys(FIXED_TAGS);
    const missing = need.filter(id => !defs[id]);
    if (missing.length) add(r.level, r.id, null,
      missing.length === 1 ? `Invariant ${missing[0]} is missing.` : `${missing.length} of the fixed invariants are missing: ${ranges(missing)}.`,
      'INV-01 to INV-09 are fixed and always present. If one does not apply, keep the line and mark it N/A with a reason, or UNKNOWN.');
    for (const [id, list] of Object.entries(defs)) {
      if (list.length > 1) add(r.level, r.id, list[1].n, `${id} is defined ${list.length} times (lines ${list.map(x => x.n).join(', ')}).`, 'Each fixed invariant appears once. Your own extra promises start at INV-10.');
      const tag = (list[0].m[2].match(/\(([^)]+)\)/) || [])[1];
      if (!tag) { if (!/\b(N\/A|UNKNOWN)\b/.test(list[0].m[2])) add('W', r.id, list[0].n, `${id} has no lens tag.`, `Tag it (${FIXED_TAGS[id][0]}).`); continue; }
      if (!FIXED_TAGS[id].includes(tag.trim())) add(r.level, r.id, list[0].n,
        `${id} is tagged (${tag.trim()}), but ${id} is the (${FIXED_TAGS[id][0]}) promise. It looks renumbered.`,
        'INV-01 to INV-09 are fixed: never renumber them. Put the promise back under its own number, and number your own promises from INV-10.');
    }
  },
  closed_at_source(rec, r, add, depth, ctx) {
    for (const x of lines(rec, /^\s*-\s*Closed at:\s*(.*)$/)) {
      const v = x.m[1].trim();
      if (!v || isPlaceholder(v) || isUnknown(v) || /^N\/A\b/.test(v)) continue;
      if (ctx && ctx.mode === 'describe') add(r.level, r.id, x.n, `Closed at is filled in, and this is a describe record. A describe is never closed: nothing was executed.`, 'Leave Closed at empty, or N/A with that reason.');
      else if (!hasSource(v)) add(r.level, r.id, x.n, `Closed at says "${short(v)}", with no source.`, 'Name the record that shows it closed (a footnote, a link or a reference), or leave it empty.');
    }
  },
  event_ticks_source(rec, r, add) {
    const bare = lines(rec, /^\s*-\s*\[[xX]\]\s*(.*)$/).filter(x => !hasSource(x.m[1]));
    if (bare.length) add(r.level, r.id, bare[0].n,
      bare.length === 1 ? 'A ticked event class does not say where its record is.' : `${bare.length} ticked event classes do not say where their record is (lines ${bare.map(x => x.n).join(', ')}).`,
      'After each tick, name the record: a footnote, a link, or a source after a dash. If you have not seen the record, leave the box empty.');
  },
  low_risk_exits(rec, r, add) {
    const b = find(rec.root, 'social_value'); if (!b) return;
    const gates = kid(b, 'gates'); const lr = kid(b, 'low_risk');
    for (const [name, why] of exitsOf(rec)) {
      const g = kid(gates, name); const s = g ? first(val(kid(g, 'status'))) : '';
      if (['fail', 'partial'].includes(s)) add(r.level, r.id, g.line,
        `low_risk says ${why}, which takes ${GATE_NO[name]} ${name} out, but ${GATE_NO[name]} is ${s}.`,
        'One of them is wrong. Fix the exit, or the gate.');
    }
    const kind = first(val(kid(b, 'product_kind')));
    if (lr && first(val(kid(lr, 'public_data_only'))) === 'yes' && ['physical', 'device'].includes(kind)) add('W', r.id, lr.line,
      `public_data_only is yes, but the product is ${kind}, so G14 custody still applies.`, 'Answer G14 for the physical stock.');
  },
  fva_total(rec, r, add) {
    const b = find(rec.root, 'field_values'); if (!b) return;
    const ver = val(kid(b, 'fva_version')).match(/\d+\.\d+/)?.[0];
    const tn = kid(b, 'total'); const tot = val(tn);
    if (!tot || isPlaceholder(tot) || isUnknown(tot)) return;
    const m = tot.match(/^(\d+(?:\.\d+)?)\s*\/\s*(\d+)/);
    if (!m) return add(r.level, r.id, tn.line, `field_values → total says "${short(tot)}".`, 'Write it as score/maximum, for example 62/90, or write UNKNOWN.');
    const max = FVA_MAX[ver];
    if (!max) return add(r.level, r.id, tn.line, `fva_version says "${ver}". Only FVA 0.1 (out of 75) and 0.2 (out of 90) are known.`, 'Fix fva_version.');
    if (+m[2] !== max) add(r.level, r.id, tn.line, `The total is out of ${m[2]}, but FVA ${ver} is scored out of ${max}.`, `Copy the total from the FVA ${ver} export. Never compare totals across versions.`);
    if (+m[1] > +m[2]) add(r.level, r.id, tn.line, `The total ${m[1]} is more than its maximum ${m[2]}.`, 'Copy the total from the FVA export.');
  },
  fva_ids(rec, r, add) {
    const b = find(rec.root, 'field_values'); if (!b) return;
    const ver = val(kid(b, 'fva_version')).match(/\d+\.\d+/)?.[0];
    const top = FVA_IDS[ver]; if (!top) return;
    for (let i = b.line - 1; i < spanEnd(b); i++) {
      const l = stripComment(rec.lines[i]);
      for (const m of l.matchAll(/V[·.\-]?(\d{1,2})\b/g)) {
        const id = +m[1];
        if (id < 1 || id > top) add(r.level, r.id, i + 1, `V·${m[1]} doesn't exist in FVA ${ver}, which runs V·01 to V·${top}.`, 'Remove it, or fix fva_version.');
        else if (id >= 16 && !l.includes('instrument')) add(r.level, r.id, i + 1, `V·${m[1]} is used without the word "instrument".`, 'V·16 to V·18 are an instrument extension of FVA 0.2. Add the word "instrument" to that line, or remove the id.');
      }
    }
  },
  same_text(rec, r, add) {
    const re = new RegExp(`\\(${esc(r.tag)}:\\s*([^)]+)\\)\\s*(.*)$`);
    const seen = new Map();
    for (let i = rec.bodyFrom; i < rec.lines.length; i++) {
      if (rec.fenced.has(i)) continue;
      const m = stripCode(rec.lines[i]).match(re);
      if (!m || /[<…]/.test(m[1]) || !m[2].trim()) continue;
      const key = norm(m[2].replace(/\[\^\w+\]/g, ''));
      if (key.length < 12) continue;
      const prev = seen.get(key);
      if (prev && prev.name !== m[1].trim()) add(r.level, r.id, i + 1,
        `The same observation appears under ${prev.name} (line ${prev.line}) and ${m[1].trim()}: "${short(m[2].trim())}".`,
        'Keep it once, under the primitive it answers most directly.');
      else if (!prev) seen.set(key, { name: m[1].trim(), line: i + 1 });
    }
  },
  sv_verdict(rec, r, add, depth) {
    const b = find(rec.root, 'social_value'); if (!b) return;
    const vn = kid(b, 'verdict'); const verdict = first(val(vn));
    if (!verdict || isPlaceholder(val(vn))) return;
    if (depth === 'first_pass' && verdict === 'pass') return add(r.level, r.id, vn.line,
      "This is a first pass, and a first pass can't give a pass: a pass needs every gate.",
      'Change the verdict to UNKNOWN (or fail, if a gate failed), or set depth: full and answer every gate.');
    const gates = kid(b, 'gates');
    const gl = g => `${GATE_NO[g.k] || ''} ${g.k}`.trim();
    const gateList = gates ? gates.kids.filter(g => g.k) : [];
    const st = g => { const v = val(kid(g, 'status')); return isPlaceholder(v) ? '' : (isUnknown(v) ? 'UNKNOWN' : first(v)); };
    const failing = gateList.filter(g => ['fail', 'partial'].includes(st(g)));
    const E = (line, what, fix) => add(r.level, r.id, line, what, fix);

    const noTier = failing.filter(g => !TIERS.includes(first(val(kid(g, 'tier')))));
    if (noTier.length) E(noTier[0].line,
      noTier.length === 1 ? `${gl(noTier[0])} is ${st(noTier[0])}, but names no tier.` : `${noTier.length} failing or partial gates name no tier: ${noTier.map(g => GATE_NO[g.k] || g.k).join(', ')}.`,
      'Give each one tier: conflict, clearance or flow. Conflict: direct or irreversible harm, or harm to others. Clearance: time or margin a person needs. Flow: efficiency or cost.');

    const exits = exitsOf(rec);
    if (verdict === 'pass') {
      for (const name of Object.keys(GATE_NO)) {
        if (exits.has(name)) continue;
        const g = kid(gates, name);
        const s = g ? st(g) : '';
        if (s === 'pass' || s === 'N/A') continue;
        E(g ? g.line : vn.line, `The verdict is pass, but ${GATE_NO[name]} ${name} is ${s || 'not filled in'}.`,
          'A pass needs every gate to pass (or be N/A with a reason). Fix the gate, or change the verdict. UNKNOWN never counts as a pass.');
      }
    }

    const benefit = kid(b, 'benefit');
    const claimed = val(kid(benefit, 'claimed'));
    const benefitUnknown = !benefit || isPlaceholder(claimed) || isUnknown(claimed);

    if (verdict === 'fail' && benefitUnknown) E(vn.line, 'The verdict is fail, but the benefit is not recorded.',
      'ASHA blocks only after the benefit is weighed (INV-SV-07). Record the benefit, or change the verdict to UNKNOWN.');

    if (verdict === 'accepted_with_benefit') {
      const ev = val(kid(benefit, 'evidence'));
      if (benefitUnknown || isPlaceholder(ev) || isUnknown(ev)) E(vn.line, 'The verdict is accepted_with_benefit, but there is no evidence for the benefit.',
        'Add the benefit and its evidence under benefit, or change the verdict.');
      for (const g of failing) if (first(val(kid(g, 'tier'))) === 'conflict') E(g.line,
        `${gl(g)} failed at tier conflict. A conflict-tier failure blocks, whatever the benefit.`,
        'Fix the gate, or change the verdict to fail.');
      const rb = kid(b, 'risk_benefit');
      const persp = (kid(rb, 'perspectives') || { kids: [] }).kids;
      const judged = persp.map(p => ({ p, who: val(kid(p, 'perspective')) || 'one', j: first(val(kid(p, 'judgement'))) }));
      if (!judged.some(x => x.j === 'benefit_outweighs')) E(rb ? rb.line : vn.line,
        'The verdict is accepted_with_benefit, but no perspective judges that the benefit outweighs the harm.',
        'Record each perspective, with its judgement and who attests it.');
      if (first(val(kid(rb, 'contested'))) === 'yes') for (const x of judged) if (x.j !== 'benefit_outweighs') E(x.p.line,
        `The benefit is contested, and the "${short(x.who, 40)}" view does not judge benefit_outweighs.`,
        'When a benefit is contested, every view must judge benefit_outweighs, each attested by someone who can speak for it. Otherwise the verdict is fail.');

      const plist = kid(kid(gates, 'harmed_parties'), 'parties');
      const parties = (plist || { kids: [] }).kids
        .map(p => ({ name: val(kid(p, 'party')), consented: first(val(kid(p, 'consented'))) })).filter(p => p.name);
      for (const g of failing) {
        const on = listOf(kid(g, 'harm_falls_on'));
        if (!on.length) { E(g.line, `${gl(g)} is ${st(g)}, but doesn't say whose harm it is.`, 'Add harm_falls_on: [the parties from G1 who bear this harm].'); continue; }
        for (const who of on) {
          const p = parties.find(x => norm(x.name).includes(norm(who)) || norm(who).includes(norm(x.name)));
          if (!p) add('W', r.id, g.line, `${gl(g)} says its harm falls on "${short(who, 40)}", and G1 lists no such party.`, 'Use the party names from G1 harmed_parties, or add the party to G1.');
          else if (['no', 'none_possible'].includes(p.consented)) E(g.line,
            `${gl(g)} is ${st(g)}, and its harm falls on ${p.name}, who did not consent.`,
            "accepted_with_benefit can't stand when a failing harm falls on people who didn't consent. Fix the gate, or change the verdict to fail.");
        }
      }
    }
  },
};
