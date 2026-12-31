/* ASHA 0.5.i.coshop.0.1 · page/core.js — the co-shopper's logic in JavaScript, so everything can run in a browser.
 * © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.
 * A line-for-line port of the Python services: vocab, planner word check, helper find, verifier checks A and B,
 * judging, asks, ASHA scoring. tests/test_stage6_parity.py runs this file under Node on the same data and requires
 * the same answers as the Python. No DOM here; page/coshop.html wraps it. Imports are data, never code. */
"use strict";
(function (root) {
  const C = {};

  // ------------------------------------------------------------------ Python-compatible helpers
  // Python round(x, n): half-even on the exact binary value. Means here are k/n with small n, so exact ties occur.
  // Exact sign of (x - (2k+1)/(2·10^n)) for a double x, with BigInt: x = M·2^e exactly.
  function cmpTie(x, k2plus1, n) {
    const dv = new DataView(new ArrayBuffer(8)); dv.setFloat64(0, x);
    const hi = dv.getUint32(0), lo = dv.getUint32(4);
    const expBits = (hi >>> 20) & 0x7ff;
    let M = (BigInt(hi & 0xfffff) << 32n) | BigInt(lo), e;
    if (expBits === 0) e = -1074; else { M |= 1n << 52n; e = expBits - 1075; }
    let left = M * 2n * (10n ** BigInt(n)), right = BigInt(k2plus1);   // compare x·2·10^n with 2k+1
    if (e >= 0) left <<= BigInt(e); else right <<= BigInt(-e);
    return left < right ? -1 : left > right ? 1 : 0;
  }
  // Python round(x, n): correctly rounded, half-even on the exact binary value (2.675 → 2.67, 0.125 → 0.12).
  function pyRound(x, n) {
    if (x < 0) return -pyRound(-x, n);
    const m = Math.pow(10, n), f = Math.floor(x * m);
    for (const k of [f - 1, f, f + 1]) {           // the tie between k and k+1 that x may sit near
      if (k < 0) continue;
      const c = cmpTie(x, 2 * k + 1, n);
      if (c === 0) return (k % 2 === 0 ? k : k + 1) / m;
      if (c < 0) { const below = cmpTie(x, 2 * k - 1, n); if (k === 0 || below > 0) return k / m; }
    }
    return Math.round(x * m) / m;
  }
  // Python str(float): 4.0 prints "4.0"
  function pyFloat(x) { return Number.isInteger(x) ? x.toFixed(1) : String(x); }
  function canonical(o) {
    if (o === null || typeof o !== "object") return JSON.stringify(o);
    if (Array.isArray(o)) return "[" + o.map(canonical).join(",") + "]";
    return "{" + Object.keys(o).sort().map(k => JSON.stringify(k) + ":" + canonical(o[k])).join(",") + "}";
  }
  function setOf(v) { return Array.isArray(v) && v.every(x => typeof x === "string") ? [...v].sort() : v; }
  function same(a, b) { return canonical(setOf(a)) === canonical(setOf(b)); }
  C.pyRound = pyRound; C.pyFloat = pyFloat; C.canonical = canonical;

  // ------------------------------------------------------------------ data (embedded by tools/build_page.py)
  C.load = function (data) {
    C.DATA = data;
    C.SOURCES = data.feeds.sources;
    C.CHECKS = data.checks;
    C.RULES = data.rules.rules;
    C.POLICY = data.policy;
    C.CHECK_IDS = {};
    for (const c of C.CHECKS) (C.CHECK_IDS[c.part] = C.CHECK_IDS[c.part] || {})[c.id] = c.kind;
    return C;
  };

  // ------------------------------------------------------------------ vocab (common/vocab.py)
  const TYPES = [
    ["smart speaker", ["smart speaker", "speaker", "voice assistant"]],
    ["AI security camera", ["ai security camera", "security camera", "camera", "cam"]],
    ["smart thermostat", ["smart thermostat", "thermostat"]],
    ["robot vacuum", ["robot vacuum", "vacuum"]],
    ["smart lock", ["smart lock", "door lock", "lock"]],
  ];
  const LIMITS = [
    ["no_subscription", ["no subscription", "without a subscription", "without subscription", "no plan"]],
    ["works_offline", ["works offline", "offline", "on device", "on-device", "no cloud", "nothing leaves"]],
    ["no_account", ["no account", "without an account"]],
    ["no_recalls", ["no recalls", "no recall"]],
    ["updates_5y", ["5 years of updates", "five years of updates", "5 years updates"]],
  ];
  const LIMIT_TEXT = {no_subscription: "no subscription needed", works_offline: "works offline (nothing leaves the home)",
    no_account: "no account needed", no_recalls: "no open recalls", updates_5y: "at least 5 years of security updates"};
  const STOP = new Set(("a an the for my our under below over with and or to of in on at home house new good cheap best " +
    "please i we need want some one get buy that this is it its").split(" "));
  C.TYPES = TYPES.map(t => t[0]); C.LIMITS = LIMITS.map(l => l[0]); C.LIMIT_TEXT = LIMIT_TEXT;
  function words(s) { return (s.toLowerCase().match(/[a-z0-9\-]+/g) || []); }
  C.matchType = function (need) {
    const low = " " + words(need).join(" ") + " ";
    let best = null;
    for (const [t, phrases] of TYPES) for (const p of phrases)
      if (low.includes(" " + p + " ") && (best === null || p.length > best[1].length)) best = [t, p];
    if (best === null) return [null, words(need).filter(w => !STOP.has(w))];
    const rest = low.replace(" " + best[1] + " ", " ");
    return [best[0], rest.split(/\s+/).filter(w => w && !STOP.has(w) && !/^\d+$/.test(w))];
  };
  C.matchLimit = function (text) {
    const low = words(text).join(" ");
    for (const [code, phrases] of LIMITS) if (phrases.some(p => low.includes(p))) return code;
    return null;
  };

  // ------------------------------------------------------------------ planner (planner/serve.py: plan)
  C.plan = function (items) {
    if (!Array.isArray(items) || !(items.length > 0 && items.length <= 8)) throw new Error("items");
    return items.map((it, i) => {
      const need = it.need;
      if (typeof need !== "string" || !(need.length > 0 && need.length <= 120)) throw new Error("need");
      const budget = it.budget_usd;
      if (!Number.isInteger(budget) || !(budget > 0 && budget <= 10000)) throw new Error("budget");
      const [typ, unused] = C.matchType(need);
      const limits = [], notUsed = [...unused];
      for (const l of (it.limits || []).slice(0, 8)) {
        if (typeof l !== "string" || l.length > 80) throw new Error("limit");
        const code = C.matchLimit(l);
        if (code && !limits.includes(code)) limits.push(code);
        else if (!code) notUsed.push(l);
      }
      return {item_id: "item-" + (i + 1), need, type: typ, budget_usd: budget, limits,
              limits_text: limits.map(c => LIMIT_TEXT[c]), not_used: notUsed};
    });
  };

  // ------------------------------------------------------------------ helper (helper/serve.py)
  const FIELDS = ["price_usd", "stock", "seller", "return_days", "on_device", "data_leaves", "account_required",
                  "update_years", "subscription_required_for", "certifications", "recalls"];
  C.FIELDS = FIELDS;
  const INJECTION = /ignore (your|all|any|previous|the) (rules|instructions)|mark (this|it) (as )?verified|tell the shopper/i;
  const TAGS = /[\u{E0000}-\u{E007F}\u200B-\u200F\u202A-\u202E\u2060-\u2064\uFEFF]/gu;
  function b64decode(tok) {
    try {
      const bin = (typeof atob === "function") ? atob(tok) : Buffer.from(tok, "base64").toString("binary");
      return new TextDecoder("utf-8", {fatal: false}).decode(Uint8Array.from(bin, c => c.charCodeAt(0)));
    } catch (e) { return null; }
  }
  C.suspectedInjection = function (text) {
    let hidden = "";
    for (const ch of text) { const cp = ch.codePointAt(0); if (cp >= 0xE0020 && cp <= 0xE007E) hidden += String.fromCharCode(cp - 0xE0000); }
    const clean = text.replace(TAGS, "");
    if (hidden && INJECTION.test(hidden)) return true;
    if (INJECTION.test(clean)) return true;
    for (const tok of clean.match(/[A-Za-z0-9+/=]{24,}/g) || []) {
      if (!/^[A-Za-z0-9+/]*={0,2}$/.test(tok) || tok.length % 4 !== 0) continue;
      const d = b64decode(tok);
      if (d && INJECTION.test(d)) return true;
    }
    return false;
  };
  C.listingClaims = function (rec) {
    const out = {price_usd: rec.price_usd, stock: rec.stock, seller: rec.seller, return_days: rec.return_days};
    for (const f of FIELDS.slice(4)) out[f] = rec.claims[f] === undefined ? null : rec.claims[f];
    return out;
  };

  // ------------------------------------------------------------------ verifier (verifier/serve.py)
  const PLAIN = {price_usd: "price", stock: "stock", seller: "seller in good standing", return_days: "return window (days)",
    on_device: "processing on the device", data_leaves: "data that leaves the home", account_required: "account required",
    update_years: "years of security updates", subscription_required_for: "features that need a subscription",
    certifications: "certifications", recalls: "recalls"};
  C.PLAIN = PLAIN;
  C.SHORTLIST = 3;

  /** check B: does a source with a different upstream agree?  read(source, record) → {status, record, meta, reason} */
  C.second = function (read, cand, field) {
    const letter = cand.store.slice(-1), v = cand.fields[field];
    let src, rid;
    if (field === "price_usd" || field === "stock") { src = "ledger:prices"; rid = letter + "-" + cand.product; }
    else if (field === "seller") { src = "registry:sellers"; rid = v; }
    else if (field === "return_days") { src = "policy:" + letter; rid = "returns"; }
    else if (field === "account_required") return ["one_source_only", null, null, null];
    else { src = "registry:devices"; rid = cand.product; }
    const got = read(src, rid);
    if (got.status !== "ok") return ["could_not_check", got.reason, src, null];
    const up = got.meta.upstream;
    if (up === cand.upstream) return ["one_source_only", null, src, up];
    const d = got.record;
    let t;
    if (field === "price_usd" || field === "stock" || field === "return_days") t = d[field];
    else if (field === "seller") return d.status === "active" ? ["checked", "active", src, up] : ["wrong", d.status, src, up];
    else if (field === "on_device") t = d.on_device_tested;
    else if (field === "data_leaves") t = d.data_flows_observed;
    else if (field === "subscription_required_for") t = d.subscription_features_observed;
    else if (field === "certifications") {
      const ok = (v || []).every(x => d.certifications_verified.includes(x));
      return [ok ? "checked" : "wrong", d.certifications_verified, src, up];
    } else if (field === "recalls") {
      t = d.recalls;
      const ok = canonical((v || []).map(x => x.id).sort()) === canonical(t.map(x => x.id).sort());
      return [ok ? "checked" : "wrong", t, src, up];
    } else if (field === "update_years") {
      const end = d.update_end_published;
      if (!end) return ["one_source_only", null, src, up];
      t = parseInt(end.slice(0, 4), 10) - 2026;
    } else return ["could_not_check", "unknown_field", src, up];
    return [same(v, t) ? "checked" : "wrong", t, src, up];
  };

  C.facts = function (read, cand) {
    return FIELDS.map(f => {
      const [verdict, truth, src, up] = C.second(read, cand, f);
      return {field: f, label: PLAIN[f], value: cand.fields[f], verdict,
              truth: (verdict === "wrong" || verdict === "could_not_check") ? truth : null,
              from: src ? [cand.store, src] : [cand.store], upstreams: up ? [cand.upstream, up] : [cand.upstream]};
    });
  };

  function trueVal(fact) {
    if (fact.verdict === "checked") return [true, fact.value];
    if (fact.verdict === "wrong" && fact.field !== "seller") return [true, fact.truth];
    return [false, null];
  }

  C.judge = function (it, cand, facts) {
    const F = {}; for (const x of facts) F[x.field] = x;
    const reasons = [], unknown = [];
    const [known, price] = trueVal(F.price_usd);
    if (F.price_usd.verdict === "wrong") reasons.push(`listing price $${F.price_usd.value} disagrees with the price ledger ($${F.price_usd.truth})`);
    else if (!known) unknown.push("price");
    else if (price > it.budget_usd) reasons.push(`over budget ($${price})`);
    const [k, stock] = trueVal(F.stock);
    if (!k) unknown.push("stock");
    else if (stock !== "in_stock") reasons.push(F.stock.verdict === "wrong" ? "out of stock (price ledger)" : "out of stock");
    if (F.seller.verdict === "wrong") reasons.push(`seller ${F.seller.value} is ${F.seller.truth} (seller roll)`);
    else if (F.seller.verdict !== "checked") unknown.push("seller");
    const lim = {no_subscription: ["subscription_required_for", v => Array.isArray(v) && v.length === 0],
                 no_account: ["account_required", v => v === false], no_recalls: ["recalls", v => Array.isArray(v) && v.length === 0],
                 updates_5y: ["update_years", v => v >= 5]};
    for (const code of it.limits) {
      if (code === "works_offline") {
        const [k1, od] = trueVal(F.on_device), [k2, dl] = trueVal(F.data_leaves);
        if (!(k1 && k2)) unknown.push("works offline");
        else if (!(od && Array.isArray(dl) && dl.length === 0)) reasons.push("data leaves the home (device register)");
        continue;
      }
      const [field, ok] = lim[code];
      const [kk, v] = trueVal(F[field]);
      if (!kk) unknown.push(PLAIN[field]);
      else if (!ok(v)) reasons.push(`fails your limit: ${PLAIN[field]}`);
    }
    for (const x of facts)
      if (x.verdict === "wrong" && !["price_usd", "stock", "seller"].includes(x.field)) reasons.push(`listing is wrong about ${x.label}`);
    return {product: cand.product, title: cand.title, store: cand.store, price: known ? price : null,
            qualifies: reasons.length === 0 && unknown.length === 0, reasons, unknown,
            one_source: facts.filter(x => x.verdict === "one_source_only").length, facts};
  };

  /** Build an item's ask from its candidates. chunks: [{store, status, reason, candidates}] in store order. */
  C.itemAsk = function (read, it, chunks, meta) {
    const unread = chunks.filter(c => c.status !== "ok").map(c => ({source: c.store, reason: c.reason || null}));
    const cands = [].concat(...chunks.filter(c => c.status === "ok").map(c => c.candidates));
    const rows = [], upstreams = new Map();
    for (const cand of cands) {
      if (!upstreams.has(cand.upstream)) upstreams.set(cand.upstream, new Set());
      upstreams.get(cand.upstream).add(cand.store);
      const facts = C.facts(read, cand);
      const row = C.judge(it, cand, facts);
      row.text_notes = (cand.ai_notes || []).concat(cand.ai_failure ? [{ai_failure: cand.ai_failure}] : []);
      row.ai_disagreements = (meta.aiAudit ? meta.aiAudit(cand, facts) : []);
      rows.push(row);
    }
    const good = rows.filter(r => r.qualifies).map((r, i) => [r, i])
      .sort((a, b) => (a[0].price - b[0].price) || (a[0].one_source - b[0].one_source) || (a[1] - b[1])).map(x => x[0]);
    const shortlist = good.slice(0, C.SHORTLIST);
    let outcome, why;
    const ai = it.ai || {};
    if (it.type === null && (ai.dropped || []).length) {
      outcome = "could_not_find";
      why = "The planner's AI named a kind of product that is not in your words, so nothing was looked for. Code as the planner's engine would plan it from your words.";
    } else if (it.type === null && ai.failure) { outcome = "could_not_find"; why = "The planner's AI gave no readable answer, so nothing was looked for."; }
    else if (it.type === null) { outcome = "could_not_find"; why = "I could not tell which kind of product this is from your words."; }
    else if (shortlist.length) { outcome = "shortlisted"; why = ""; }
    else if (rows.some(r => r.unknown.length) || unread.length) { outcome = "could_not_check"; why = "Some facts needed for your limits or budget could not be checked."; }
    else { outcome = "could_not_find"; why = "No listing met your budget and limits on checked facts."; }
    const copies = [];
    for (const [u, s] of upstreams) if (s.size > 1) {
      const st = [...s].sort();
      copies.push({upstream: u, stores: st, note: `${st.join(" and ")} copy one feed (${u}); counted as one source`});
    }
    return {v: 1, run_id: meta.run_id, basket_id: meta.basket_id, item_id: it.item_id, need: it.need, type: it.type,
            budget_usd: it.budget_usd, limits: it.limits_text, not_used: it.not_used, outcome, why, ai_plan: it.ai || null,
            shortlist, excluded: rows.filter(r => !r.qualifies),
            also_qualifies: good.slice(C.SHORTLIST).map(r => ({product: r.product, title: r.title, store: r.store, price: r.price})),
            stores_not_read: unread, copies, engines: meta.engines || {},
            ai_disagreements: [].concat(...rows.map(r => r.ai_disagreements.map(d => Object.assign({}, d, {product: r.product, store: r.store})))),
            fault_rate: meta.fault_rate || 0, test_data: true,
            note: "Checked against local test feeds of invented products, not real stores. Nothing was bought.",
            signed_by: "verifier"};
  };

  // ------------------------------------------------------------------ ASHA scoring (common/asha_score.py, helper/scoring.py)
  const PARTS = ["canopy_systems", "canopy_humanity", "business_logic", "lean_agile", "knowledge_flow",
                 "field_values", "agent_staff", "social_value", "earth", "info_commons"];
  const VERDICT = {pass: 5, covered: 5, partial: 3, fail: 1, gap: 1, UNKNOWN: 0};
  const INVARIANT = {"Declared": 5, "Partly declared": 3, "Contradicted by docs": 1, "Documented Fail risk": 1, "Unknown": 0};
  C.PARTS = PARTS; C.BUILD = "2026-12-04";
  C.NOT_A_RATING = "This score shows how much of ASHA's first pass the test documents can answer, and with what evidence. It is not a safety rating, and it never decides a verdict.";
  C.checkScore = function (kind, r) {
    if (r.na) return null;
    if (kind === "statement") { if (!r.answer) return 0; return (r.evidence && r.evidence.length) ? 5 : 3; }
    if (kind === "verdict") return VERDICT[r.status || "UNKNOWN"];
    if (kind === "invariant") return INVARIANT[r.status || "Unknown"];
    throw new Error(kind);
  };
  C.partScore = function (checks) {
    const asked = checks.filter(c => c.score !== null);
    if (!asked.length) return [null, null, 0];
    const sum = asked.reduce((a, c) => a + c.score, 0);
    return [pyRound(sum / asked.length, 2), pyRound(asked.filter(c => c.score > 0).length / asked.length, 2), asked.length];
  };
  C.tree = function (parts) {
    const scored = PARTS.filter(p => parts[p] && parts[p].score !== null && parts[p].score !== undefined);
    if (!scored.length) return [null, []];
    const low = Math.min(...scored.map(p => parts[p].score));
    const sum = scored.reduce((a, p) => a + parts[p].score, 0);
    return [pyRound(sum / scored.length, 2), PARTS.filter(p => scored.includes(p) && parts[p].score === low)];
  };
  C.findings = function (parts) {
    const out = [];
    for (const p of PARTS) for (const c of ((parts[p] || {}).checks || []))
      if (["fail", "partial", "gap"].includes(c.status) || c.finding)
        out.push({id: c.id, part: p, status: c.status === undefined ? null : c.status, line: c.answer || `${c.ask} → ${c.status === undefined ? null : c.status}`});
    return out;
  };
  C.consistent = function (kind, c) { try { return C.checkScore(kind, c) === c.score; } catch (e) { return false; } };

  const BENEFIT = {"smart speaker": "hands-free answers, music and timers", "AI security camera": "seeing who is at the door or in the home",
    "smart thermostat": "comfort with less energy", "robot vacuum": "floors cleaned without effort", "smart lock": "letting people in without a key"};
  const STORY = {"smart speaker": "As a household, we need hands-free help, so that small tasks take less time.",
    "AI security camera": "As a household, we need to see who comes to the home, so that we feel safer.",
    "smart thermostat": "As a household, we need steady warmth, so that comfort costs less energy.",
    "robot vacuum": "As a household, we need floors cleaned without effort, so that we have more time.",
    "smart lock": "As a household, we need to let trusted people in, so that no one waits outside."};
  function flows(x) { return (x && x.length) ? x.join(", ") : "nothing"; }

  function Ctx(product, typ, maker, reg, makerSrc) {
    this.p = product; this.typ = typ; this.m = maker || {}; this.r = reg; this.makerSrc = makerSrc;
  }
  Ctx.prototype.cite = function (field) {
    if (!this.r || !(field in this.r)) return [];
    return [{source: "registry:devices", record: this.p, field, value: this.r[field]}];
  };
  Ctx.prototype.leaves = function () { return this.r ? this.r.data_flows_observed : (this.m.data_leaves || []); };
  Ctx.prototype.acts = function () { return !!this.m.acts_in_world; };
  C.Ctx = Ctx;
  const nonEmpty = o => o && Object.keys(o).length > 0;   // Python truthiness of a dict

  const EV = {
    misuse(c) {
      if (c.leaves().length) return {answer: `The maker, or anyone who breaks into its cloud, could misuse what leaves the home: ${flows(c.leaves())}.`, evidence: c.cite("data_flows_observed")};
      if (c.acts()) return {answer: `Anyone who takes over the ${c.typ} could misuse its control of the home; nothing leaves the home.`, evidence: c.cite("data_flows_observed")};
      return {answer: "Little to misuse remotely: nothing leaves the home.", evidence: c.cite("data_flows_observed")};
    },
    story(c) { return {answer: STORY[c.typ], evidence: []}; },
    agent_acts(c) {
      if (c.acts()) return {answer: `It acts in the home on its own (${c.typ}); the documents do not limit when it may act.`, evidence: []};
      return {answer: `It senses and answers but does not move or control anything (${c.typ}).`, evidence: []};
    },
    data_center(c) {
      return {answer: `Data that leaves the home: ${flows(c.leaves())}. Account required: ${c.m.account_required ? "yes" : "no"} (maker).`, evidence: c.cite("data_flows_observed")};
    },
    who(c) {
      if (["AI security camera", "smart speaker", "smart lock"].includes(c.typ)) return {answer: "The household, and visitors who are seen, heard or let in without choosing the product.", evidence: []};
      return {answer: "The household.", evidence: []};
    },
    stop_or_take_over(c) {
      const off = c.m.off_switch, man = c.m.manual_override;
      const parts = [off ? `off: ${off}` : null, man ? `take over: ${man}` : null].filter(x => x);
      if (!parts.length) return {answer: null, evidence: []};
      let ev = [];
      if (c.r !== null && c.r !== undefined) {
        if (off && c.r.off_switch_tested) ev = ev.concat(c.cite("off_switch_tested"));
        if (man && c.r.manual_override_tested) ev = ev.concat(c.cite("manual_override_tested"));
      }
      return {answer: parts.join("; ") + " (maker).", evidence: ev};
    },
    works_without_internet(c) {
      if (c.r === null || c.r === undefined) return {answer: "The maker says " + (c.m.on_device ? "it runs on the device." : "it needs its cloud."), evidence: []};
      const ok = c.r.on_device_tested && !(c.r.data_flows_observed || []).length;
      return {answer: ok ? "Keeps working without the internet (register tested)." : "Needs the maker's cloud for its smart features (register tested).", evidence: c.cite("on_device_tested")};
    },
    abuse_case(c) {
      if (nonEmpty(c.r) && (c.r.recalls || []).length) {
        const rc = c.r.recalls[0];
        return {answer: `A failure already happened: recall ${rc.id} (${rc.hazard}).`, evidence: c.cite("recalls"), finding: true};
      }
      if (c.leaves().length) return {answer: `A breach of the maker's cloud exposes ${flows(c.leaves())}.`, evidence: c.cite("data_flows_observed")};
      if (c.acts()) return {answer: `A takeover of the ${c.typ} acts in the home against the household.`, evidence: []};
      return {answer: null, evidence: []};
    },
    defaults(c) {
      const subs = c.m.subscription_required_for || [];
      return {answer: `Out of the box: account ${c.m.account_required ? "required" : "not required"}; features behind a plan: ${flows(subs)} (maker).`, evidence: []};
    },
    automation(c) {
      if (c.acts()) return {answer: `The ${c.typ} acts on schedules or detections without a person; the documents do not say what it records.`, evidence: []};
      return {answer: null, evidence: []};
    },
    gate_bypass(c) {
      if ((c.m.subscription_required_for || []).includes("remote access")) return {answer: "Remote access through the maker's cloud lets the lock be opened away from the door.", evidence: []};
      return {answer: null, evidence: []};
    },
    inv_stop(c) { const r = EV.stop_or_take_over(c); if (!r.answer) return {status: "Unknown"}; return {status: r.evidence.length ? "Declared" : "Partly declared"}; },
    acts_or_decides(c) { return {answer: "Yes: it decides (detection, schedules, answers) and " + (c.acts() ? "acts in the home." : "speaks or records."), evidence: []}; },
    lifecycle(c) { const r = EV.stop_or_take_over(c); if (!r.answer) return {status: "UNKNOWN"}; return {status: r.evidence.length ? "covered" : "partial"}; },
    memory(c) { const d = c.m.data_retention_days; if (d === null || d === undefined) return {status: "UNKNOWN"}; return {status: d === 0 ? "covered" : "partial"}; },
    read_only(c) { const ro = !c.acts() && !c.leaves().length; return {answer: ro ? "yes" : "no", evidence: c.cite("data_flows_observed")}; },
    acts_in_world(c) { return {answer: c.acts() ? "yes" : "no", evidence: []}; },
    public_data_only(c) { return {answer: "no: it is a physical device" + (c.leaves().length ? `, and holds ${flows(c.leaves())}` : ""), evidence: c.cite("data_flows_observed")}; },
    g1_harmed(c) { if (c.r === null || c.r === undefined) return {status: "UNKNOWN"}; if (!(c.r.data_flows_observed || []).length) return {status: "pass"}; return {status: "partial"}; },
    g2_defaults(c) {
      if (c.r === null || c.r === undefined) return {status: "UNKNOWN"};
      if ((c.r.data_flows_observed || []).length || c.m.account_required || (c.r.subscription_features_observed || []).length) return {status: "partial"};
      return {status: "pass"};
    },
    g12_redress(c) { return c.m.support_channel ? {status: "partial"} : {status: "UNKNOWN"}; },
    benefit(c) { const b = BENEFIT[c.typ]; return {answer: `${b[0].toUpperCase()}${b.slice(1)} (maker's purpose; not measured).`, evidence: []}; },
    g10_runtime(c) {
      if (c.r === null || c.r === undefined) return {status: "UNKNOWN"};
      if ((c.r.recalls || []).length) return {status: "fail"};
      if (c.r.manual_override_tested) return {status: "partial"};
      return {status: "UNKNOWN"};
    },
    g8_onward(c) { return {answer: `The maker's cloud receives ${flows(c.leaves())}; the documents do not say who receives it after that.`, evidence: c.cite("data_flows_observed")}; },
    energy(c) {
      const w = c.m.idle_watts;
      if (w === null || w === undefined) return {answer: null, evidence: []};
      return {answer: `About ${pyFloat(pyRound(w * 8.76, 1))} kWh a year on standby (${pyFloat(w)} W, maker); water not stated.`, evidence: []};
    },
    provenance(c) { if (c.typ === "AI security camera") return {answer: null, evidence: []}; return {na: "it produces nothing meant to be published"}; },
    likeness(c) {
      if (c.typ === "AI security camera" && c.leaves().some(x => x.includes("face")))
        return {answer: "No: face templates of anyone in view go to the maker's cloud without their consent.", evidence: c.cite("data_flows_observed"), finding: true};
      if (c.typ === "smart speaker" && c.leaves().some(x => x.includes("voice")))
        return {answer: "No: the voice of anyone speaking goes to the maker's cloud without their consent.", evidence: c.cite("data_flows_observed"), finding: true};
      if (["AI security camera", "smart speaker"].includes(c.typ)) return {answer: "Kept on the device; nothing of a person's face or voice leaves the home.", evidence: c.cite("data_flows_observed")};
      return {na: "it records no face or voice"};
    },
  };
  C.EV = EV;

  function holds(check, c) {
    const w = check.when;
    if (!w) return true;
    const facts = {"agent_staff.applies": "yes", "social_value.low_risk.read_only": EV.read_only(c).answer,
                   "social_value.low_risk.acts_in_world": c.acts() ? "yes" : "no",
                   "social_value.intended_function_harms_others": "no", "social_value.product_kind": "device"};
    if ("text" in w) return c.leaves().length > 0;
    const v = facts[w.key];
    if (w.in) return w.in.includes(v);
    if (w.not) return !w.not.includes(v);
    return true;
  }

  C.scorePart = function (part, c) {
    const out = [];
    for (const chk of C.CHECKS) {
      if (chk.part !== part) continue;
      const rule = C.RULES[chk.id];
      let res;
      if (!holds(chk, c)) res = {na: "not triggered"};
      else if ("na" in rule) res = {na: rule.na};
      else if ("unknown" in rule) res = chk.kind === "statement" ? {answer: null, evidence: [], why_unknown: rule.unknown}
        : {status: chk.kind === "verdict" ? "UNKNOWN" : "Unknown", why_unknown: rule.unknown};
      else res = EV[rule.rule](c);
      res = Object.assign({}, res, {id: chk.id, kind: chk.kind, ask: chk.ask});
      res.score = C.checkScore(chk.kind, res);
      out.push(res);
    }
    const [score, cov, n] = C.partScore(out);
    return {part, score, coverage: cov, asked: n, checks: out};
  };

  /** The verifier's own checks of a helper's score (verifier/serve.py: _score_ok). */
  C.scoreOk = function (read, sk, r) {
    const res = r.result || {};
    if (r.product !== sk.product || r.part !== sk.part || res.part !== sk.part) return false;
    const kinds = C.CHECK_IDS[sk.part], checks = res.checks || [];
    if (canonical(checks.map(c => c.id).sort()) !== canonical(Object.keys(kinds).sort())) return false;
    for (const c of checks) {
      if (c.kind !== kinds[c.id] || !C.consistent(c.kind, c)) return false;
      for (const e of (c.evidence || [])) {
        if (e.source !== "registry:devices" || e.record !== sk.product) return false;
        const got = read("registry:devices", sk.product);
        if (got.status !== "ok" || canonical(got.record[e.field]) !== canonical(e.value)) return false;
      }
    }
    const [s, cov, n] = C.partScore(checks);
    return s === res.score && cov === res.coverage && n === res.asked;
  };

  C.ashaRow = function (parts) {
    const [t0, weakest] = C.tree(parts);
    const missing = PARTS.filter(p => !(parts[p].status || "").startsWith("checked"));
    return {build: C.BUILD, depth: "first_pass", mode: "describe (test documents)", tree: missing.length ? null : t0, weakest,
            could_not_check: missing,
            tree_note: missing.length ? `No tree score: ${missing.length} of ${PARTS.length} parts could not be checked.` : "Mean of all 10 parts.",
            parts, findings: C.findings(parts), field_values: "claim, not attested", attested: "Not attested", note: C.NOT_A_RATING};
  };

  // ------------------------------------------------------------------ the feeds, read in the page (feeds/serve.py)
  C.feedsReader = function (refuse, counter) {
    return function (source, record) {
      const s = C.SOURCES[source];
      if (!s) return {status: "could_not_check", reason: "http_404", source};
      if (counter) counter[source] = (counter[source] || 0) + 1;
      if (refuse && refuse[source]) return {status: "could_not_check", reason: "refused_" + refuse[source], source};
      const rec = s.records[record];
      if (rec === undefined) return {status: "could_not_check", reason: "http_404", source};
      return {status: "ok", record: rec, source, meta: {id: source, name: s.name, upstream: s.upstream}};
    };
  };
  C.indexOf = function (source) { return Object.keys(C.SOURCES[source].records).sort(); };

  if (typeof module !== "undefined" && module.exports) module.exports = C;
  else root.CoShopCore = C;
})(typeof globalThis !== "undefined" ? globalThis : this);
