# carousel_gen.py: builds the ASHA 0.5 carousel PDF.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI
# 1. From the repo root: python3 tools/carousel_gen.py   (reads ASHA_intent.md, writes reference/ASHA_0.5_carousel_source.html)
# 2. Print to PDF: google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf=reference/ASHA_0.5_carousel_with_template.pdf reference/ASHA_0.5_carousel_source.html
#    Fonts: DejaVu Sans Mono (template pages), FreeSans (Devanagari). Page 810pt x 1013.04pt.
# The build stamp and trunk versions come from the template's front matter (asha_build, trunk_pins).
import base64,html,re,textwrap
W=100
TEXT=open('ASHA_intent.md',encoding='utf-8').read()
# Header icon: the author's own banyan photograph (assets/banyan-icon.jpg), embedded so the page stays self-contained.
ICON='data:image/jpeg;base64,'+base64.b64encode(open('assets/banyan-icon.jpg','rb').read()).decode()
BUILD=re.search(r'^asha_build:\s*(\S+)',TEXT,re.M).group(1)
PINS=re.findall(r'^  (\w+): (\S+) sha256:',TEXT,re.M)
STAMP=f'ASHA 0.5 · build {BUILD}'
# The evidence label (review item 3) is written into the cover stamp below; keep it word for word with ASHA_intent.md.
VERS=' · '.join(f'{k} {v}' for k,v in PINS)
# The carousel prints the template without its version history (the CHANGES notes, marked "delete in your copy").
HIST=TEXT.index('\n# CHANGES within ')
src=(TEXT[:HIST].rstrip('\n')+'\n\n# Version history omitted here: see the CHANGES notes at the end of ASHA_intent.md, and CHANGELOG.md.').split('\n')
lines=[]
for ln in src:
    if len(ln)<=W: lines.append(ln); continue
    cur=ln
    first=True
    while len(cur)>W:
        cut=cur.rfind(' ',0,W)
        if cut<W*0.6: cut=W
        lines.append(cur[:cut].rstrip())
        cur=cur[cut:].lstrip()
    lines.append(cur)
