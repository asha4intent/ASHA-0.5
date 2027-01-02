// ASHA 0.5.i.coshop.0.1 · tests/js/run_parity.js — run the in-browser runtime under Node and print the asks as JSON.
// © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
// Usage: node tests/js/run_parity.js <repo root> '<options as JSON, or - to read them from stdin>'
const fs = require("fs"), path = require("path");
const root = process.argv[2], opts = JSON.parse(process.argv[3] === "-" ? fs.readFileSync(0, "utf8") : (process.argv[3] || "{}"));
const C = require(path.join(root, "page", "core.js"));
const R = require(path.join(root, "page", "runtime.js"));
C.load({feeds: JSON.parse(fs.readFileSync(path.join(root, "data/feeds/feeds.json"))),
        checks: fs.readFileSync(path.join(root, "data/asha/checks_build_2026-12-04.jsonl"), "utf8").trim().split("\n").map(JSON.parse),
        rules: JSON.parse(fs.readFileSync(path.join(root, "data/asha/product_rules.json"))),
        policy: JSON.parse(fs.readFileSync(path.join(root, "policy/guardian.json")))});
(async () => {
  if (opts.unit) {   // single functions, for unit parity
    const out = {};
    if (opts.unit === "plan") out.plan = C.plan(opts.items);
    if (opts.unit === "score") {
      const S = C.SOURCES; out.parts = {};
      for (const pid of opts.products) {
        const mk = Object.keys(S).find(m => m.startsWith("maker:") && pid in S[m].records);
        const m = S[mk].records[pid], r = S["registry:devices"].records[pid] || null;
        const c = new C.Ctx(pid, m.type, m, r, mk);
        out.parts[pid] = Object.fromEntries(C.PARTS.map(p => [p, C.scorePart(p, c)]));
      }
    }
    if (opts.unit === "injection") out.flags = opts.texts.map(C.suspectedInjection);
    if (opts.unit === "round") out.r = opts.xs.map(x => C.pyRound(x, 2));
    process.stdout.write(JSON.stringify(out)); return;
  }
  const run = await R.run(Object.assign({items: [], engines: {}}, opts));
  if (run.error) { process.stdout.write(JSON.stringify(run)); return; }
  const done = await run.done;
  const ok = [];
  for (const a of done.asks) ok.push(await R.verifyAsk(a, run.public_keys.verifier));
  process.stdout.write(JSON.stringify({asks: done.asks, engines: run.engines, sig_ok: ok, chain_ok: await R.verifyChain(done.events),
    events: done.events.length, reads: done.reads, seconds: done.seconds, messages: done.messages, killed: done.killed,
    event_sample: done.events.slice(0, 3)}));
})().catch(e => { process.stdout.write(JSON.stringify({error: String(e && e.stack || e)})); });
