/* ASHA 0.5.i.coshop.0.1 · page/app.js — the co-shopper page: in-browser runs, dashboard for the local services,
 * reader view, run journal, evidence. © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI.
 * Every value shown comes from data or a run: it is set as text, never as markup. Imports are data, never code. */
{
  const C = window.CoShopCore, R = window.CoShopRuntime;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s === null || s === undefined ? "" : s).replace(/[&<>"']/g, ch => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[ch]));
  const fmt = (v) => v === null || v === undefined ? "—" : Array.isArray(v) ? (v.length ? v.map(x => typeof x === "object" ? (x.id || JSON.stringify(x)) : x).join(", ") : "none")
    : typeof v === "boolean" ? (v ? "yes" : "no") : typeof v === "object" ? JSON.stringify(v) : String(v);
  const store = {get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
                 set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }};
  const AGENTS = ["planner", "helper-1", "helper-2", "helper-3", "helper-4", "verifier"];
  const ROLE = {planner: "splits your basket into small checks", verifier: "checks every claim a second way; the only one who says done",
                guardian: "decides whether each call is allowed", warden: "can stop everything", log: "keeps hash-only, signed evidence"};
  const PAGE_VERSION = R.VERSION;
  const JOURNAL_KEY = "coshop.journal.v1", PREFS_KEY = "coshop.prefs.v1", MAX_RUNS = 20;
  const SAMPLE = [
    {need: "smart lock", budget_usd: 250, limits: ["no subscription"]},
    {need: "AI security camera", budget_usd: 250, limits: ["works offline"]},
    {need: "robot vacuum", budget_usd: 450, limits: ["no recalls"]},
    {need: "smart speaker", budget_usd: 230, limits: []},
    {need: "smart thermostat", budget_usd: 210, limits: []},
  ];
  const S = {mode: "browser", run: null, asks: [], answers: {}, events: [], engines: {}, dash: null, gpu: null, claude: null,
             webllm: null, wires: [], running: false, journalView: null};
  const prefs = Object.assign({items: SAMPLE, engines: {}, fault: 0, seed: 7, scores: true, model: "Llama-3.2-1B-Instruct-q4f16_1-MLC"}, store.get(PREFS_KEY, {}));
  const savePrefs = () => store.set(PREFS_KEY, prefs);

  // ---------------------------------------------------------------- engines available in this view
  async function probe() {
    try { if (navigator.gpu) { const a = await navigator.gpu.requestAdapter(); if (a) S.gpu = await a.requestDevice(); } } catch (e) { S.gpu = null; }
    if (window.claude && typeof window.claude.use === "function") {
      window.claude.use("sample").then(s => { S.claude = s; paintEngines(); }).catch(() => { S.claude = null; });
      window.claude.use("downloads").then(d => { S.downloads = d; }).catch(() => { S.downloads = null; });
    }
    paintEngines();
  }
  // Plain names for the shopper; the values stay the engine ids that the runs, the journal and the evidence record.
  const NAME = {javascript: "Built-in checks (runs in this page)", code: "Built-in checks (runs in the local services)",
    webgpu: "Graphics chip for the score sums (no AI, nothing downloaded)", webllm: "AI in your browser (will ask before it downloads a model)",
    claude: "Claude (will ask before any text is sent)", ollama: "AI on this computer (Ollama)"};
  const SHORT = {javascript: "built-in checks", code: "built-in checks", webgpu: "graphics chip", webllm: "AI in your browser",
    claude: "Claude", ollama: "AI on this computer"};
  const short = (t) => String(t).replace(/\b(javascript|code|webgpu|webllm|claude|ollama)\b/g, m => SHORT[m] || m);
  function engineChoices() {
    return S.mode === "dashboard" ? ["code", "ollama", "javascript", "webgpu", "webllm", "claude"] : ["javascript", "webgpu", "webllm", "claude", "ollama"];
  }

  // ---------------------------------------------------------------- board
  function paintBoard() {
    const card = (a) => `<div class="agent" id="ag-${a}"><b>${esc(a)}</b><small>${esc(ROLE[a] || "any lookup or score")}</small>
      ${AGENTS.includes(a) ? "" : `<span class="eng">engine: code (security core)</span>`}
      <span class="ran" id="ran-${a}">—</span></div>`;
    $("board").innerHTML = `<div class="col">${card("planner")}</div><div class="col helpers">${["helper-1", "helper-2", "helper-3", "helper-4"].map(card).join("")}</div>
      <div class="col">${card("verifier")}</div><div class="row core">${["guardian", "warden", "log"].map(card).join("")}</div>`;
    $("engrows").innerHTML = AGENTS.map(a => `<label>${esc(a)}<select id="eng-${a}" aria-label="engine for ${esc(a)}">${engineChoices().map(e => `<option value="${e}">${esc(NAME[e] || e)}</option>`).join("")}</select></label>`).join("");
    for (const a of AGENTS) {
      const sel = $("eng-" + a);
      const want = prefs.engines[a] || (S.mode === "dashboard" ? "code" : "javascript");
      sel.value = engineChoices().includes(want) ? want : engineChoices()[0];
      sel.addEventListener("change", () => { prefs.engines[a] = sel.value; savePrefs(); paintEngines(); paintSetSum(); });
    }
  }
  function paintEngines(view) {
    if (view) S.engines = view;
    const nets = new Set();
    for (const a of AGENTS) {
      const want = $("eng-" + a) ? $("eng-" + a).value : "javascript";
      const v = S.engines[a];
      const el = $("ran-" + a);
      if (!el) continue;
      if (v) {
        const ran = Array.isArray(v.ran) ? v.ran.join(", ") : v.ran;
        const why = v.reason ? (Array.isArray(v.reason) ? v.reason.join(", ") : v.reason) : "";
        el.textContent = `ran: ${short(ran)}${why ? " — " + short(why.replace(/_/g, " ")) : ""}`;
        el.className = "ran" + (why ? " fell" : "");
        (Array.isArray(v.network) ? v.network : [v.network]).forEach(n => n && nets.add(n));
      } else {
        el.textContent = `asked: ${short(want)}` + (want === "webgpu" && !S.gpu ? " (no graphics chip access here)" : "") + (want === "claude" && !S.claude && S.mode === "browser" ? " (not in a Claude artifact)" : "");
        el.className = "ran";
        nets.add(R.NETWORK[want] || "off");
      }
    }
    const list = [...nets].filter(n => !String(n).startsWith("off"));
    $("net").textContent = list.length ? "Network: " + list.join(" · ") : "Network: off — nothing leaves this computer";
    $("net").className = "badge" + (list.length ? " out" : "");
    $("gpu").textContent = S.gpu ? "Graphics chip (WebGPU): available, used only if you pick it" : "Graphics chip (WebGPU): not available in this browser";
  }
  function wire(m) {
    S.wires.unshift(`${m.from} → ${m.to} · ${m.label}`);
    S.wires.length = Math.min(S.wires.length, 7);
    $("wire").innerHTML = S.wires.map(w => `<li>${esc(w)}</li>`).join("");
    for (const a of [m.from, m.to]) { const el = $("ag-" + a); if (el) { el.classList.remove("pulse"); void el.offsetWidth; el.classList.add("pulse"); } }
    $("now").textContent = `Running now: ${m.from} → ${m.to}, ${m.label}`;
    S.msgs = (S.msgs || 0) + 1;
    if (S.running) $("prog").textContent = `Checking… ${S.msgs} steps so far. See How it works to watch the agents.`;
  }

  // ---------------------------------------------------------------- basket
  function paintBasket() {
    $("items").innerHTML = prefs.items.map((it, i) => `<tr><td data-l="What to shop for"><input id="need-${i}" value="${esc(it.need)}" maxlength="120" aria-label="what to shop for"></td>
      <td data-l="Budget ($)"><input id="bud-${i}" type="number" min="1" max="10000" value="${esc(it.budget_usd)}" aria-label="budget in dollars"></td>
      <td data-l="Limits"><input id="lim-${i}" value="${esc((it.limits || []).join(", "))}" maxlength="200" aria-label="limits, comma separated"></td>
      <td><button class="ghost" data-del="${i}" aria-label="remove item">Remove</button></td></tr>`).join("");
    $("items").querySelectorAll("[data-del]").forEach(b => b.addEventListener("click", () => { readBasket(); prefs.items.splice(+b.dataset.del, 1); savePrefs(); paintBasket(); }));
    $("fault").value = prefs.fault; $("faultv").textContent = Math.round(prefs.fault * 100) + "%";
    $("seed").value = prefs.seed; $("scores").checked = prefs.scores;
  }
  function paintSetSum() {
    const eng = [...new Set(AGENTS.map(a => SHORT[$("eng-" + a) ? $("eng-" + a).value : "javascript"] || "built-in checks"))].join(", ");
    $("setsum").textContent = `Engines: ${eng} · helpers lie: ${Math.round(prefs.fault * 100)}% · seed ${prefs.seed} · ASHA scoring ${prefs.scores ? "on" : "off"}. Change these in Settings.`;
  }
  function readSettings() {
    prefs.fault = +$("fault").value; prefs.seed = parseInt($("seed").value, 10) || 0; prefs.scores = $("scores").checked;
    savePrefs(); paintSetSum();
  }
  function readBasket() {
    prefs.items = prefs.items.map((_, i) => ({need: ($("need-" + i).value || "").trim(), budget_usd: parseInt($("bud-" + i).value, 10) || 0,
      limits: ($("lim-" + i).value || "").split(",").map(x => x.trim()).filter(Boolean)}));
    prefs.fault = +$("fault").value; prefs.seed = parseInt($("seed").value, 10) || 0; prefs.scores = $("scores").checked;
    savePrefs();
  }

  // ---------------------------------------------------------------- dialogs (typed confirms; the frame refuses alert/confirm/prompt)
  function typed(title, phrase, detail, rows) {
    return new Promise(res => {
      const d = $("dlg");
      d.querySelector("h3").textContent = title;
      d.querySelector("p").textContent = detail || "";
      d.querySelector("code").textContent = phrase;
      $("dlglist").textContent = "";
      arr(rows).forEach(r => { const li = document.createElement("li"); li.textContent = r; $("dlglist").appendChild(li); });
      const inp = $("dlgin"); inp.value = "";
      d.hidden = false; inp.focus();
      const done = (v) => { d.hidden = true; $("dlgok").onclick = $("dlgno").onclick = null; res(v); };
      $("dlgok").onclick = () => done(inp.value.trim() === phrase);
      $("dlgno").onclick = () => done(false);
    });
  }

  // ---------------------------------------------------------------- start a run
  async function start() {
    if (S.running || (S.dash && S.dash.ended)) return;
    readBasket();
    const engines = Object.fromEntries(AGENTS.map(a => [a, $("eng-" + a).value]));
    S.asks = []; S.events = []; S.wires = []; S.answers = {}; S.journalView = null; paintAsks();
    S.running = true; S.msgs = 0; $("prog").textContent = ""; $("go").disabled = true; $("kill").disabled = false;
    $("status").textContent = "Running…";
    try {
      if (S.mode === "dashboard") await dashRun(engines);
      else await browserRun(engines);
    } catch (e) { $("status").textContent = "Stopped: " + (e && e.message || e); }
    S.running = false; $("prog").textContent = ""; killState();
  }
  // The kill switch is a standing control in the top bar. On the laptop version it works at any moment (it ends the whole run);
  // in the in-browser version it only has something to interrupt while a check is running.
  function killState() {
    const ended = !!(S.dash && S.dash.ended);
    $("go").disabled = ended;
    $("kill").disabled = S.mode === "dashboard" ? ended : !S.running;
  }
  async function browserRun(engines) {
    if (!(await R.cryptoReady())) { $("status").textContent = "This browser cannot sign with Ed25519 (WebCrypto). The run does not start without signatures: use a current Chrome, Edge, Safari or Firefox."; return; }
    const ai = {gpu: S.gpu};
    if (S.claude) ai.claude = R.claudeEngine(S.claude);
    if (Object.values(engines).includes("ollama")) ai.ollama = R.ollamaEngine(prefs.model.startsWith("Llama") ? "llama3.2:1b" : prefs.model);
    if (Object.values(engines).includes("webllm")) ai.webllm = await loadWebLLM();
    const run = await R.run({items: prefs.items, engines, fault_rate: prefs.fault, seed: prefs.seed, asha_scores: prefs.scores, ai,
      onMessage: wire, onEvent: (ev) => { S.events.push(ev); if (S.events.length % 25 === 0) paintEvidence(); },
      confirm: (action) => typed("Send data through Claude?", "I confirm sending off this computer",
        "You picked Claude as an engine. Listing text, your typed need and claim values will go through Claude. Nothing else changes.")});
    if (run.error) { $("status").textContent = "Basket not accepted: " + run.error.replace(/_/g, " "); return; }
    S.run = run; paintEngines(run.engines);
    const done = await run.done;
    S.asks = done.asks; paintEngines(done.asks[0] ? done.asks[0].engines : run.engines); paintAsks();
    const chain = await R.verifyChain(done.events);
    const sigs = []; for (const a of done.asks) sigs.push(await R.verifyAsk(a, run.public_keys.verifier));
    S.evidence = {chain_ok: chain, events: done.events.length, log_head: done.log_head, sigs};
    paintEvidence();
    $("status").textContent = done.killed ? `Stopped by the kill switch after ${done.seconds.toFixed(1)} s. Nothing was bought.`
      : `Done in ${done.seconds.toFixed(1)} s: ${done.asks.length} item${done.asks.length === 1 ? "" : "s"} checked. Nothing was bought. See Results.`;
    show("results");
    journalAdd({mode: "in-browser", input: {items: prefs.items, engines, fault_rate: prefs.fault, seed: prefs.seed, asha_scores: prefs.scores},
                output: {asks: done.asks, engines_ran: S.engines, killed: done.killed, seconds: done.seconds},
                evidence: S.evidence, keys: {verifier: run.public_keys.verifier}});
  }
  async function loadWebLLM() {
    if (S.webllm) return S.webllm;
    const ok = await typed("Download the in-browser model?", "I confirm the model download",
      `WebLLM downloads ${prefs.model} once (about 0.9 GB) from huggingface.co, then runs on this computer's graphics chip. Your data is not sent anywhere.`);
    if (!ok) return null;
    try {
      $("status").textContent = "Loading WebLLM…";
      const lib = await import("https://cdn.jsdelivr.net/npm/@mlc-ai/web-llm@0.2.89/+esm");
      const engine = await lib.CreateMLCEngine(prefs.model, {initProgressCallback: (p) => { $("status").textContent = "Model: " + (p.text || ""); }});
      S.webllm = R.webllmEngine(engine);
      return S.webllm;
    } catch (e) { $("status").textContent = "WebLLM could not load here (the model download is blocked or WebGPU is missing); JavaScript runs instead."; return null; }
  }
  function kill() {
    if (S.mode === "dashboard") return dashKill();
    if (S.run) S.run.kill();
  }

  // ---------------------------------------------------------------- reader view
  // Saved and imported runs are data from outside: every value that reaches markup is escaped, allow-listed or a number.
  const has = (o, k) => typeof k === "string" && Object.prototype.hasOwnProperty.call(o, k);
  const arr = (x) => Array.isArray(x) ? x : [];
  const num = (x) => (typeof x === "number" && Number.isFinite(x)) ? x : null;
  const VERDICT = {checked: ["checked", "two sources agree"], one_source_only: ["one source", "only one source says it"],
                   wrong: ["wrong", "a second source says otherwise"], could_not_check: ["could not check", "the source refused or was missing"]};
  const OUTCOME = {shortlisted: "Shortlisted from checked facts", could_not_check: "Could not check enough to shortlist", could_not_find: "Nothing found"};
  function factRows(r) {
    return arr(r.facts).map(f => { const vk = has(VERDICT, f.verdict) ? f.verdict : "could_not_check";
      return `<tr class="${vk}"><td>${esc(f.label)}</td><td>${esc(fmt(f.value))}</td>
      <td><span class="chip ${vk}" title="${esc(VERDICT[vk][1])}">${esc(VERDICT[vk][0])}</span>${vk === "wrong" ? ` <span class="truth">second source: ${esc(fmt(f.truth))}</span>` : vk === "could_not_check" ? ` <span class="truth">${esc(String(f.truth).replace(/_/g, " "))}</span>` : ""}</td>
      <td>${esc(arr(f.from).join(" + "))}<br><small>${esc(arr(f.upstreams).join(" · "))}</small></td></tr>`; }).join("");
  }
  // One part's checks, each with its question, what was found and its score. Data from outside: all of it escaped.
  function checkList(p, o, h) {
    if (o.off) return "";
    const pv = (h.parts && has(h.parts, p) && h.parts[p]) || {}, c = counts();
    let ks = arr(pv.checks).filter(k => k && typeof k === "object");
    if (p.startsWith("canopy_")) ks = ks.filter(k => c.lenses.includes(k.id));
    if (!ks.length) return "";
    const why = (k) => k.why_unknown ? " (" + String(k.why_unknown).replace(/_/g, " ") + ")" : "";
    const row = (k) => { const sc = num(k.score);
      const what = k.na ? "not asked: " + String(k.na) : k.kind === "statement" ? (k.answer ? String(k.answer) : "no answer in the test documents" + why(k)) : String(k.status || "UNKNOWN") + why(k);
      const ev = arr(k.evidence).length ? " · evidence: " + arr(k.evidence).map(e => String((e && e.source) || "") + (e && e.field ? " " + String(e.field) : "")).join("; ") : "";
      return `<tr><td>${esc(k.id)}</td><td>${esc(k.ask)}</td><td>${esc(what + ev)}</td><td>${sc === null ? "n/a" : esc(sc) + " / 5"}</td></tr>`; };
    return `<details class="chk"><summary>${ks.length} check${ks.length === 1 ? "" : "s"}: what was asked and how each scored</summary><div class="scroll"><table class="facts"><thead><tr><th>Check</th><th>Question</th><th>Found</th><th>Score</th></tr></thead><tbody>${ks.map(row).join("")}</tbody></table></div>
      <p class="fine">Score per check: a question answered 3, answered with evidence 5, unanswered 0; a verdict pass 5, partial 3, fail 1, unknown 0. Not asked is left out.</p></details>`;
  }
  // The banyan test: the tree score if any one, or any two, of the trunks you picked were lost.
  function banyan(v) {
    const ok = (p) => num(v.out[p].score) !== null;
    const ts = v.counted.filter(p => !p.startsWith("canopy_") && ok(p)), all = v.counted.filter(ok);
    if (v.tree === null || ts.length < 3) return "";
    const mean = (skip) => { const xs = all.filter(p => !skip.includes(p)).map(p => v.out[p].score); return xs.reduce((a, b) => a + b, 0) / xs.length; };
    const lo1 = [], lo2 = [];
    ts.forEach((a, i) => { lo1.push(mean([a])); ts.slice(i + 1).forEach(b => lo2.push(mean([a, b]))); });
    const r = (xs) => C.pyRound(Math.min(...xs), 2) + " and " + C.pyRound(Math.max(...xs), 2);
    return `<p class="banyan"><b>Banyan test.</b> Lose any one of your ${ts.length} trunks and the tree score stays between ${r(lo1)}; lose any two, between ${r(lo2)}. A chair with a leg or two missing falls; a banyan keeps standing. Standing is not safe: the weakest part is still shown above, and a low trunk you care about is still low.</p>`;
  }
  function asha(h) {
    if (!h) return "";
    const v = viewOf(h);
    const barOf = (p) => { const o = v.out[p];
      if (o.off) return `<div class="bar off"><span title="ASHA ${esc(p.replace(/_/g, " "))}">${esc(topic(p))}</span><i style="width:0"></i><b>you left this out</b></div>`;
      const sc = num(o.score);
      const extra = o.of ? ` · ${o.of} question${o.of === 1 ? "" : "s"}` : "";
      return `<div class="bar"><span title="ASHA ${esc(p.replace(/_/g, " "))}">${esc(topic(p))}</span><i style="width:${sc === null ? 0 : Math.max(0, Math.min(100, sc * 20))}%"></i><b>${sc === null ? (o.status === "could not check" ? "could not check" : "N/A") : esc(sc) + " · " + Math.round((num(o.coverage) || 0) * 100) + "% answered"}${esc(extra)}</b></div>` + checkList(p, o, h); };
    const isCan = (p) => p.startsWith("canopy_");
    const bars = `<h5 class="grp">Canopy: the big-picture and people questions (${C.PARTS.filter(isCan).length} parts)</h5>${C.PARTS.filter(isCan).map(barOf).join("")}
      <h5 class="grp">Trunks: ${C.PARTS.filter(p => !isCan(p)).length} depth areas; each one stands or is left out on its own</h5>${C.PARTS.filter(p => !isCan(p)).map(barOf).join("")}`;
    const signed = num(h.tree) === null ? "no tree score" : "tree " + esc(h.tree) + " / 5";
    const head = v.tree === null ? esc(v.note) : "tree " + esc(v.tree) + " / 5";
    return `<details class="asha"><summary>ASHA 0.5 first pass: ${head}${v.weakest.length ? " · weakest: " + esc(v.weakest.map(topic).join("; ")) : ""} · ${v.findings.length} findings${v.everything ? "" : ` · <span class="fine">with everything: ${signed} (as signed)</span>`}</summary>
      <p class="fine">${esc(v.tree === null ? "" : v.note)} ${esc(h.note)} ${esc(h.attested)}. Field_Values: ${esc(h.field_values)}.</p>${bars}
      ${banyan(v)}
      ${v.findings.length ? `<h5>Findings</h5><ul>${v.findings.map(f => `<li><b>${esc(f.id)}</b> ${esc(f.line)}</li>`).join("")}</ul>` : ""}</details>`;
  }
  function paintAsks() {
    try { paintAsksInner(); } catch (e) { $("asks").textContent = "This saved run could not be shown: its data is not in the expected shape."; }
  }
  function paintAsksInner() {
    const raw = arr(S.journalView ? S.journalView.output.asks : S.asks);
    if (raw.length && raw.every(a => a && a.kind === "real")) {
      const sorted = realOrder(raw), board = realBoard(sorted);
      $("asks").innerHTML = `<p class="note"><b>Real records</b> from public U.S. databases, as read on this computer. Each fact names its source and when it was read. ${esc("Not attested.")}</p>` + board + sorted.map(realHTML).join("");
      if (!S.journalView) $("rrank").innerHTML = board;
      $("cnote").textContent = "Your criteria shape practice scores; real checks don't score ASHA yet.";
      return;
    }
    const asks = arr(S.journalView ? S.journalView.output.asks : S.asks).map(a => Object.assign({}, a, {
      limits: arr(a.limits), not_used: arr(a.not_used), copies: arr(a.copies), stores_not_read: arr(a.stores_not_read),
      ai_disagreements: arr(a.ai_disagreements), shortlist: arr(a.shortlist).map(r => Object.assign({}, r, {text_notes: arr(r.text_notes)})),
      also_qualifies: arr(a.also_qualifies), excluded: arr(a.excluded).map(r => Object.assign({}, r, {reasons: arr(r.reasons), unknown: arr(r.unknown)})),
      outcome: has(OUTCOME, a.outcome) ? a.outcome : "could_not_check"}));
    $("asks").innerHTML = asks.length ? asks.map((a, n) => `<article class="ask">
      <header><h3>${esc(a.need)}</h3><span class="out ${a.outcome}">${esc(OUTCOME[a.outcome])}</span></header>
      <p class="fine">Budget $${esc(a.budget_usd)}${a.limits.length ? " · limits: " + esc(a.limits.join(", ")) : ""}${a.not_used.length ? " · words not used: " + esc(a.not_used.join(", ")) : ""}${a.why ? " · " + esc(a.why) : ""}</p>
      ${a.copies.map(c => `<p class="note">${esc(c.note)}</p>`).join("")}
      ${a.stores_not_read.map(s => `<p class="note">Could not read ${esc(s.source)}: ${esc(String(s.reason).replace(/_/g, " "))}</p>`).join("")}
      ${a.ai_disagreements.length ? `<div class="red"><b>AI and code disagree on ${a.ai_disagreements.length} claim(s); code's verdict is shown.</b><ul>${a.ai_disagreements.map(d => `<li>${esc(d.product)} at ${esc(d.store)}: ${esc(d.label)} — AI said ${esc(d.ai)}, code said ${esc(d.code)}</li>`).join("")}</ul></div>` : ""}
      ${a.shortlist.map(r => `<section class="pick"><h4>${esc(r.title)} <small>${esc(r.store)} · $${esc(r.price)}</small></h4>
        ${r.text_notes.length ? `<p class="note">${r.text_notes.map(t => t.ai_failure ? "AI reply failed: " + esc(String(t.ai_failure).replace(/_/g, " ")) : `The listing's text says ${esc(String(t.field).replace(/_/g, " "))} = ${esc(fmt(t.ai_read))}; its field says ${esc(fmt(t.listing_field))}`).join(" · ")}</p>` : ""}
        <div class="scroll"><table class="facts"><thead><tr><th>Claim</th><th>Listing says</th><th>Check</th><th>From</th></tr></thead><tbody>${factRows(r)}</tbody></table></div>
        ${asha(r.asha)}</section>`).join("")}
      ${a.also_qualifies.length ? `<p class="fine">Also qualifies: ${esc(a.also_qualifies.map(r => `${r.title} (${r.store}, $${r.price})`).join("; "))}</p>` : ""}
      ${a.excluded.length ? `<details><summary>${a.excluded.length} listing(s) left out, with reasons</summary><ul>${a.excluded.map(r => `<li><b>${esc(r.title)}</b> ${esc(r.store)}: ${esc(r.reasons.concat(r.unknown.map(u => "could not check " + u)).join("; "))}</li>`).join("")}</ul></details>` : ""}
      ${S.journalView ? "" : `<div class="acts"><button data-ans="accept" data-n="${n}">Accept</button><button class="ghost" data-ans="dismiss" data-n="${n}">Dismiss</button>
        ${a.shortlist.length ? `<button class="ghost" data-buy="${n}">Buy (stub)</button>` : ""}<span id="ans-${n}" class="fine">${esc(S.answers[n] || "")}</span></div>`}
    </article>`).join("") : `<p class="empty">Press Check my basket on the Shop tab. Each item ends with what was checked, from where, and what could not be checked.</p>`;
    $("asks").querySelectorAll("[data-ans]").forEach(b => b.addEventListener("click", () => answer(+b.dataset.n, b.dataset.ans)));
    $("asks").querySelectorAll("[data-buy]").forEach(b => b.addEventListener("click", () => stubBuy(+b.dataset.buy)));
  }
  async function answer(n, ans) {
    S.answers[n] = ans === "accept" ? "Accepted. Nothing outside this page changed." : "Dismissed.";
    if (S.mode === "dashboard") await dashAnswer(n, ans);
    $("ans-" + n).textContent = S.answers[n];
  }
  async function stubBuy(n) {
    if (S.mode === "dashboard") return dashBuy(n);
    const ok = await typed("Stub buy", "I confirm stub buy", "This is a test. There is no checkout, payment or order anywhere in this page.");
    S.answers[n] = ok ? "Nothing was bought — this is a test." : "Refused. Nothing was done.";
    $("ans-" + n).textContent = S.answers[n];
  }

  // ---------------------------------------------------------------- evidence
  function paintEvidence() {
    const ev = S.journalView ? [] : S.events.slice(-40).reverse();
    const e = S.journalView ? S.journalView.evidence : S.evidence;
    $("evsum").textContent = !e ? `${S.events.length} events so far`
      : (e.chain_ok === null || e.chain_ok === undefined) ? `${e.events} events streamed from the local log (shown without signatures) · to check signatures and the chain, run coshop verify-log <run folder> (python3 on a Mac, py on Windows)`
      : `${e.events} signed, chained events · chain ${e.chain_ok ? "verifies" : "BROKEN"} · asks ${arr(e.sigs).length && arr(e.sigs).every(Boolean) ? "signed by the verifier" : "signature check failed"} · head ${String(e.log_head).slice(0, 16)}…`;
    $("evrows").innerHTML = ev.map(x => `<tr><td>${esc(x.agent)}</td><td>${esc(x.event_type)}</td><td>${esc(x.peer || "")}</td><td>${esc(x.decision || "")}</td><td>${esc(x.engine_ran || "")}</td><td>${esc(x.reason_code || "")}</td></tr>`).join("");
  }

  // ---------------------------------------------------------------- run journal: every run's input beside its output
  function journal() { return store.get(JOURNAL_KEY, []); }
  async function journalAdd(entry) {
    const pin = await R.sha256hex(C.canonical(C.DATA.feeds));
    const e = Object.assign({v: 1, id: "j" + Date.now().toString(36), saved_at: new Date().toString(), page_version: PAGE_VERSION, data_pin: pin}, entry);
    let j = [e].concat(journal()).slice(0, MAX_RUNS);
    while (j.length && !store.set(JOURNAL_KEY, j)) j = j.slice(0, -1);   // over the browser's quota: drop the oldest
    paintJournal();
  }
  function paintJournal() {
    const j = journal();
    $("jlist").innerHTML = j.length ? j.map((e, i) => `<li><button class="ghost" data-open="${i}">Open</button>
      <b>${esc(String(e.saved_at).slice(0, 24))}</b> · ${esc(e.mode)}${e.imported ? " · imported" : ""} · in: ${esc(e.input.items.map(x => x && x.need).join(", "))} · ${String(e.mode).startsWith("real") ? `looked in: ${esc(arr(e.input.sources).map(x => has(S.sources, x) ? S.sources[x].name.replace(/ \(.*\)$/, "") : String(x)).join(", "))}` : `engines: ${esc([...new Set(Object.values(e.input.engines || {}).map(x => has(SHORT, x) ? SHORT[x] : String(x)))].join(", "))} · fault ${Math.round((num(e.input.fault_rate) || 0) * 100)}%`}
      → out: ${esc(e.output.asks.map(a => String(a && a.outcome).replace(/_/g, " ")).join(", "))}${e.sig_ok === false ? " · <b>signatures do not verify</b>" : ""}</li>`).join("")
      : `<li class="fine">No runs yet. Each run you start is kept here, its input beside its output, in this browser only.</li>`;
    $("jlist").querySelectorAll("[data-open]").forEach(b => b.addEventListener("click", () => { S.journalView = journal()[+b.dataset.open]; paintAsks(); paintEvidence();
      $("viewing").textContent = "Viewing a saved run from the journal. Use Check my basket for a new one."; show("results"); }));
    $("viewing").textContent = "";
  }
  function exportText() { return JSON.stringify({v: 1, kind: "asha-coshop-journal", exported: new Date().toString(), runs: journal()}, null, 1); }
  async function importText(text) {
    if (text.length > 5 * 1024 * 1024) return "Too large (over 5 MB).";
    let d; try { d = JSON.parse(text); } catch (e) { return "Not JSON."; }
    if (!d || d.kind !== "asha-coshop-journal" || d.v !== 1 || !Array.isArray(d.runs) || d.runs.length > 50) return "Not a co-shopper journal (v1).";
    const ok = [];
    for (const r of d.runs) {
      if (!r || r.v !== 1 || typeof r.id !== "string" || !/^[a-z0-9]{1,24}$/.test(r.id) || !r.input || !Array.isArray(r.input.items)
          || typeof r.input.engines !== "object" || r.input.engines === null || !r.output || !Array.isArray(r.output.asks)) continue;
      const e = JSON.parse(JSON.stringify(r));   // data only: no functions, no prototypes
      e.imported = true;
      e.sig_ok = !!(e.keys && e.keys.verifier) && (await Promise.all(e.output.asks.map(a => R.verifyAsk(a, e.keys.verifier)))).every(Boolean);
      ok.push(e);
    }
    const j = ok.concat(journal().filter(x => !ok.some(y => y.id === x.id))).slice(0, MAX_RUNS);
    store.set(JOURNAL_KEY, j); paintJournal();
    return `Imported ${ok.length} run(s); ${ok.filter(e => !e.sig_ok).length} with signatures that do not verify.`;
  }

  // ---------------------------------------------------------------- dashboard mode: this page as the services' dashboard
  async function detectDashboard() {
    if (location.protocol !== "http:" || location.hostname !== "127.0.0.1") return false;
    try { const t = await (await fetch("/topology.json")).json();
      S.dash = {ports: t.ports, session: null, real: t.real_data === true, standin: t.standin === true, egress: arr(t.egress)}; return true; } catch (e) { return false; }
  }
  const dashURL = (u, p) => `http://127.0.0.1:${S.dash.ports[u]}${p}`;
  async function dpost(u, p, body) {
    const r = await fetch(dashURL(u, p), {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    return [r.status, await r.json().catch(() => ({}))];
  }
  async function dashSession() {
    if (S.dash.session) return true;
    const code = ($("lcode").value || $("lcode2").value || "").trim();
    const [st, r] = await dpost("guardian", "/human/session", {launch_code: code});
    if (st !== 200) { $("status").textContent = "Launch code not accepted (" + (r.error || st) + ")."; return false; }
    S.dash.session = r.session; S.dash.code = code; return true;
  }
  async function dashRun(engines) {
    if (!(await dashSession())) return;
    const map = Object.assign({}, engines);
    const [st, b] = await dpost("planner", "/basket", {session: S.dash.session, items: prefs.items, engines: map, fault_rate: prefs.fault,
                                                        seed: prefs.seed, asha_scores: prefs.scores});
    if (st !== 200) { $("status").textContent = "Basket not accepted: " + (b.error || st); return; }
    S.dash.basket = b.basket_id; paintEngines(b.engines);
    let after = 0; const t0 = Date.now();
    for (;;) {
      if (S.dash.killing) break;
      let tail, a;
      try { [, tail] = await dpost("log", "/tail", {session: S.dash.session, after}); }
      catch (e) { if (S.dash.killing || S.dash.killed) break; throw e; }
      for (const ev of (tail.events || [])) { S.events.push(ev); after = Math.max(after, ev.line || after);
        if (ev.peer) wire({from: ev.agent, to: ev.peer, label: (ev.event_type + (ev.route ? " " + ev.route : "")).replace(/_/g, " ")}); }
      paintEvidence();
      try { [, a] = await dpost("verifier", "/asks", {session: S.dash.session}); }
      catch (e) { if (S.dash.killing || S.dash.killed) break; throw e; }
      const mine = (a.asks || []).filter(x => x.basket_id === b.basket_id);
      if (mine.length === prefs.items.length || S.dash.killed) { S.asks = mine; break; }
      if (Date.now() - t0 > 180000) { $("status").textContent = "Still waiting after 3 minutes; showing what is done."; S.asks = mine; break; }
      await new Promise(r => setTimeout(r, 600));
    }
    if (S.dash.killing || S.dash.killed) return;   // the kill switch owns the message from here: nothing is shown as done
    paintEngines(S.asks[0] ? S.asks[0].engines : {}); paintAsks(); show("results");
    S.evidence = {chain_ok: null, events: S.events.length, log_head: null, sigs: []};
    paintEvidence();
    $("status").textContent = `Done: ${S.asks.length} item${S.asks.length === 1 ? "" : "s"} checked by the local services. Nothing was bought. See Results.`;
    journalAdd({mode: "dashboard (local services)", input: {items: prefs.items, engines, fault_rate: prefs.fault, seed: prefs.seed, asha_scores: prefs.scores},
                output: {asks: S.asks, engines_ran: S.engines, killed: !!S.dash.killed}, evidence: S.evidence, keys: {}});
  }
  async function dashKill() {
    const known = (S.dash.code || $("lcode").value || $("lcode2").value || $("kcode").value || "").trim();
    if (!known) {
      $("kcode").hidden = false; $("kcode").focus();
      $("status").textContent = "Type the launch code in the top bar, then press the kill switch again.";
      return;
    }
    S.dash.killing = true;
    let st, r;
    try { [st, r] = await dpost("warden", "/kill", {launch_code: known, unit: "all"}); }
    catch (e) { st = 0; r = {error: "nothing_answered"}; }
    if (st === 200) {
      S.dash.killed = true; S.dash.ended = true; S.running = false; killState();
      $("status").textContent = `Kill switch: every unit stopped (slowest ${Math.max(...Object.values(r.killed))} ms). Keys revoked. Nothing was bought. This run has ended: to use coshop again, start a new one with coshop up --page.`;
    } else {
      S.dash.killing = false;
      if (st === 0) { S.dash.ended = true; killState(); }
      $("status").textContent = st === 0 ? "Nothing answered: the run has probably ended already. Start a new one with coshop up --page."
        : "Kill switch refused: " + (r.error || st).toString().replace(/_/g, " ") + (st === 403 ? ". Check the launch code and try again." : "");
      if (st === 403) { $("kcode").hidden = false; }
    }
  }
  async function dashAnswer(n, ans) { await dpost("verifier", "/answer", {session: S.dash.session, basket_id: S.asks[n].basket_id, item_id: S.asks[n].item_id, answer: ans}); }
  async function dashBuy(n) {
    const [, q] = await dpost("guardian", "/human/request", {session: S.dash.session, action: "stub_buy", ref: S.asks[n].item_id});
    const ok = await typed("Stub buy", q.phrase || "I confirm stub buy", "The guardian holds this step for you. There is no checkout anywhere.");
    if (!ok) { await dpost("guardian", "/human/refuse", {session: S.dash.session, request_id: q.request_id}); S.answers[n] = "Refused. Nothing was done."; }
    else { const [, r] = await dpost("guardian", "/human/confirm", {session: S.dash.session, request_id: q.request_id, typed: q.phrase}); S.answers[n] = r.message || r.error; }
    $("ans-" + n).textContent = S.answers[n];
  }

  // ---------------------------------------------------------------- tabs
  const TABS = ["learn", "shop", "results", "journal", "how", "setup"];
  function route() {
    const h = (location.hash || "").slice(1);
    const tab = TABS.includes(h) ? h : (h === "reader" ? "results" : (S.dash && S.dash.real ? "shop" : "learn"));
    document.querySelectorAll("[data-tab]").forEach(el => { el.hidden = el.dataset.tab !== tab; });
    document.querySelectorAll(".tabs a").forEach(a => { if (a.getAttribute("href") === "#" + tab) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  }
  const show = (tab) => { if (location.hash !== "#" + tab) location.hash = tab; route(); window.scrollTo(0, 0); };

  // ---------------------------------------------------------------- What counts (a view over the signed ask; the ask is never changed)
  // Shopper words first; the ASHA name rides along as a hover hint and in the evidence.
  const SYS = [["CA-Q01", "Could it be misused?", "lens C"], ["CA-Q02", "Hidden waste", "lens L"], ["CA-Q03", "Fits your role and what you need", "lens A"],
               ["CA-Q04", "What its AI might do unasked", "lens 3A"], ["CA-Q05", "Known repeating problems", "lens S"],
               ["CA-Q06", "Where its data comes from", "lens I"], ["CA-Q07", "Same result every time", "lens Q"]];
  const HUM = [["CA-Q08", "Who it affects", "HUMS: Who We Are"], ["CA-Q09", "Why it matters now", "HUMS: Purposes"],
               ["CA-Q10", "What you can see, keep and do", "HUMS: Actions"], ["CA-Q11", "Easy to see and hear", "HUMS: Senses"],
               ["CA-Q12", "Still works under pressure", "HUMS: How We Work"], ["CA-Q13", "Not too much to handle", "HUMS: Health"]];
  const TOPIC = {business_logic: "You stay in control (stop, undo, refuse)", lean_agile: "Asks you only when needed",
    knowledge_flow: "Says where its answers come from", field_values: "Your own values (a person judges this)",
    agent_staff: "What its AI may do for you", social_value: "Harm to others, and how to complain",
    earth: "Earth friendliness (energy and water)", info_commons: "Honest content (marks AI output, no fake voices)",
    canopy_systems: "Big-picture questions", canopy_humanity: "People questions"};
  const topic = (p) => has(TOPIC, p) ? TOPIC[p] : String(p).replace(/_/g, " ");
  const TRUNKS = C.PARTS.filter(p => !p.startsWith("canopy_"));
  const LENS_IDS = SYS.concat(HUM).map(x => x[0]);
  const allCounts = () => ({lenses: LENS_IDS.slice(), trunks: TRUNKS.slice()});
  function counts() {
    const c = prefs.counts && Array.isArray(prefs.counts.lenses) && Array.isArray(prefs.counts.trunks) ? prefs.counts : allCounts();
    return {lenses: c.lenses.filter(x => LENS_IDS.includes(x)), trunks: c.trunks.filter(x => TRUNKS.includes(x))};
  }
  function countsLabel() {
    const c = counts(), nL = c.lenses.length, nT = c.trunks.length;
    if (nL === LENS_IDS.length && nT === TRUNKS.length) return "Your criteria: everything";
    const off = TRUNKS.filter(t => !c.trunks.includes(t)).map(t => TOPIC[t].replace(/ \(.*\)$/, "").toLowerCase());
    const head = nT === TRUNKS.length ? "all 8 topics" : nT === 0 ? "no topics" : off.length <= 2 ? `all topics but ${off.join(" and ")}` : `${nT} of 8 topics`;
    return `Your criteria: ${head} · ${nL} of ${LENS_IDS.length} questions`;
  }
  function paintCounts() {
    const c = counts();
    const chip = (id, label, hint, on) => `<button type="button" data-cid="${esc(id)}" aria-pressed="${on}" title="ASHA ${esc(hint)}">${esc(label)}</button>`;
    $("c-sys").innerHTML = SYS.map(([id, l, h]) => chip(id, l, h, c.lenses.includes(id))).join("");
    $("c-hum").innerHTML = HUM.map(([id, l, h]) => chip(id, l, h, c.lenses.includes(id))).join("");
    $("c-tr").innerHTML = TRUNKS.map(t => chip(t, TOPIC[t], "trunk: " + t.replace(/_/g, " "), c.trunks.includes(t))).join("");
    $("cbtn").textContent = countsLabel() + " · change"; $("csum").textContent = countsLabel();
    const none = !c.lenses.length && !c.trunks.length;
    $("cnote").textContent = none ? "Nothing is picked, so no ASHA score is shown." : "";
  }
  function setCounts(c) { prefs.counts = c; savePrefs(); paintCounts(); paintAsks(); }
  function toggleCount(id) {
    const c = counts();
    const key = LENS_IDS.includes(id) ? "lenses" : TRUNKS.includes(id) ? "trunks" : null;
    if (!key) return;
    c[key] = c[key].includes(id) ? c[key].filter(x => x !== id) : c[key].concat([id]);
    setCounts(c);
  }
  // Re-average from the signed parts: canopy parts from the chosen lenses' own check scores, trunks in or out whole.
  function viewOf(h) {
    const c = counts(), parts = (h.parts && typeof h.parts === "object") ? h.parts : {};
    const out = {}, counted = [];
    for (const p of C.PARTS) {
      const v = has(parts, p) && parts[p] ? parts[p] : {};
      const checked = String(v.status || "").startsWith("checked");
      if (p.startsWith("canopy_")) {
        const mine = arr(v.checks).filter(k => c.lenses.includes(k.id));
        const ids = (p === "canopy_systems" ? SYS : HUM).map(x => x[0]).filter(x => c.lenses.includes(x));
        if (!ids.length) { out[p] = {off: true, of: 0}; continue; }
        counted.push(p);
        if (!checked) { out[p] = {score: null, status: v.status, of: ids.length}; continue; }
        const scored = mine.map(k => ({score: num(k.score)}));
        const [sc, cov] = C.partScore(scored);
        out[p] = {score: sc, coverage: cov, status: v.status, of: ids.length};
      } else if (c.trunks.includes(p)) {
        counted.push(p);
        out[p] = {score: checked ? num(v.score) : null, coverage: num(v.coverage), status: v.status};
      } else out[p] = {off: true};
    }
    const missing = counted.filter(p => !String((parts[p] || {}).status || "").startsWith("checked"));
    const scored = counted.filter(p => out[p].score !== null && out[p].score !== undefined);
    let tree = null, weakest = [], note;
    if (!counted.length) note = "Nothing is picked.";
    else if (missing.length) note = `No tree score: ${missing.length} of the ${counted.length} parts you picked could not be checked.`;
    else if (!scored.length) note = "None of the counted parts could be answered from the test documents.";
    else {
      const low = Math.min(...scored.map(p => out[p].score));
      tree = C.pyRound(scored.reduce((a, p) => a + out[p].score, 0) / scored.length, 2);
      weakest = scored.filter(p => out[p].score === low);
      note = counted.length === C.PARTS.length && counts().lenses.length === LENS_IDS.length ? "Mean of all 10 parts." : `Mean of the ${counted.length} parts you picked.`;
    }
    const findings = arr(h.findings).filter(f => f && (String(f.part).startsWith("canopy_") ? c.lenses.includes(f.id) : c.trunks.includes(f.part)));
    return {out, counted, tree, weakest, note, findings, everything: counted.length === C.PARTS.length && c.lenses.length === LENS_IDS.length};
  }

  // ---------------------------------------------------------------- real checks (laptop only: coshop up --page --real)
  const REAL_KEY = "coshop.real.v1";
  const real = Object.assign({items: [{maker: "", model: ""}], sources: null}, store.get(REAL_KEY, {}));
  const saveReal = () => store.set(REAL_KEY, real);
  function paintReal() {
    const on = !!(S.dash && S.dash.real);
    $("roff").hidden = on; $("ron").hidden = !on;
    const b = (t, cls) => `<span class="rbanner${cls ? " " + cls : ""}">${esc(t)}</span>`;
    const inClaude = !!(window.claude && typeof window.claude.use === "function");
    $("roffwhy").textContent = S.dash ? "This run was started without --real. Stop it, then start it again with real data on:"
      : inClaude ? "This page can't reach other sites from inside Claude, so real lookups happen through the co-shopper's own services on your laptop:"
      : "Opened on its own, this page doesn't contact other sites, by design: real lookups happen through the co-shopper's own services on your laptop:";
    $("rstate").innerHTML = !S.dash ? b(inClaude ? "Real data: not available inside Claude" : "Real data: needs the co-shopper running on your laptop")
      : !on ? b("Real data: off in this run (started without --real)")
      : b("Real data: on", "on") + b("Only the fetcher may reach: " + S.dash.egress.join(", "))
        + (S.dash.standin ? b("Stand-in replies (invented): nothing leaves this computer", "on") : "");
    if (!on) return;
    $("rprods").innerHTML = real.items.map((it, i) => `<tr><td data-l="Maker"><input id="rmk-${i}" value="${esc(it.maker)}" maxlength="60" aria-label="maker"></td>
      <td data-l="Model"><input id="rmd-${i}" value="${esc(it.model)}" maxlength="60" aria-label="model"></td>
      <td><button class="ghost" type="button" data-rdel="${i}" aria-label="remove product">Remove</button></td></tr>`).join("");
    $("rprods").querySelectorAll("[data-rdel]").forEach(x => x.addEventListener("click", () => { readReal(); real.items.splice(+x.dataset.rdel, 1);
      if (!real.items.length) real.items.push({maker: "", model: ""}); saveReal(); paintReal(); }));
    const ids = Object.keys(S.sources);
    if (!Array.isArray(real.sources)) real.sources = ids.slice();
    $("rsrcs").innerHTML = ids.map(id => { const x = S.sources[id];
      const sends = has(x.search_params, "phrase") ? "maker and model together, as an exact phrase" : "maker and model, as two separate words";
      const rate = x.rate ? `${x.rate.requests} lookup${x.rate.requests === 1 ? "" : "s"} per ${x.rate.per_seconds} s` : "";
      return `<label class="src"><input type="checkbox" data-src="${esc(id)}" ${real.sources.includes(id) ? "checked" : ""}>
        <span><b>${esc(x.name)}</b><br>${esc(x.what_it_answers)}</span>
        <small>Sends: ${esc(sends)} · to ${esc(x.host)} · ${esc(rate)}${x.needs_key ? " · needs your key" : ""}</small>
        <small>${esc(x.terms)}</small></label>`; }).join("");
    $("rsrcs").querySelectorAll("[data-src]").forEach(x => x.addEventListener("change", () => {
      real.sources = ids.filter(id => $("rsrcs").querySelector(`[data-src="${id}"]`).checked); saveReal(); }));
  }
  function readReal() {
    real.items = real.items.map((_, i) => ({maker: ($("rmk-" + i).value || "").trim(), model: ($("rmd-" + i).value || "").trim()}));
    saveReal();
  }
  const sendsText = (q) => Object.entries(q).map(([k, v]) => v === "" ? `${k} (exact phrase)` : `${k} = "${v}"`).join(", ");
  async function realGo() {
    readReal();
    const items = real.items.filter(x => x.maker || x.model);
    if (!items.length || items.some(x => !x.maker || !x.model)) { $("rstatus").textContent = "Give a maker and a model for each product."; return; }
    if (!real.sources.length) { $("rstatus").textContent = "Pick at least one place to look."; return; }
    if (!(await dashSession())) { $("rstatus").textContent = "Type the launch code that `coshop up` printed."; return; }
    const sess = S.dash.session;
    const [st, p] = await dpost("planner", "/real/plan", {session: sess, items, sources: real.sources});
    if (st !== 200) { $("rstatus").textContent = p.error === "bad_words" ? `Product ${p.item + 1}: ${p.rule}.` : "Not accepted: " + String(p.error || st).replace(/_/g, " "); return; }
    const [st2, pv] = await dpost("guardian", "/plan/show", {session: sess, plan_id: p.plan_id});
    if (st2 !== 200) { $("rstatus").textContent = "The guardian could not show the plan; nothing was sent."; return; }
    const hosts = [...new Set(arr(pv.lookups).map(l => l.host))];
    const rows = arr(pv.lookups).map(l => `${l.host} ← ${sendsText(l.sends || {})}`);
    const ok = await typed("Send these lookups?", pv.phrase,
      `${rows.length} lookup${rows.length === 1 ? "" : "s"} to ${hosts.join(" and ")}: only these, once each, within 15 minutes. The verifier may then re-read the records they return, by id. Nothing is bought; nothing signs in.`, rows);
    if (!ok) { await dpost("guardian", "/human/refuse", {session: sess, request_id: p.request_id}); $("rstatus").textContent = "Cancelled. Nothing was sent."; return; }
    const [st3, c] = await dpost("guardian", "/human/confirm", {session: sess, request_id: p.request_id, typed: pv.phrase});
    if (st3 !== 200) { $("rstatus").textContent = "Not confirmed: " + String(c.error || st3).replace(/_/g, " ") + ". Nothing was sent."; return; }
    const [st4, r] = await dpost("planner", "/real/start", {session: sess, plan_id: p.plan_id});
    if (st4 !== 200) { $("rstatus").textContent = "Could not start: " + String(r.error || st4).replace(/_/g, " "); return; }
    $("rgo").disabled = true; $("rrank").innerHTML = "";
    const t0 = Date.now();
    let got = {asks: [], pending: items.length};
    while (Date.now() - t0 < 300000) {
      const [s5, a] = await dpost("verifier", "/real/asks", {session: sess, plan_id: p.plan_id});
      if (s5 === 200) got = a;
      $("rstatus").textContent = `Looking up… ${arr(got.asks).length} of ${items.length} product${items.length === 1 ? "" : "s"} done.`;
      if (s5 === 200 && got.pending === 0) break;
      await new Promise(res => setTimeout(res, 800));
    }
    $("rgo").disabled = false;
    S.asks = arr(got.asks); S.journalView = null; paintAsks(); show("results");
    $("rstatus").textContent = `Done: ${S.asks.length} product${S.asks.length === 1 ? "" : "s"} checked${got.pending ? `, ${got.pending} still running after 5 minutes` : ""}. Nothing was bought. See Results.`;
    journalAdd({mode: "real (laptop)", input: {items: items.map(x => ({need: `${x.maker} ${x.model}`, maker: x.maker, model: x.model})),
                engines: {}, fault_rate: 0, seed: 0, sources: real.sources.slice()},
                output: {asks: S.asks}, evidence: {chain_ok: null, events: 0, log_head: null, sigs: []}, keys: {}});
  }
  const when = (iso) => { const d = new Date(String(iso || "")); return isNaN(d) ? "unknown time" : d.toLocaleString(); };
  const MATCH = {match: "matches your maker and model", possible: "possible match — check the model"};
  const ext = (u, label) => typeof u === "string" && u.startsWith("https://") ? `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>` : esc(label);
  // Order by what the checks found (not an ASHA score, not a safety rating): fully checked first, then partly checked,
  // then could not check; within each, fewer matched recalls and flaws first, then fewer possible matches, then as entered.
  const OUTCOME_RANK = {checked: 0, partly_checked: 1};
  const hits = (list, m) => arr(list).filter(x => x && x.match === m).length;
  const realKey = (a) => [has(OUTCOME_RANK, a.outcome) ? OUTCOME_RANK[a.outcome] : 2, hits(a.recalls, "match") + hits(a.flaws, "match"),
                          hits(a.recalls, "possible") + hits(a.flaws, "possible")];
  function realOrder(list) {
    return arr(list).map((a, i) => ({a, i, k: realKey(a)})).sort((x, y) => (x.k[0] - y.k[0]) || (x.k[1] - y.k[1]) || (x.k[2] - y.k[2]) || (x.i - y.i)).map(x => x.a);
  }
  function realBoard(sorted) {
    const WORD = {checked: "Checked", partly_checked: "Partly checked"};
    const rows = sorted.map((a, n) => { const k = realKey(a), found = k[1] ? `${k[1]} recall or flaw matches` : "no matching recall or flaw found";
      return `<li><b>${n + 1}.</b> ${esc(a.maker)} ${esc(a.model)} — ${esc(WORD[a.outcome] || "Could not check")} · ${esc(found)}${k[2] ? ` · ${k[2]} possible to review` : ""} <a class="tag" href="#results">Full details: Results tab →</a></li>`; }).join("");
    return `<div class="rank"><h4>Order by what the checks found</h4><ol class="ranklist">${rows}</ol>
      <p class="fine">Best on top. This is not an ASHA score and not a safety rating: real checks don't score ASHA yet, and "none found" is not proof.</p></div>`;
  }
  function realHTML(a) {
    const facts = arr(a.facts).map(f => { const vk = has(VERDICT, f.verdict) ? f.verdict : "could_not_check";
      const src = arr(a.sources).find(x => arr(f.from).includes(x.source)) || {};
      return `<tr class="${vk}"><td>${esc(f.label)}</td><td>${esc(f.value === null || f.value === undefined ? "—" : f.value)}</td>
        <td><span class="chip ${vk}">${esc(VERDICT[vk][0])}</span>${vk === "could_not_check" && f.truth ? ` <span class="truth">${esc(String(f.truth).replace(/_/g, " "))}</span>` : ""}${f.note ? `<br><small>${esc(f.note)}</small>` : ""}</td>
        <td>${esc(src.name || arr(f.from).join(", "))}<br><small>read ${esc(when(src.retrieved_at))}${src.from_cache ? " (saved copy)" : ""}</small></td></tr>`; }).join("");
    const rec = (r) => `<li><b>${esc(r.date)}</b> ${ext(r.url, r.title || r.id)} <small>· ${esc(MATCH[r.match] || "")}${arr(r.hazards).length ? " · hazard: " + esc(arr(r.hazards).join(", ")) : ""}${r.verdict !== "one_source_only" ? " · " + esc(r.note || r.verdict) : ""}</small></li>`;
    const flaw = (f) => `<li>${ext(f.url, f.id)} <b>${esc(f.severity || "unrated")}${num(f.score) !== null ? " " + esc(f.score) : ""}</b> <small>· published ${esc(f.published)} · ${esc(MATCH[f.match] || "")}${f.verdict !== "one_source_only" ? " · " + esc(f.note || f.verdict) : ""}</small><br><small>${esc(f.summary)}</small></li>`;
    const group = (list, fn, title) => { const m = arr(list).filter(x => x.match === "match"), p = arr(list).filter(x => x.match === "possible");
      return (m.length ? `<h5>${esc(title)}</h5><ul>${m.map(fn).join("")}</ul>` : "") + (p.length ? `<details><summary>${p.length} possible match${p.length === 1 ? "" : "es"}: check the model</summary><ul>${p.map(fn).join("")}</ul></details>` : ""); };
    const srcs = arr(a.sources).map(x => `<li>${esc(x.name)}: ${x.status === "ok" ? `read ${esc(when(x.retrieved_at))}${x.from_cache ? " (saved copy)" : ""}` : "could not check: " + esc(String(x.reason || "").replace(/_/g, " "))}${num(x.not_about_this_product) ? ` · ${esc(x.not_about_this_product)} result${x.not_about_this_product === 1 ? "" : "s"} not about this product left out` : ""} · ${ext(x.url, "what was asked")}</li>`).join("");
    return `<article class="ask"><header><h3>${esc(a.maker)} ${esc(a.model)}</h3><span class="out ${a.outcome === "checked" ? "shortlisted" : "could_not_check"}">${esc({checked: "Checked in public records", partly_checked: "Partly checked: see below"}[a.outcome] || "Could not check")}</span></header>
      <div class="scroll"><table class="facts"><thead><tr><th>Question</th><th>Found</th><th>Check</th><th>Source</th></tr></thead><tbody>${facts}</tbody></table></div>
      ${group(a.recalls, rec, "Recalls")}${group(a.flaws, flaw, "Published security flaws")}
      ${arr(a.left_out).length ? `<div class="red"><b>Left out:</b><ul>${arr(a.left_out).map(x => `<li>${esc(x.id)}: ${esc(x.why)}</li>`).join("")}</ul></div>` : ""}
      <details><summary>Where and when it looked</summary><ul>${srcs}</ul></details>
      ${arr(a.notes).map(n => `<p class="fine">${esc(n)}</p>`).join("")}<p class="fine">${esc(a.attested || "Not attested")} · signed by the verifier</p></article>`;
  }

  // ---------------------------------------------------------------- boot
  async function boot() {
    const DATA = JSON.parse($("coshop-data").textContent);   // data, never code
    C.load(DATA); S.sources = (DATA.sources && typeof DATA.sources === "object") ? DATA.sources : {};
    if (await detectDashboard()) S.mode = "dashboard";
    $("mode").textContent = S.mode === "dashboard" ? "Mode: dashboard for the local services (127.0.0.1)" : "Mode: in-browser — every agent runs in this page";
    $("dashonly").hidden = S.mode !== "dashboard";
    killState();
    paintBoard(); paintBasket(); paintCounts(); paintAsks(); paintJournal(); paintEvidence(); paintSetSum();
    paintReal();
    // A remembered #shop (browsers reopen the last address) is only useful where real checks can run:
    // elsewhere the page opens on How to use coshop. Tapping Shop afterwards still shows it.
    if (location.hash === "#shop" && !(S.dash && S.dash.real)) {
      try { history.replaceState(null, "", "#learn"); } catch (e) { location.hash = "learn"; }
    }
    window.addEventListener("hashchange", route); route();
    $("radd").addEventListener("click", () => { readReal(); if (real.items.length < 8) real.items.push({maker: "", model: ""}); saveReal(); paintReal(); });
    $("rgo").addEventListener("click", () => { realGo().catch(e => { $("rgo").disabled = false; $("rstatus").textContent = "Stopped: " + (e && e.message || e); }); });
    $("golearn").addEventListener("click", () => show("learn"));
    ["fault", "seed", "scores"].forEach(id => $(id).addEventListener("change", readSettings));
    const openCrit = (open) => { $("cpanel").hidden = !open; $("cshop").setAttribute("aria-expanded", String(open)); };
    $("cshop").addEventListener("click", () => openCrit($("cpanel").hidden));
    $("cbtn").addEventListener("click", () => { show("learn"); openCrit(true); $("criteria").scrollIntoView({block: "start"}); });
    $("cdone").addEventListener("click", () => { openCrit(false); $("cshop").focus(); });
    $("cpanel").addEventListener("click", (ev) => { const b = ev.target.closest("button"); if (!b) return;
      if (b.dataset.cid) toggleCount(b.dataset.cid);
      else if (b.dataset.preset === "all") setCounts(allCounts());
      else if (b.dataset.preset === "trunks") setCounts({lenses: [], trunks: TRUNKS.slice()});
      else if (b.dataset.preset === "canopy") setCounts({lenses: LENS_IDS.slice(), trunks: []}); });
    $("setreset").addEventListener("click", () => { Object.assign(prefs, {engines: {}, fault: 0, seed: 7, scores: true, counts: allCounts()});
      savePrefs(); paintBoard(); paintBasket(); paintCounts(); paintAsks(); paintEngines(); paintSetSum(); });
    await probe();
    $("add").addEventListener("click", () => { readBasket(); if (prefs.items.length < 8) prefs.items.push({need: "", budget_usd: 100, limits: []}); savePrefs(); paintBasket(); });
    $("reset").addEventListener("click", () => { prefs.items = JSON.parse(JSON.stringify(SAMPLE)); savePrefs(); paintBasket(); });
    $("fault").addEventListener("input", () => { $("faultv").textContent = Math.round($("fault").value * 100) + "%"; });
    $("go").addEventListener("click", start);
    $("kill").addEventListener("click", kill);
    $("jcopy").addEventListener("click", async () => { try { await navigator.clipboard.writeText(exportText()); $("jmsg").textContent = "Copied the journal as JSON."; } catch (e) { $("jtext").value = exportText(); $("jmsg").textContent = "Copy was refused here; the JSON is in the box below."; } });
    $("jdown").addEventListener("click", async () => {
      if (S.downloads) {   // inside Claude: the frame's own download step (the viewer confirms)
        try { await S.downloads.save({filename: "coshop-journal.json", data: exportText()}); $("jmsg").textContent = "Saved coshop-journal.json."; }
        catch (e) { $("jmsg").textContent = "The download was declined or refused; use Copy."; }
        return;
      }
      const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([exportText()], {type: "application/json"}));
      a.download = "coshop-journal.json"; a.click(); $("jmsg").textContent = "If no file appeared, this page cannot download here: use Copy."; });
    $("jfile").addEventListener("change", async (ev) => { const f = ev.target.files[0]; if (f) $("jmsg").textContent = await importText(await f.text()); });
    $("jpaste").addEventListener("click", async () => { $("jmsg").textContent = await importText($("jtext").value); });
    $("jclear").addEventListener("click", async () => { if (await typed("Clear the journal?", "clear journal", "Every saved run in this browser is removed. Export first if you want to keep them.")) { store.set(JOURNAL_KEY, []); paintJournal(); } });
    $("model").value = prefs.model; $("model").addEventListener("change", () => { prefs.model = $("model").value; savePrefs(); });
  }
  boot();
}