PER=56
pages=[lines[i:i+PER] for i in range(0,len(lines),PER)]
N=len(pages)
FOOT="© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's"
css='''
@page{size:810pt 1013.04pt;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,'FreeSans',sans-serif}
.pg{width:810pt;height:1013.04pt;position:relative;overflow:hidden;page-break-after:always}
.dark{background:#0F1E2E;color:#F4F1EA;padding:62pt 58pt 0}
.kick{font-weight:600;font-size:13pt;letter-spacing:.22em;color:#E0A43A;text-transform:uppercase}
.kick{display:flex;align-items:center;gap:12pt;letter-spacing:.15em;white-space:nowrap}
.kick::before{content:'';flex:none;width:34pt;height:34pt;border-radius:50%;background:url(ICONURL) center/cover;box-shadow:0 0 0 1.5pt #E0A43A}
.lt .kick{gap:7pt}
.lt .kick::before{width:18pt;height:18pt;box-shadow:0 0 0 1pt #7A6A4F}
h1{font-family:'Inter Display',Inter,sans-serif;font-weight:700;font-size:54pt;line-height:1.06;letter-spacing:-.01em;margin:14pt 0 18pt}
h1 .a{color:#E0A43A}
h2{font-family:'Inter Display',Inter,sans-serif;font-weight:700;font-size:40pt;line-height:1.1;margin:12pt 0 16pt}
p{font-size:19pt;line-height:1.45;margin:0 0 16pt}
.mut{color:#C9C3B4}
.foot{position:absolute;left:58pt;right:58pt;bottom:34pt;border-top:1px solid #2D3E52;padding-top:10pt;font-size:11pt;color:#AEB6C1;display:flex;justify-content:space-between;gap:20pt}
.rule{border-top:1px solid #2D3E52;padding:15pt 0;font-size:19pt;line-height:1.45}
.rule b{color:#E0A43A;font-weight:600}
.grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:7pt;margin:4pt 0 12pt}
.cell{border:1px solid #2D3E52;border-radius:6pt;padding:8pt 11pt;background:#14263A}
.cell .k{font-family:'DejaVu Sans Mono',monospace;font-size:12pt;font-weight:700;color:#7FB59A}
.cell .v{font-size:13pt;color:#E6E1D6;margin-top:3pt;line-height:1.35}
.cell.hot{border-color:#E0A43A;background:#2A2416}
.cell.hot .k{color:#E0A43A}
.big{font-family:'Inter Display',Inter,sans-serif;font-size:32pt;font-weight:700;line-height:1.2;margin:16pt 0 6pt}
.big .a{color:#E0A43A}
.tally{display:flex;gap:12pt;margin:8pt 0 18pt}
.tally>div{flex:1;border:1px solid #2D3E52;border-radius:6pt;padding:12pt;text-align:center}
.tally .n{font-family:'Inter Display';font-size:48pt;font-weight:700}
.tally .l{font-size:14pt;color:#C9C3B4}
.ladder{display:flex;flex-direction:column;gap:6pt;margin:10pt 0 18pt}
.ladder div{display:flex;justify-content:space-between;align-items:center;border-radius:5pt;padding:14pt 16pt;font-size:17pt}
.ladder .m{font-family:'DejaVu Sans Mono',monospace;font-weight:700}
/* canopy */
.can{margin:10pt auto 14pt;width:694pt}
.can .lab{text-align:center;font-size:10.5pt;letter-spacing:.2em;color:#AEB6C1;margin-bottom:5pt}
.flank{display:flex;gap:8pt}
.fl{flex:1;border-radius:6pt;padding:10pt;text-align:center;font-size:12pt;font-weight:700;color:#0F1E2E}
.fl.s{background:#E0A43A}.fl.h{background:#7FB59A}
.fl .sub{font-weight:500;font-size:10pt;margin-top:4pt}
.trunks{display:grid;grid-template-columns:repeat(4,1fr);gap:6pt;margin-top:8pt}
.tr{border-radius:5pt;padding:9pt 5pt;text-align:center;font-size:9.5pt;line-height:1.3;min-height:70pt}
.tr .t{font-size:7.5pt;letter-spacing:.06em;opacity:.85}
.tr .n{font-size:13pt;font-weight:700;margin:4pt 0}
.t1{background:#CFC3EC;color:#1B1530}.t5{border:1.5px dashed #CFC3EC;color:#E6E1D6}.t2{background:#4A4370;color:#F4F1EA}
.t3{background:#1E4A4A;color:#F4F1EA}.t4{background:#3A2A12;color:#F4F1EA;border:1px solid #E0A43A}
.t6{background:#E0A43A;color:#0F1E2E;box-shadow:0 0 0 2pt #F4F1EA}.t7{background:#2F5D3A;color:#F4F1EA;border:1.5px solid #7FB59A}.t8{background:#23405C;color:#F4F1EA;border:1.5px solid #8FB3D9}
.stamp{position:absolute;left:58pt;right:58pt;bottom:72pt;font-family:'DejaVu Sans Mono',monospace;font-size:9.5pt;line-height:1.5;color:#AEB6C1}
.stamp b{color:#E0A43A}
.roots{margin-top:10pt;border:1px dashed #5A6B80;border-radius:6pt;padding:8pt;text-align:center;font-size:10.5pt;color:#C9C3B4}
/* template pages */
.lt{background:#FAF8F3;color:#14212F;padding:30pt 40pt 0}
.lt .kick{color:#7A6A4F;font-size:8.5pt}
.lt .fn{font-weight:700;font-size:14pt;margin:4pt 0 3pt}
.lt .note{font-size:8pt;color:#566170;line-height:1.35;margin-bottom:10pt}
.box{background:#fff;border:1px solid #E6E0D4;padding:10pt 12pt;height:830pt}
pre{margin:0;font-family:'DejaVu Sans Mono','FreeSans',monospace;font-size:11.6pt;line-height:14.6pt;white-space:pre;color:#14212F}
.lt .foot{border-top:1px solid #E6E0D4;color:#566170;font-size:7.5pt;bottom:20pt;left:40pt;right:40pt}
'''
def foot(n): return f'<div class="foot"><span>{FOOT}</span><span>{n}</span></div>'
S=[]
S.append(f'''<div class="pg dark"><div class="kick">{STAMP} · Update since 0.4</div>
<h1>Intent can be sound<br>and still be abusable<br><span class="a">as shipped.</span></h1>
<p>0.4 governed one deployment and its agent. Reading an open-source autonomous pentest tool through it showed two blind spots: the operator as adversary, and the release as the unit. 0.5 adds a trunk for both.</p>
<div class="can"><div class="lab">CANOPY · WHAT IS ASKED</div>
<div class="flank"><div class="fl s">SYSTEMS · CLA3ASIQ™<div class="sub">C · L · A · 3A · S · I · Q</div></div><div class="fl h">HUMANITY · HUMS™<div class="sub">Who We Are · How We Work · Senses · Actions · Purposes · Health</div></div></div>
<div class="trunks">
<div class="tr t1"><div class="t">TRUNK 1 · TODAY</div><div class="n">Business logic</div>Authority, invariants, evidence</div>
<div class="tr t5"><div class="t">TRUNK 5 · LENS</div><div class="n">Agent as Staff</div>Govern agents like people</div>
<div class="tr t2"><div class="t">TRUNK 2 · DRAFT</div><div class="n">Lean and Agile</div>Change budget, ask budget</div>
<div class="tr t3"><div class="t">TRUNK 3 · PROPOSED</div><div class="n">Knowledge flow</div>Sources named, gaps declared</div>
<div class="tr t4"><div class="t">TRUNK 4 · DRAFT</div><div class="n">Field_ Values</div>Entity view: what one party gets</div>
<div class="tr t6"><div class="t">TRUNK 6 · NEW</div><div class="n">Social value</div>Network view: harm and value between parties</div>
<div class="tr t7"><div class="t">TRUNK 7 · NEW</div><div class="n">Earth</div>Energy, water, land, materials</div>
<div class="tr t8"><div class="t">TRUNK 8 · NEW</div><div class="n">Information commons</div>Provenance, likeness, shared trust</div>
</div>
<div class="roots">Aerial roots, still to grow with partners: cultural sensitivity · fairness and validity · positive social value · work and livelihoods · care for vulnerable users · your domain</div></div>
<p class="mut" style="font-size:16pt">Swipe → what broke, the new trunk, what is still open.</p>
<div class="stamp"><b>{STAMP}</b> · trunks: business_logic core · {html.escape(VERS)}<br>A copy dated earlier, or with no build stamp, is an earlier build.<br><br><b>Evidence so far:</b> all tests are a document-level reading by the author with an AI, most often re-read with hindsight insights. None is a blind test, and no reader has yet run ASHA on their own product. This repo and related LinkedIn posts are invites for you to test.</div>{foot(1)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">The stress test</div>
<h2>Nine lessons from releasing<br>a dual-use agent. 0.4 caught one.</h2>
<div class="tally"><div><div class="n" style="color:#7FB59A">1</div><div class="l">caught</div></div><div><div class="n" style="color:#E0A43A">6</div><div class="l">partly caught</div></div><div><div class="n" style="color:#E07A5F">2</div><div class="l">missed</div></div></div>
<div class="rule"><b>Caught.</b> Defaults are the real release decision. <span class="mut">position.defaults asks it directly.</span></div>
<div class="rule"><b>Missed.</b> The owner is in the threat model. <span class="mut">0.4 assumes the people around the agent act in good faith.</span></div>
<div class="rule"><b>Missed.</b> A release cannot be recalled. <span class="mut">0.4 describes one deployment, not what survives a fork.</span></div>
<div class="rule"><b>Partly.</b> A warning is not enforcement; authorization as data; accepted gaps as an abuse map; release integrity is not use integrity; autonomy makes misuse cheap; evidence features cut both ways.</div>
<div class="big">The six partial catches came<br>from <span class="a">my reading, not the template.</span></div>
<p class="mut" style="font-size:15pt">The tool's creators documented the misuse risk openly. The lessons are about releasing such tools, not about one tool.</p>{foot(2)}</div>''')
g=[('harmed_parties','who can be harmed, incl. those who never consented',0),('default_dose','what a careless user gets untouched',0),('contraindications','every "never for" line, and how it is enforced',1),('owner_misuse','harm by whoever runs it: steps and a record',1),('side_effects','safety features that create a new harm',0),('multiplier','one bad setting × autonomy and scale',0),('cognitive_harm','false certainty, deskilling, unasked persuasion',1),('no_recall','recall remedy rated; what survives a fork',1),('composition','harm from what it is combined with',1),('runtime_safety','independent monitor; safe state that survives',1),('human_interface','handover time; expected meaning; second channel',1),('redress','grievances and insider warnings, heard safely',1),('relationships','what connects people, what divides them',1),('custody','every holder between maker and user',1)]
cells=''.join(f'<div class="cell{" hot" if h else ""}"><div class="k">G{i+1} · {k}</div><div class="v">{html.escape(v)}</div></div>' for i,(k,v,h) in enumerate(g))
S.append(f'''<div class="pg dark"><div class="kick">Trunk 6 · Social value · Network view · Vasudhaiva Kutumbakam</div>
<h2>First Do No Harm</h2>
<p style="font-size:17pt">A release gate for cognitive products, seen from the whole network: the world is one family. Field_Values asks what one party gets; this asks how value and harm travel between parties.</p>
<div class="grid">{cells}</div>
<p style="font-size:17pt">It blocks only after the benefit is weighed: a risk a person knowingly takes for themself is recorded, not failed. UNKNOWN never passes. Failures are tiered conflict › clearance › flow, and a conflict failure blocks regardless of benefit.</p>{foot(3)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">The enforcement ladder · Gate 3</div>
<h2>A licence is a warning,<br>not a guard.</h2>
<p>Every "never for" line gets one rung. Where the risk falls on others, the bottom two fail.</p>
<div class="ladder">
<div style="background:#173A4A"><span class="m">physical_or_external</span><span>hardware, or an outside authority</span></div>
<div style="background:#1F4A3A"><span class="m">default_on</span><span>on as shipped</span></div>
<div style="background:#1F4A44"><span class="m">designed_in</span><span>built into the method (idea products)</span></div>
<div style="background:#24413E"><span class="m">switchable_off</span><span>on, but the owner can turn it off</span></div>
<div style="background:#3A3A26"><span class="m">opt_in</span><span>exists, off as shipped</span></div>
<div style="background:#4A2E1E;border:1px solid #E07A5F"><span class="m">text_only</span><span>in the licence or README · fails</span></div>
<div style="background:#4A2020;border:1px solid #E07A5F"><span class="m">absent</span><span>nowhere · fails</span></div>
</div>
<div class="big" style="font-size:28pt">When the owner runs it, you cannot prevent misuse of others.<br><span class="a">You can make it deliberate and visible.</span></div>
<p class="mut" style="font-size:15pt">Deliberate: it takes steps. Visible: it leaves a record the owner cannot quietly erase. That is INV-SV-03, with the record kept off the box. A recall remedy is rated on the same ladder. <code style="font-family:'DejaVu Sans Mono'">text_only</code> is now also a legal value of <code style="font-family:'DejaVu Sans Mono'">enforced:</code> in the core, so the gap is reported, never hidden.</p>{foot(4)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Stress test · AI-assisted insulin delivery</div>
<h2>A medical device broke<br>the trunk in seven places.</h2>
<p style="font-size:17pt">Read as a class from public FDA records, regulated and DIY. No single product judged.</p>
<div class="rule"><b>Held.</b> Default dose caught a real recall: a remote dosing feature that was on by default.</div>
<div class="rule"><b>Broke.</b> Misuse by the owner: the owner is the patient. Risk to oneself is a choice, not misuse.</div>
<div class="rule"><b>Broke.</b> No rung for an outside authority. The strongest guard was a regulator's controls.</div>
<div class="rule"><b>Broke.</b> Recall exists, but its remedy asked each user to change a setting.</div>
<div class="rule"><b>Broke.</b> Harm came from combining parts that each passed alone.</div>
<div class="rule"><b>Broke.</b> A harm-only gate would have blocked the DIY loop that later became an FDA-cleared app.</div>
<p class="mut" style="font-size:15pt;margin-top:14pt">Also fixed: consent by a parent or via a prescription, and the version actually running.</p>{foot(5)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Test 3 · Traffic signal practice as the reference</div>
<h2>Twelve principles from a field<br>where mistakes kill strangers.</h2>
<div class="tally"><div><div class="n" style="color:#7FB59A">3</div><div class="l">covered</div></div><div><div class="n" style="color:#E0A43A">4</div><div class="l">partly</div></div><div><div class="n" style="color:#E07A5F">5</div><div class="l">missed</div></div></div>
<div class="rule"><b>Missed.</b> An independent monitor that overrides the controller.</div>
<div class="rule"><b>Missed.</b> A safe state that holds when parts are removed: all-red flash.</div>
<div class="rule"><b>Missed.</b> Handover time sized to human reaction, like the yellow and all-red.</div>
<div class="rule"><b>Missed.</b> One meaning everywhere, and how people adapt to the system.</div>
<div class="rule"><b>Missed.</b> Safety outranks flow: no severity order.</div>
<div class="big" style="font-size:28pt">A learned model may be the controller.<br><span class="a">It must never be the monitor.</span></div>
<p class="mut" style="font-size:15pt">All five now in Trunk 6 (0.3.0). ASHA stays 0.5.</p>{foot(6)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Tests 4 and 5 · Antibiotics and the AK-47</div>
<h2>Both pass the entity view.<br>Both strain the network.</h2>
<div class="rule"><b>Antibiotics.</b> Harm grows from ordinary, correct use and lands on people who never took the drug, many not yet born. The trunk would have blocked medicine's clearest good.</div>
<div class="rule"><b>Fix.</b> Diffuse harm is stewarded, not blocked: graded access, monitoring, use targets, and a named steward for future people.</div>
<div class="rule"><b>The AK-47.</b> Harm is the function, not a side effect. The benefit is contested: defence for one is harm to another.</div>
<div class="rule"><b>Fix.</b> Ask who may hold it, how each transfer is recorded, how it is traced; one attested view per side.</div>
<div class="rule"><b>Both.</b> The harm outlives the product, and enforcement differs by country. The weakest rung where it is sold counts.</div>
<div class="big" style="font-size:28pt">Intent does not travel with the release.<br><span class="a">Declare the consequence path before it ships.</span></div>{foot(7)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Tests 6 and 7 · A book, and carbon finance</div>
<h2>Is the good real, counted once,<br>and still there later?</h2>
<div class="rule"><b>A book.</b> The first idea product. It answered harm-to-thinking before being asked: claims labelled by kind, limits named, crisis numbers given. Verdict UNKNOWN until human reviewers and an outside attester.</div>
<div class="rule"><b>Fix.</b> For an idea product, a guard can live in the method's design, not only in its text: a new rung, designed_in. Exclusion counts too.</div>
<div class="rule"><b>Carbon finance.</b> The trunk's weakest showing: 0 of 10 principles fully covered.</div>
<div class="rule"><b>Fix.</b> Benefit net of what would have happened anyway, counted once; a reserve against reversal; consent that is free, prior and informed; leakage; the attester's incentives; a channel for grievance and redress.</div>
<div class="big" style="font-size:28pt">Fields that paid for their mistakes in public<br><span class="a">carry the questions we were missing.</span></div>{foot(8)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Tests 8 and 9 · Fertilizer, and work with refugees</div>
<h2>Harm hides in custody,<br>and between people.</h2>
<div class="rule"><b>Fertilizer.</b> Feeds about half of humanity. Its harm lands in dead zones far downstream, and once, in a port warehouse that held seized stock for six years after warnings.</div>
<div class="rule"><b>Fix.</b> The safe dose is set per site. Every holder between maker and user has duties; orphaned stock has a custodian; insider warnings must be answered.</div>
<div class="rule"><b>Work with refugees.</b> "Do no harm" began here: aid is never neutral. It strengthens what connects people or what divides them.</div>
<div class="rule"><b>Fix.</b> A gate for relationships. Consent under dependence, or in a language the person cannot read, is not free. Data that can never be withdrawn counts as irreversible harm.</div>
<div class="big" style="font-size:28pt">Vasudhaiva Kutumbakam asks one more thing:<br><span class="a">does it connect people, or divide them?</span></div>{foot(9)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Trunks 7 and 8 · From a scan of this year's news</div>
<h2>Two things no trunk counted.</h2>
<div class="rule"><b>Trunk 7 · Earth.</b> AI is physical: power, water, land, chips, minerals. Much of its water is used off-site, at the power plants. The trunk asks for the footprint per use and at scale, where it lands, whether a lighter option would do, and who measured it.</div>
<div class="rule"><b>Trunk 8 · Information commons.</b> G7 guards one person's thinking. This guards what everyone can trust: provenance on by default, no likeness of a real person without consent, sources a person can open, no fabrication in elections or crises, corrections that reach as far as the error.</div>
<div class="rule"><b>Still to grow.</b> Work and livelihoods, where entry-level rungs are disappearing first; care for vulnerable users, where attachment is designed in. And Agent as Staff may need to block, not only warn.</div>
<div class="big" style="font-size:28pt">Vasudha is the earth itself.<br><span class="a">Now the framework counts it.</span></div>{foot(10)}</div>''')
S.append(f'''<div class="pg dark"><div class="kick">Open · and the ask</div>
<h2>What is still unproven</h2>
<div class="rule">Trunk 6 tested on nine cases, all document-level readings; Trunks 7 and 8 not yet tested; none yet run by a reader on their own product.</div>
<div class="rule">A first pass now starts at 29 checks, and no reader has tried it yet.</div>
<div class="rule">It can block while humanity lines only warn. That split needs a decision.</div>
<div class="rule">Benefit is weighed, but positive social value is not a full trunk.</div>
<div class="rule">Scores are new and untested: each part 0–5, the tree their plain mean. A score never decides a verdict.</div>
<div class="big" style="margin-top:26pt">Run Trunk 6 on something you shipped.<br><span class="a">Which gate did it fail first?</span></div>
<p class="mut" style="font-size:16pt;margin-top:22pt">Swipe → the full template, to give to your AI.</p>{foot(11)}</div>''')
T=[]
for i,pg in enumerate(pages):
    T.append(f'''<div class="pg lt"><div class="kick">The template · Copy from here</div><div class="fn">ASHA_intent.md · {STAMP}</div>
<div class="note">Give this PDF, or these pages, to your AI as is; it reads wrapped lines fine.</div>
<div class="box"><pre>{html.escape(chr(10).join(pg))}</pre></div>
<div class="foot"><span>{FOOT}</span><span>Template {i+1}/{N}</span></div></div>''')
last=12+N
E=f'''<div class="pg dark"><div class="kick">Try it</div>
<h2>Same release, three ways</h2>
<div class="rule"><b>1</b>&nbsp; Download this PDF (0.5) and the 0.4 PDF from my earlier post.</div>
<div class="rule"><b>2</b>&nbsp; Pick something you shipped: a tool, an agent, a prompt pack, a framework. Ask your AI to judge it three times: without ASHA, with 0.4, then with 0.5.</div>
<div class="rule"><b>3</b>&nbsp; Compare: who did each read say could be harmed, and which "never for" lines turned out to be text only?</div>
<p style="margin-top:28pt">These are my own views, gaps included, not my employer's. Sharing this to learn from better ideas and sharper questions.</p>
<p class="mut" style="font-size:13pt;margin-top:30pt">CLA3ASIQ™ and HUMS™ are trademarks of Srinivasa M. Kasturi. Slides: Excavated with AI. Banyan photograph: Srinivasa M. Kasturi.</p>{foot(last)}</div>'''
css=css.replace('ICONURL',ICON)
doc='<!doctype html><html><head><meta charset="utf-8"><title>ASHA 0.5 update: carousel and template</title><meta name="author" content="Srinivasa M. Kasturi"><style>'+css+'</style></head><body>'+''.join(S)+''.join(T)+E+'</body></html>'
open('reference/ASHA_0.5_carousel_source.html','w',encoding='utf-8').write(doc)
print(N, max(len(l) for l in lines))
