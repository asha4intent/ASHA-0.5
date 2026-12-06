#!/usr/bin/env node
// review.mjs: run the ASHA Reviewer on a filled record, from the command line.
// © 2026 Srinivasa M. Kasturi — CC BY 4.0 (text) · Apache-2.0 (code) — linkedin.com/in/skasturi · Excavated with AI
//
// Usage
//   node tools/review.mjs RECORD.md            plain-language findings; exit 1 if any ERROR
//   node tools/review.mjs RECORD.md --json     the same, as JSON
//   node tools/review.mjs RECORD.md --digest   print the answers digest to record at attestation
//
// Reads files only. No network. The engine is engine/review.mjs, shared with the ASHA SPA.
import { readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { review, score, digestOf } from '../engine/review.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');

export function loadRules(dir = join(ROOT, 'rules')) {
  const byTrunk = {};
  for (const f of readdirSync(dir).filter(f => f.endsWith('.jsonl'))) {
    byTrunk[f.replace(/\.jsonl$/, '')] = readFileSync(join(dir, f), 'utf8').split('\n').filter(l => l.trim()).map(l => JSON.parse(l));
  }
  return byTrunk;
}

export function loadBuilds(file = join(ROOT, 'rules', 'builds.json')) {
  try { return JSON.parse(readFileSync(file, 'utf8')); } catch { return null; }
}

async function main() {
  const args = process.argv.slice(2);
  const file = args.find(a => !a.startsWith('--'));
  if (!file) { console.error('Usage: node tools/review.mjs RECORD.md [--json | --digest]'); process.exit(2); }
  const text = readFileSync(file, 'utf8');
  if (args.includes('--digest')) { console.log(await digestOf(text)); return; }
  const opts = { rulesByTrunk: loadRules(), template: readFileSync(join(ROOT, 'ASHA_intent.md'), 'utf8'), builds: loadBuilds() };
  const res = await review(text, opts);
  const sc = score(text, opts);
  if (args.includes('--json')) { console.log(JSON.stringify({ ...res, scores: sc }, null, 2)); }
  else {
    for (const f of res.findings) {
      console.log(`${f.level.padEnd(7)} ${f.line ? 'line ' + f.line + ' · ' : ''}${f.what}`);
      if (f.fix) console.log(`        → ${f.fix}  (${f.rule})`);
      else console.log(`        (${f.rule})`);
    }
    console.log(`\n${res.errors} error(s), ${res.warnings} warning(s), ${res.infos} note(s). Trunks: ${res.trunks.join(', ') || 'none listed'}.`);
    const depthName = sc.depth === 'first_pass' ? 'first pass' : 'full pass';
    console.log(`\nScores (0–5, ${depthName}):`);
    for (const p of sc.parts) console.log(`  ${p.label.padEnd(32)} ${p.score == null ? '  –' : p.score.toFixed(1).padStart(4)}   coverage ${p.coverage == null ? '–' : p.coverage + '%'} (${p.answered}/${p.asked})`);
    console.log(`  ${'Tree'.padEnd(32)} ${sc.tree == null ? '  –' : sc.tree.toFixed(1).padStart(4)}   weakest: ${sc.weakest ? sc.weakest.label + ' ' + sc.weakest.score.toFixed(1) : '–'}`);
    console.log(sc.note);
    console.log(res.note);
  }
  process.exit(res.errors ? 1 : 0);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main();
