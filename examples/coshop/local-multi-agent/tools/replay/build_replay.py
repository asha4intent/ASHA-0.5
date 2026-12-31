# ASHA 0.5.i.coshop · tools/replay/build_replay.py — turn a run log into the replay page (every beat comes from a log line)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
import json, os, re, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "run.jsonl")
ev = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
for i, e in enumerate(ev):
    e["i"] = i + 1
    e["r"] = datetime.fromisoformat(e["occurred_at"].replace("Z", "+00:00")).timestamp()
SRC = {"cpsc_recalls": ("cpsc", "CPSC recalls"), "nvd_cves": ("nvd", "NVD flaws")}
PURPLE, GREEN, BLUE, RED, GREY, AMBER, ORANGE = "#5b3fb8", "#0f6e56", "#1b5aa6", "#a3281d", "#6f6e68", "#8a5a00", "#b4501f"
total = len(ev)
cut = max(i for i, e in enumerate(ev) if e["event_type"] == "done" and e["agent"] == "verifier") + 1
ev = ev[:cut]
logline = {"n": 0}
beats, state = [], {"pass": 0, "k": 0, "last_r": None, "s": 3.2}


def passes_upto(idx):
    return sum(1 for e in ev if e["i"] <= idx and e["event_type"] == "decision" and e.get("decision") == "allow")


def add(e, hops, who, c, text, kind="", sub=None, gap=1.2):
    b = {"s": round(state["s"], 2), "hops": hops, "ent": {"who": who, "c": c, "k": kind, "text": text},
         "log": e["i"], "pass": passes_upto(e["i"]), "sub": sub or {}}
    beats.append(b)
    state["s"] += max(gap, 0.3 + 0.4 * len(hops))


def hop(a, b, label, col=GREY):
    return {"a": a, "b": b, "label": label, "col": col}


counts = {}
nxt = {}
for i, e in enumerate(ev):   # helper answers follow the fetcher's lookup: pair them by chunk and claim order
    if e["event_type"] == "real_lookup":
        counts.setdefault((e["agent"], e["source_id"]), []).append(e)
fin = 0
prev = None
for e in ev:
    t = e["event_type"]
    if prev is not None and e["r"] - prev > 10 and t in ("lookup", "done"):
        add(e, [], "Fetcher", GREY, "Waiting. NVD allows 5 lookups per 30 seconds, so the fetcher waits. It never retries to catch up.",
            "warn", {"fetcher": "waiting for NVD's limit"}, gap=2.6)
    if t in ("decision", "unit_start", "unit_admitted", "kill", "real_plan"):
        continue
    prev = e["r"]
    if t == "human_session":
        add(e, [hop("you", "guardian", "open session")], "You", GREY, "Open a session. Only this page can ask the guardian for anything.", sub={"you": "session open"})
    elif t == "plan_proposed":
        n = e.get("count")
        add(e, [hop("planner", "guardian", f"plan: {n} lookups")], "Planner", PURPLE, f"Proposes {n} lookups: search words only, no pages, no buying.", sub={"planner": f"{n} lookups planned"})
        add(e, [hop("guardian", "you", "preview")], "Guardian", ORANGE, "Shows you every lookup first. Nothing is sent yet.", sub={"you": "reading the preview"}, gap=2.0)
    elif t == "human_confirm":
        add(e, [hop("you", "guardian", "I confirm these lookups")], "You", GREEN, "Types the confirmation. Only now can the fetcher act, and only on these lookups.", "ok", {"you": "confirmed"}, gap=2.0)
    elif t == "dispatch":
        k = int(e["peer"].split("-")[1])
        add(e, [hop("planner", f"h{k}", f"product {k}")], "Planner", PURPLE, f"Gives product {k} to Helper {k}.", sub={f"h{k}": "has a product"}, gap=0.9)
    elif t == "lookup":
        sid = e.get("source_id"); node, name = SRC[sid]
        cid = e.get("claim_id", "")
        m = re.match(r"p(\d)-", cid)
        if m:
            k = int(m.group(1)); h = f"h{k}"
            if e.get("decision") == "ok":
                # the matching helper answer, in the same order
                cnt = next((x for x in counts.get((f"helper-{k}", sid), []) if x["i"] > e["i"]), None)
                c = cnt.get("count") if cnt else None
                txt = (f"Helper {k} · {name}: {c} possible match{'es' if c != 1 else ''} found." if c else f"Helper {k} · {name}: none found. That is not proof it is safe.")
                add(e, [hop(h, "guardian", "may I look?"), hop("guardian", "fetcher", "pass issued", ORANGE), hop("fetcher", node, "lookup")],
                    f"Helper {k}", GREEN, txt, "", {node: "answered", f"h{k}": f"{name.split()[0]} done"})
            else:
                add(e, [hop(h, "guardian", "may I look?"), hop("guardian", "fetcher", "pass issued", ORANGE), hop("fetcher", node, "lookup"), hop(node, "fetcher", "refused (429)", RED)],
                    "Fetcher", RED, f"{name} said no (429). One request, no retry, no workaround: could not check.", "bad", {node: "said no", f"h{k}": "could not check"})
        else:   # re-read by the verifier
            first = not state["k"]; state["k"] += 1
            add(e, [hop("verifier", "guardian", "re-read by ID"), hop("guardian", "fetcher", "pass issued", ORANGE), hop("fetcher", node, "by ID")],
                "Verifier", BLUE, ("Re-reads each record itself by ID. A helper's copy is never trusted." if first else f"Re-reads another record by ID ({name})."), "", {"verifier": "re-reading"})
    elif t == "done":
        fin += 1; d = e.get("decision")
        txt = {"checked": "Product finished: checked. Both sources answered and the records were re-read.",
               "partly_checked": "Product finished: partly checked. One source refused, so it is marked, not guessed."}.get(d, "Product finished: " + str(d))
        add(e, [hop("verifier", "guardian", "result")], "Verifier", GREEN if d == "checked" else AMBER, txt, "ok" if d == "checked" else "warn",
            {"verifier": f"{fin} of 3 finished"}, gap=1.3)

beats[-1]["log"] = total   # the run's last entries are the units stopping
end = state["s"] + 1.0
data = {"beats": beats, "total_log": ev[-1]["i"], "intro": 2.6, "intro_tag": f"Practice data · {total} signed log entries · no product words", "outro_at": round(end, 2), "duration": round(end + 6.5, 2),
        "outro": ["Nothing bought. No sign-in. No keys.", f"Every call went through the guardian: {passes_upto(ev[-1]['i'])} one-use passes issued.",
                  "One source refused. The answer says so instead of guessing.", f"The log holds hashes, not product words: {total} signed entries, chain verified."],
        "outro_tag": "Practice data (stand-in sources) · replayed from the run's own log"}
tpl = open(os.path.join(HERE, "replay.template.html"), encoding="utf-8").read()
out = tpl.replace("/*DATA*/null", json.dumps(data))
open(os.path.join(HERE, "replay.html"), "w", encoding="utf-8").write(out)
print(f"{len(beats)} beats, {data['duration']} s, log {data['total_log']}/{total}")
