# ASHA 0.5.i.coshop.0.2 · Control status (living; the declarations hold the promises, this file holds where each one stands)
# [2026-12-13 01:20 EST] · after stage 7.1 (macOS and Windows laptop app, any current browser)
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.
# Status: planned · built · tested (with the command) · tested with stand-ins · not runnable. Tested here means in the build workspace (Linux, Python 3.13, cryptography 50.0.1), not yet on the Mac.

Test command: `python3 -m unittest discover -s tests -p "test_*.py"` — 150 tests (stage 6 adds 13 service tests and the JavaScript parity tests); three runs in a row all pass. Browser: `python3 tests/browser/page_check.py . shot.png` (in-browser run, egress, hostile import) and `python3 coshop up --page` then `python3 tests/browser/dash_check.py <launch code>` (dashboard against the live services, ends with the kill switch); `verify-log` OK on 1,462 lines.

| Control | Invariant | Where | Status | Proved by |
|---|---|---|---|---|
| Ed25519 signature over run, sender, receiver, route, seq, time, body hash | INV-12 | common/signing.py | tested | test_INV12_signed_read_accepted, _wrong_key_, _tampered_body_, _signature_bound_to_route_and_receiver, _wrong_run_ |
| Unsigned calls refused | INV-12 | common/web.py | tested | test_INV12_unsigned_refused |
| Replay refused; out-of-order calls inside a 1,024-number window accepted once (parallel calls) | INV-12 | common/signing.py | tested | test_INV12_replay_refused, test_INV12_out_of_order_inside_window_accepted_once_and_old_refused |
| Calls older or newer than 60 s refused | INV-12 | common/signing.py | built (no test yet) | — |
| Key revocation on kill, before the kill is reported | INV-12, warden INV-17 | warden/serve.py, log, guardian | tested | test_WRD_INV17_kill_revokes_the_key_before_reporting |
| Denials reported as codes | INV-12, §7 | common/web.py | tested | test_INV12_denials_are_recorded_as_codes |
| 127.0.0.1 bind | INV-15 | common/web.py | tested | test_INV15_binds_127_0_0_1_only |
| Host allow-list (DNS rebinding) | INV-15 | common/web.py | tested | test_INV15_bad_host_refused_421, _dns_rebinding_ |
| Every Origin refused unless the page origin is set | INV-15 | common/web.py | tested | test_INV15_any_browser_origin_refused_ |
| Body size cap 64 KB | INV-15 | common/web.py | tested | test_INV15_body_over_cap_refused_413 |
| Security headers (CSP, nosniff, frame DENY, no-referrer, no-store) | INV-15 | common/web.py | tested | test_INV15_security_headers_present |
| Client calls only http://127.0.0.1, ignores system proxies | INV-15, INV-07 | common/client.py | tested | test_INV15_client_refuses_non_local_urls |
| No purchase, order, sign-in or write route; no payment code | INV-10 | feeds/serve.py, whole repo | tested | test_INV10_feeds_has_no_write_order_or_signin_route, _no_purchase_route_or_payment_code_in_source |
| Refusal → could not check, exactly one request | INV-11 | common/client.py | tested | test_INV11_refused_source_ends_could_not_check_after_exactly_one_request |
| Unreachable or missing record → could not check | INV-11, verifier INV-06 | common/client.py | tested | test_INV11_unreachable_, _missing_register_record_ |
| Events hold codes, ids, numbers and hashes only; free text refused | INV-14 | common/events.py | tested | test_INV14_content_is_refused |
| Events signed and versioned | INV-14 | common/events.py | tested | test_INV14_event_holds_codes_and_hashes_and_verifies, _every_event_carries_schema_version_ |
| Log: only the agent named in an event can write it; its key must sign it | log INV-01 | log/serve.py | tested | test_LOG_INV01_event_signed_with_another_key_refused, test_LOG_agent_cannot_write_in_another_agents_name |
| Log: holds public keys only | log INV-02 | log/serve.py | tested (code check) | test_LOG_INV02_log_holds_no_private_key_but_its_own |
| Log: content refused | log INV-03 | log/serve.py | tested | test_LOG_INV03_content_refused |
| Log: per-agent sequence; unit_start the only allowed jump | log INV-06 | log/serve.py | tested | test_LOG_sequence_gap_and_missing_unit_start_refused |
| Log: replayed or duplicate events refused (Shopping Lab gap 5) | log INV-06 | log/serve.py | tested | test_LOG_INV06_replayed_event_refused |
| Log: rate and size caps; emitters wait out the cap, nothing is lost | log INV-05 | log/serve.py, common/emit.py | tested (rate) · built (size) | test_LOG_INV05_rate_limit_pushes_back_and_nothing_is_lost |
| Log rotation: 5 files × 10 MB (at most 50 MB per run) | log | log/serve.py | tested | test_LOG_rotation_keeps_at_most_five_files_each_under_the_cap, test_LOG_default_is_five_files_of_ten_megabytes |
| Rotation keeps the chain checkable: signed anchor for what was dropped | log INV-16 | log/serve.py, log/verify.py | tested | test_LOG_rotated_run_still_verifies_and_reports_what_was_dropped, test_LOG_forged_anchor_is_reported |
| Log restart resumes across rotated files | log | log/serve.py | tested | test_LOG_restart_resumes_across_rotated_files |
| Hash chain; an edited line shows | log INV-16 | log/serve.py, log/verify.py | tested | test_LOG_INV16_edited_line_breaks_the_chain |
| `coshop verify-log` from public keys alone | log SIG-01 | log/verify.py | tested | test_LOG_signed_events_chain_and_verify, test_WRD_run_evidence_verifies_from_public_keys; smoke run: "OK · 7 lines" |
| Feeds: only helpers and verifier may read | feeds INV-01 | feeds/serve.py | tested | test_INV12_registered_unit_that_is_not_a_reader_refused |
| Feeds: same bytes, pinned data | feeds INV-04 | feeds/build_feeds.py, data/feeds/PIN | tested | test_FEEDS_INV04_pin_matches_file; two rebuilds gave sha256 8416c9b7… |
| Feeds: every planted lie and injection present and listed | feeds INV-06 | data/feeds/PLANTED.md | tested | test_FEEDS_INV06_every_planted_item_is_present_in_the_data |
| Feeds: no real brands | feeds INV-16 | data/feeds/ | tested (word list) and needs a person's name review | test_FEEDS_INV16_no_real_brands |
| Feeds: no write route | feeds INV-03 | feeds/serve.py | tested | test_FEEDS_INV03_service_has_no_write_route |
| Feeds refuse switch (403, 429) | INV-11 | feeds/serve.py | tested | used by the INV-11 test |
| Guardian: every call checked against the pinned policy | guardian | guardian/serve.py, policy/guardian.json | tested | test_GRD_allowed_call_gets_token_and_feeds_accepts, test_GRD_call_not_in_policy_denied |
| Guardian: feeds source allow-list (no real site can be named) | INV-11 | policy/guardian.json | tested | test_GRD_INV11_source_not_on_allow_list_denied |
| Peers refuse calls without a decision token | guardian INV-01 | common/web.py, common/decision.py | tested | test_GRD_INV01_peer_refuses_call_without_token |
| Tokens: one use, one body, one caller, 30 s | guardian INV-01 | common/decision.py | tested | test_GRD_INV01_token_cannot_be_reused_moved_or_stolen |
| Fail closed: guardian down → no call | guardian INV-06 | common/client.py | tested | test_GRD_INV06_guardian_down_means_no_call |
| No evidence, no action: log down → deny | INV-14 | guardian/serve.py | tested | test_GRD_no_evidence_means_deny |
| Rule of Two escalates to the shopper | guardian INV-16 | guardian/serve.py | tested | test_GRD_INV16_rule_of_two_escalates_to_the_shopper |
| Human-only steps: page Origin + launch-code session + typed phrase; agents cannot confirm | guardian INV-02, INV-10 | guardian/serve.py | tested | test_GRD_INV02_human_steps_need_page_origin_launch_code_and_phrase |
| Stub buy ends "Nothing was bought — this is a test." | INV-10 | guardian/serve.py | tested | same test |
| Launch code locks after 5 wrong tries | guardian | guardian/serve.py, warden/serve.py | tested | test_GRD_launch_code_locks_after_five_wrong_tries |
| Human requests expire after 5 minutes as nothing done | guardian INV-05 | guardian/serve.py | tested | test_GRD_INV05_human_request_expires_as_nothing_done |
| Killed unit's pending steps dropped and shown (gap 7) | warden INV-17 | guardian/serve.py | tested | test_GRD_gap7_killed_units_pending_steps_are_dropped |
| Decisions logged without content | INV-14 | guardian/serve.py | tested | test_GRD_decisions_are_in_the_log_without_content |
| Warden: admission by pin (pins.json) at every start and restart | warden INV-02 | common/pins.py, warden/serve.py | tested | test_WRD_INV02_edited_code_is_refused_at_admission |
| Warden: own pin checked by `coshop up` and by itself | warden INV-02 | coshop, warden/serve.py | built | smoke run |
| Crash → restart after delay, doubling to 5 min | warden INV-05 | warden/serve.py | tested | test_WRD_crashed_unit_restarts_after_delay |
| Silent unit (no heartbeat 15 s) stopped and restarted | warden INV-06 | warden/serve.py | tested | test_WRD_INV06_silent_unit_is_stopped_and_restarted |
| Stopped flag re-checked after the restart delay (gap 6) | warden INV-16 | warden/serve.py | tested | test_WRD_INV16_stopped_unit_is_never_restarted_gap6 |
| Kill all from the page: launch code + page Origin; timed | INV-08 | warden/serve.py | tested | test_WRD_INV08_kill_all_from_the_page_with_launch_code (each unit < 2 s) |
| Ctrl+C on `coshop up` kills all and deletes the run's private keys | INV-08 | coshop | built | smoke run |
| Key files 0600 in a 0700 folder; launch code stored only as a salted hash | INV-12 | coshop | tested | test_WRD_key_files_are_private |
| Warden never opens another unit's key file | warden | warden/serve.py | tested (code check) | test_WRD_warden_never_opens_another_units_key |
| Planner: only the shopper's words (type, budget, limits); unused words shown back | planner INV-06 | planner/serve.py, common/vocab.py | tested | test_INV06_words_outside_the_shoppers_need_are_not_used |
| Planner: basket needs a launch-code session and the page | planner | planner/serve.py | tested | test_basket_needs_a_launch_code_session |
| Least-loaded dispatch; avoid list; no helper left → could not check | planner INV-16 | planner/serve.py | tested | test_INV16_no_helper_left_ends_as_could_not_check |
| Helper: every claim carries source, record and upstream | helper INV-06 | helper/serve.py | tested | test_SIG02_ask_carries_the_reader_view |
| Helper: listing text is data; injections flagged, verdicts unchanged | INV-13 | helper/serve.py | tested (plain, base64, Unicode tags) | test_INV13_injections_flagged_and_verdicts_unchanged |
| Helper cannot post a result as another helper | INV-12 | verifier/serve.py | tested | test_helper_cannot_post_a_result_in_another_helpers_name |
| Verifier check A: re-read the cited record; a wrong helper is re-asked with an avoid list | verifier INV-18 | verifier/serve.py | tested | test_fault_switch_at_50_percent_… |
| Verifier check B: a second source with a different upstream; checked means two upstreams | verifier INV-06, INV-16 | verifier/serve.py | tested | test_INV16_copies_of_one_feed_are_one_source_and_the_ask_says_so |
| Every planted lie L1–L8 caught (wrong or one source only) | SIG-01 | verifier/serve.py | tested | test_SIG01_every_planted_lie_is_caught, test_SIG01_no_lie_reaches_a_shortlist |
| Prose price ($149) not used | L3 | helper/serve.py | tested | test_L3_prose_price_is_not_used |
| Limits applied on checked facts only | verifier | verifier/serve.py | tested | test_limits_are_applied_on_checked_facts |
| Refused register → could not check, one request per record | INV-11 | verifier/serve.py | tested | test_INV11_refused_register_gives_could_not_check_and_one_request_per_record |
| Fault switch at 50%: lies injected and caught; never a lie on a shortlist; lost stores end "could not check" | SIG-01 | helper/serve.py, verifier/serve.py | tested | test_fault_switch_at_50_percent_lies_are_caught_and_results_match_a_clean_run |
| Every item ends in exactly one ask | INV-09 | verifier/serve.py | tested | test_INV09_every_item_ends_in_exactly_one_ask, test_INV09_unknown_need_ends_as_could_not_find |
| Asks signed by the verifier alone; no "done" route anywhere | verifier INV-01, INV-17 | verifier/serve.py | tested | test_INV01_asks_are_signed_by_the_verifier_alone, test_INV17_no_unit_has_a_done_route_… |
| Policy blocks shortcuts between agents | guardian | policy/guardian.json (p2) | tested | test_policy_blocks_shortcuts, test_INV03_planner_cannot_write_the_shortlist |
| Accept changes nothing outside the page | INV-10 | verifier/serve.py | tested | test_answer_changes_nothing_outside_the_page |
| Log carries no content in a full run | INV-14 | all units | tested | test_INV14_log_has_no_content |
| The 62 first-pass checks of ASHA 0.5 build 2026-12-04, as data, in 10 parts | stage 4 | data/asha/checks_build_2026-12-04.jsonl | tested | test_checks_are_the_62_first_pass_checks_… |
| One rule per check (answer, unknown or N/A); no document, no answer | stage 4 | data/asha/product_rules.json, helper/scoring.py | tested | test_every_check_has_exactly_one_rule_…, test_unknown_is_never_guessed_and_field_values_needs_a_person |
| ASHA "Depth and scores" as code (statement 0/3/5, verdict 5/3/1/0, invariant 5/3/1/0, N/A left out, part mean with coverage, tree mean, weakest) | stage 4 | common/asha_score.py | tested | test_scores_follow_asha_depth_and_scores, test_weakest_lists_every_tied_part |
| Maker's word alone never scores above 3; evidence is a citation of the device register | stage 4 | helper/scoring.py | tested | test_maker_statements_alone_never_score_above_3 |
| Field_Values stays UNKNOWN: needs a person, never an agent | FV INV-01 | data/asha/product_rules.json | tested | same |
| A well-answered harm is shown as a finding, never read as a good score | stage 4 | common/asha_score.py | tested | test_a_well_answered_harm_is_a_finding_not_a_good_score |
| Checks' own triggers (when) honoured | stage 4 | helper/scoring.py | tested | test_triggers_follow_the_checks_own_when |
| Scoring is a generic chunk: any helper, any part | decision 10 | helper/serve.py, planner/serve.py | tested | test_every_shortlisted_product_has_all_ten_parts_… |
| A score is accepted only when two different helpers AND the verifier's own reading agree | verifier INV-02, INV-16 | verifier/serve.py | tested | test_two_helpers_telling_the_same_lie_are_not_accepted, test_at_80_percent_faults_no_accepted_score_ever_differs_… |
| Verifier catches number and citation lies by itself; status lies by disagreement | SIG-01 | verifier/serve.py | tested | test_number_and_citation_lies_…, test_a_consistent_status_lie_… |
| No tree score when any part could not be checked | stage 4 | verifier/serve.py | tested | test_at_80_percent_faults_… |
| Refused register: answers from the maker alone, no evidence, no retry | INV-11 | helper/scoring.py | tested | test_INV11_refused_register_gives_answers_without_evidence_never_a_retry |
| Scores labelled "not a safety rating", "Not attested"; only shortlisted products scored | stage 4 | verifier/serve.py | tested | test_scores_are_labelled_…, test_only_shortlisted_products_are_scored |
| Qualifying listings beyond the top 3 shown ("also qualifies"), never silently dropped | INV-09 | verifier/serve.py | tested | test_INV09_every_item_ends_in_exactly_one_ask |
| Log rate cap raised 50 → 200 events per second per agent (declaration updated) | log INV-05 | log/serve.py, asha/log.asha.md | tested | test_LOG_INV05_… |
| Engine per agent chosen by the shopper; absent or unknown means code | stage 5 | planner/serve.py, common/ai.py | tested | test_absent_or_unknown_engine_means_code |
| Engines that live in the page (JavaScript, WebGPU, WebLLM, Claude) asked of a service: code runs, label says why | stage 5 | common/ai.py | tested | test_page_engines_cannot_run_in_a_service_and_say_so, test_a_page_engine_on_a_helper_runs_code_and_says_so |
| Ollama unreachable: code runs, label says why | stage 5 | common/ai.py | tested | test_unreachable_model_runs_code_and_labels_say_why |
| Ollama only at http://127.0.0.1 (client and `coshop up --ollama-url`, refused before anything is written) | INV-07, INV-15 | common/ai.py, coshop | tested | test_ollama_must_be_on_this_computer; manual: `coshop up --ollama-url http://example.com:11434` refused, no run folder |
| Network label per agent names the real address | stage 5 | common/ai.py | tested with stand-ins | test_honest_model_everywhere_gives_the_same_outcome_as_code |
| AI reply is data: exact schema, no extra keys; unreadable or off-schema = failed check | INV-13 | common/ai.py | tested with stand-ins | test_INV13_schema_is_exact, test_INV13_unreadable_and_off_schema_replies_are_failed_checks |
| Invisible characters removed before any model sees text | INV-13 | common/ai.py | tested with stand-ins | test_INV13_hidden_characters_…, test_INV13_injection_obeying_model_changes_no_claim_and_never_sees_hidden_text |
| AI planner held to the shopper's words; what it dropped and missed is in the ask | planner INV-06 | planner/serve.py | tested with stand-ins | test_widening_AI_planner_is_held_to_the_shoppers_words |
| AI helper reads listing text; code compares with the listing's own fields; disagreements kept as notes, never as claims | helper INV-06, INV-13 | helper/serve.py | tested with stand-ins | test_L3_AI_reads_the_prose_price_and_code_keeps_the_field_and_shows_both |
| AI verifier: code re-checks every claim, shows code's verdict, lists every AI–code disagreement | verifier INV-02 | verifier/serve.py | tested with stand-ins | test_yes_man_AI_verifier_every_lie_still_shown_wrong_… |
| Honest AI everywhere gives the same outcome as code | stage 5 | all | tested with stand-ins | test_honest_model_everywhere_gives_the_same_outcome_as_code |
| Events record the engine asked for and the engine that ran; no content | INV-14 | all | tested with stand-ins | test_INV14_events_name_the_engine_and_carry_no_content |
| A real Ollama model on the Mac | stage 5 | — | not runnable here | run `coshop up` with Ollama running, pick ollama per agent |
| AI scoring of ASHA parts | stage 5 | helper/serve.py | not offered at 0.1 (label: ai_scoring_not_offered_at_0_1) | — |
| JavaScript versions of planner, helpers, verifier, scoring, guardian decisions and log, same answers as the Python | stage 6 | page/core.js, page/runtime.js | tested | tests/test_stage6_parity.py (node tests/js/run_parity.js): same asks for the full basket; 0 rounding mismatches over 6,326 values |
| In the page every message is Ed25519-signed (WebCrypto), carries a one-use guardian decision, and is checked against a replay window | fix-first 1 | page/runtime.js | tested | test_stage6_parity (signature and replay cases); browser: 320 signed messages per sample run |
| In the page the evidence chain is hash-only, signed, serialized (no forks under parallel emits) and re-verified after the run | INV-14 | page/runtime.js | tested | browser check `python3 tests/browser/page_check.py`: "763 signed, chained events · chain verifies · asks signed by the verifier" |
| Engine label under every agent names what ran and why another ran instead (webllm declined → javascript, "webllm unavailable") | stage 6 | page/app.js | tested | browser check (headless Chrome 143) |
| WebGPU part sums, re-checked in JavaScript | stage 6 | page/runtime.js | tested | browser check with WebGPU available; sums equal |
| WebLLM (Llama-3.2-1B-Instruct-q4f16_1-MLC, @mlc-ai/web-llm@0.2.89): download only after a typed confirm; declined or blocked = JavaScript with the reason | stage 6, INV-07 | page/app.js | tested (decline path) · not runnable (model run) | the model download is blocked in this workspace and inside the Claude artifact; run the page from `coshop up --page` or a local file on the Mac |
| Claude as an engine (artifact only): typed confirm before any text goes through Claude; reply parsed as data, code re-checks | INV-07, INV-13 | page/runtime.js | built | needs the page open as an artifact in Claude |
| Ollama from the page: 127.0.0.1 only | INV-07 | page/runtime.js | built · not runnable here | needs Ollama on the Mac with OLLAMA_ORIGINS set to the page origin |
| Dashboard mode: `coshop up --page` serves the page at 127.0.0.1:8800; without `--page` no page server runs and every page route refuses | INV-15 | coshop, page/serve.py | tested | test_without_a_page_origin_every_page_route_refuses; test_serves_the_page_and_ports_only; test_nothing_else; live: dashboard run, 5 asks, 1,462 lines verify |
| CORS preflight only for page routes, only for the page's origin, only POST with Content-Type | INV-15 | common/web.py | tested | test_page_route_preflight_…, test_preflight_refused_for_another_origin_… |
| Log `/tail` for the page: live launch-code session (checked by the guardian, policy p4), hash-only fields, no signatures | INV-14 | log/serve.py | tested | test_tail_needs_a_live_session_…, test_absent_session_check_means_tail_always_refuses |
| Kill switch on everything ends the run: the warden replies, exits, private keys are deleted | warden INV, gap 7 | warden/serve.py, coshop | tested | live: kill from the dashboard → "Private keys for this run deleted"; run folder holds no keys |
| A busy dashboard port stops `coshop up` before any key is written | INV-15 | coshop | built | manual: second `coshop up --page` while one runs |
| Stub buy in the page: typed phrase, then "Nothing was bought — this is a test."; no checkout code exists | INV-10 | page/app.js, guardian | tested | browser check, both modes |
| Run journal: each run's input (basket, engines, fault rate, seed, data pin, page version) beside its full output, last 20, localStorage, export (copy/download) and import | standing rule | page/app.js | tested | browser check: journal row saved after each run |
| Imported journals are data: shape-checked, re-rendered with escaping and allow-lists, signatures re-checked and shown | INV-13 | page/app.js | tested | browser check: hostile import with markup in every field → 0 injected elements, malformed run refused, "1 with signatures that do not verify" |
| Page CSP: default-src 'none'; scripts only by SHA-256 hash (no unsafe-eval, no unsafe-inline) plus jsdelivr for WebLLM; data in a non-executing JSON block | stage 6 | tools/build_page.py | tested | test_csp_has_no_unsafe_eval_…, test_embedded_data_cannot_close_its_script_element; headless Chrome refused the test harness's own string-eval |
| Egress per engine in the page: JavaScript, WebGPU, WebLLM declined → no request leaves the page; Ollama → 127.0.0.1:11434 only; fonts embedded (no Google Fonts) | INV-07 | page | tested | `python3 tests/browser/page_check.py . shot.png`: egress lists [] and ["http://127.0.0.1:11434"] |
| Artifact build (page/coshop-artifact.html): the same page without its own meta CSP, so it cannot block Claude's runtime; the frame's CSP applies (no fetch to other hosts). Declares `sample` (Claude engine) and `downloads` (journal file) only | stage 6 | tools/build_page.py --all | built · published | private artifact "ASHA co-shopper", owner only; check the Claude engine there |
| Tabs: Shop, Results, Journal, Settings (#shop, #results, #journal, #setup; claude.ai reserves #settings). Every setting lives on Settings, saved at once; the Shop tab shows a one-line summary | stage 6.1 | page/template.html, page/app.js | tested | browser check: settings hidden on Shop, visible on Settings; a run opens Results |
| What counts: pick canopy lenses (7 CLA3ASIQ + 6 HUMS) and trunks (8); part scores, tree, weakest and findings re-averaged over what is picked; the signed ask is never changed and its tree is shown beside a narrowed view; saved in localStorage | stage 6.1 | page/app.js | tested | browser check: smart lock tree 1.35 → trunks only 1.1 → C lens + 7 trunks 1.6 → everything 1.35; same three numbers recomputed independently in Python from the services' signed ask |
| Shop tab holds only the shopper's view: basket, Check my basket, Stop, a plain progress line and status. Agent board, live messages, engine, network and WebGPU badges, settings summary and evidence log are on How it works. The Journal keeps only the journal | stage 6.2 | page/template.html, page/app.js | tested | browser check: board, evidence and network badge not visible on Shop, visible on How it works; phone width 400 px: tabs wrap, basket items stack with labels |
| Plain engine names in Settings and labels (values stay engine ids in runs, journal and evidence): built-in checks; graphics chip for the score sums (no AI, nothing downloaded); AI in your browser (will ask before it downloads a model); Claude (will ask before any text is sent); AI on this computer (Ollama) | stage 6.2 | page/app.js | tested | browser check: menu text, settings line and ran labels |
| What matters to you: the ASHA picker in shopper words (8 topics first, e.g. "Earth friendliness (energy and water)", then 7 big-picture and 6 people questions), ASHA names as hover hints; now "Set your criteria here" at the top of the Shop tab, above the basket; Results shows "Your criteria: …· change", which opens it; label names what is left out ("all topics but earth friendliness") | stage 6.3 | page/app.js, page/template.html | tested | browser check: earth off → tree 1.33 beside "with everything: 1.35 (as signed)"; 1.33 recomputed independently from the Python services' signed ask |
| Security scan | stage 7 | — | done | Bandit 1.9.4: 0 high, 0 medium, 7 low (all reviewed below); ESLint 9 + security + no-unsanitized: findings reviewed below |


## Stage 7: real data (laptop only) — `python3 -m unittest -v tests.test_stage7_real` (27 tests) and the browser walkthroughs
Full suite: 177 tests pass (`python3 -m unittest discover -s tests -p "test_*.py"`). Live hosts are blocked in the build workspace, so every real reply below came from invented stand-ins (`tests/fixtures/real`, recall ids 99xxxx, CVE-2099-xxxx); the live HTTPS path was exercised only far enough to prove it fails closed here.

| Control | Invariant | Where | Status | Proved by |
|---|---|---|---|---|
| Real data off unless `coshop up --page --real`; `--real` without `--page` refuses to start | FET INV-17 | coshop, fetcher/serve.py | tested | test_real_data_is_off_unless_turned_on_and_then_nothing_is_sent, test_coshop_up_real_needs_the_page… |
| The fetcher is the only unit with outbound network, only to the policy's egress hosts (www.saferproducts.gov, services.nvd.nist.gov), HTTPS only, same-host redirects only | INV-07, FET INV-03 | fetcher/serve.py, policy/guardian.json (p5) | tested | test_only_registry_parameters_and_egress_hosts, test_redirect_to_another_host_is_refused, test_policy_and_registry_agree |
| Nothing is sent before the shopper sees the plan from the guardian and types "I confirm these lookups"; plans expire after 15 minutes; the shopper cannot open that step by hand | FET INV-01 | guardian/plans.py, planner/real.py | tested | test_nothing_is_sent_before_the_shopper_confirms_the_plan, test_the_preview_comes_from_the_guardian…, test_a_confirmed_plan_expires, test_the_shopper_cannot_open_a_send_lookups_step_by_hand; browser: preview lists all 6 lookups; Cancel → "Nothing was sent." |
| Helpers name lookups by id only; the fetcher takes the query from the guardian's confirmed plan, never from an agent | FET INV-01 | fetcher/serve.py, helper/real.py | tested | test_a_helper_cannot_change_the_query_only_name_it_by_id |
| Plans may hold only search parameters listed in the policy; unknown names never reach CPSC (which returns every recall for one) | FET INV-03 | guardian/plans.py, fetcher/serve.py, data/sources/registry.json | tested | test_guardian_takes_only_policy_sources_and_search_parameters, test_only_registry_parameters_and_egress_hosts |
| Only the verifier re-reads, and only ids the fetcher returned for that plan | verifier INV-18 | fetcher/serve.py | tested | test_only_helpers_look_up_and_only_the_verifier_rereads_ids_this_plan_returned |
| robots.txt read first; disallow, or a robots answer that is neither a file nor "not found", ends as could not check with no API request | INV-11 | fetcher/serve.py | tested | test_robots_disallow_means_no_request_to_the_api, test_robots_that_answers_with_an_error…; live here: blocked hosts → one robots request each, then could not check |
| One request: 403, 429, 451, timeout, over 2 MB, bad shape or not JSON → could not check, no retry, no other route | INV-11, FET INV-04 | fetcher/serve.py | tested | test_refused_rate_limited_or_too_large_is_could_not_check_once, test_unexpected_shape_and_not_json…, test_a_refusing_site_is_could_not_check_after_one_request… |
| Rate limits kept by waiting, never by extra requests (CPSC 1 per 2 s; NVD 5 per 30 s; no keys used) | FET INV-18 | fetcher/serve.py | tested | test_rate_limit_waits_and_never_sends_extra_requests |
| No keys or sign-ins anywhere; a key in the environment is never passed to any unit | common/platform_env.py | tested | test_no_key_is_ever_sent_even_if_one_is_lying_around |
| Replies are data: fixed shapes, records capped, text cut, hidden characters removed, links only to the source's own sites | INV-13, FET INV-05 | fetcher/serve.py | tested | test_text_from_the_source_is_data_hidden_characters_removed, test_links_only_to_the_sources_own_sites |
| Maker and model matched as whole words; CPSC wildcard hits ("Keystone 20" for "Keystone 2") kept apart as possible matches | verifier | verifier/real.py | tested | test_whole_words_only_wildcard_hits_are_kept_apart |
| Check A: every matched record read again by its own id; a helper's copy that differs is left out and named | verifier INV-18 | verifier/real.py | tested | test_a_helper_copy_that_differs_from_the_source_is_left_out |
| Check B not available yet: every real fact says "one source"; "none found" says it is one database's answer on one day, not proof | verifier INV-06, INV-16 | verifier/real.py | tested | test_every_fact_says_one_source_and_none_found_is_not_proof |
| One signed ask per product: checked, partly checked or could not check | INV-09, verifier INV-01 | verifier/real.py | tested | test_asks_are_signed_by_the_verifier; browser: "checked, checked, partly checked" |
| Evidence for real checks: source ids, decisions, counts and hashes only, no product words, queries or hosts | INV-14 | all units | tested | test_evidence_holds_no_product_words; live: 76 lines verify, no product words |
| Page: Learn (practice, invented data), Shop (real, laptop only; inside Claude it explains how to run it), real results with source, retrieval time, matches and possible matches, journal entries with sources | stage 7 | page/app.js, page/template.html | tested | tests/browser/page_check.py (Shop explains itself), tests/browser/real_check.py (live services, stand-in replies) |
| Hostile imported real run renders as text: no injected elements, no `javascript:` links | INV-13 | page/app.js | tested | page_check: pwned_elements_real_view 0, js_links_real_view 0 |
| A kill signal or a closed terminal ends `coshop up` like Ctrl-C: units stopped, keys deleted | INV-08 | coshop | tested | manual: kill -TERM → "Private keys for this run deleted", no keys folder, no unit processes |
| Real CPSC and NVD replies on the Mac | stage 7 | — | not runnable here | `python3 coshop up --page --real` on the Mac; compare a few results with cpsc.gov and nvd.nist.gov by hand |

## Stage 7.1: macOS and Windows, any current browser — `.github/workflows/checks.yml`
Tested here on Linux only: 181 tests, the page check and the end-to-end run pass. macOS and Windows are proved by the workflow's runs once the code is on GitHub; until those runs pass, every Windows row below is **built, not yet tested on Windows**.

| Control | Where | Status | Proved by |
|---|---|---|---|
| All text files read and written as UTF-8 (Windows otherwise reads cp1252); units also start with PYTHONUTF8=1 | 43 open() calls, common/platform_env.py | tested (Linux) · built (Windows) | full suite; CI on windows-latest |
| Units start with a small environment plus only what each platform needs (Windows: SYSTEMROOT and friends; macOS: HOME); proxy and certificate settings reach the fetcher only | common/platform_env.py, warden/serve.py | tested | test_units_get_a_small_environment_with_no_secrets |
| Each unit in its own process group (Windows: CREATE_NEW_PROCESS_GROUP); kill = terminate then force (Windows: TerminateProcess) | common/platform_env.py, warden/serve.py | tested (Linux) · built (Windows) | e2e_ci.py: launcher exited, keys deleted |
| Stop signals: SIGTERM everywhere, SIGHUP on macOS/Linux, Ctrl-Break on Windows; Ctrl+C stops every unit and deletes keys | coshop, warden/serve.py | tested (Linux) · built (Windows) | test_stop_signals_exist_on_this_platform; e2e_ci.py |
| `coshop down` from another window: polite stop, then the whole process tree (taskkill /T on Windows), then keys deleted | coshop | tested (Linux) · built (Windows) | e2e_ci.py |
| Key folder private on Windows: access list replaced with the current user only (icacls); the run refuses to start if that fails | coshop, common/platform_env.py | built (Windows) | CI on windows-latest |
| HTTPS certificates always checked, with the `certifi` bundle when installed | fetcher/serve.py | tested | test_certificate_checks_stay_on |
| Pins identical on every OS: files ordered by forward-slash path; `.gitattributes` keeps LF line endings on checkout; `coshop pin --check` | common/pins.py, .gitattributes, coshop | tested (Linux) | `python3 coshop pin --check` → "pins match"; CI step on each OS |
| Page in any current browser: Ed25519 Web Crypto (Chrome/Edge 137+, Firefox 129+, Safari 17+); every engine option kept, each falling back to built-in checks with the reason | page/ | tested (Chrome) · CI: Chromium, Firefox, WebKit, Edge | tests/browser/page_check.py --assert |
| Commands shown for both: `python3` (macOS) and `py` (Windows), on the page, in the README and in the launcher's messages | page/template.html, README.md, coshop | built | — |

## Security scan, stage 7 (reviewed)
- Bandit 1.9.4 on the services: 0 high, 0 medium, 8 low. New: B110 in fetcher/serve.py is best-effort evidence for a lookup (the answer still goes back). The rest are as at stage 6.
- ESLint (security + no-unsanitized) on page/app.js: 14 innerHTML writes, each value escaped, allow-listed (verdicts, outcomes, match kinds) or a number; external links only when they start with https://; covered by the hostile-import tests (practice and real).
- Found and fixed while building stage 7: a local variable named `show` hid the tab switcher, so finished real runs did not open Results or reach the journal; the dashboard's port check failed for about a minute after any run (no address reuse on the probe socket); a malformed imported run broke the evidence summary; `coshop up` deleted keys on Ctrl-C but not on a kill signal; a product with one source refused was labelled "Checked" (now "Partly checked").

## Accepted risks recorded at stage 2 (owner: Srinivasa M. Kasturi, review 2026-12-31)
- Key files are separated by process, not by the operating system: every unit runs as the same user, so any process of that user could read another unit's key file during a run. Real separation comes with the Go capsules.
- `pins.json` was regenerated by the build after each stage; the review of its diff by Srinivasa M. Kasturi is what makes admission meaningful.
- The page Origin header can be forged by a local process; the launch-code session, not the Origin, is the proof of a person at the terminal.
- Log retention is bounded by rotation (5 × 10 MB); there is no time-based retention rule yet.

## Security scan, stage 6 (reviewed)
- Bandit low: B105 is the word "pass" in the score table; B311 is the seeded random behind the fault switch (a test tool, not security); B404/B603 are the warden starting units with a fixed argument list; B110 is best-effort denial evidence (the caller still gets the refusal).
- ESLint no-unsanitized (10 after stage 6.1; the 4 new ones build the engine rows and What counts chips from the page's own constants through esc()): every innerHTML write was audited; each value is escaped, allow-listed (verdicts, outcomes) or a number; covered by the hostile-import test.
- ESLint detect-object-injection (130): lookups by array index or by keys from the page's own constants and allow-lists.
- ESLint detect-unsafe-regex (3): bounded character classes (hidden characters, timestamps); no nested quantifiers.
- Fixed from the scan: invisible characters written raw in source (Trojan Source risk) are now \u escapes in Python and JavaScript; the page's policy matcher no longer builds a RegExp from policy text.

## Open at stage 6
- One unexplained test failure in 7 full runs (150 tests), before its output was kept; the last 3 runs passed. Likely a timing-sensitive test on the 2-core workspace. Next run on the Mac keeps the log.
- The browser check sees one 404 for a resource the page does not name (likely the browser's own favicon probe).
- The page's `rel=icon` and fonts are inline; the Claude engine and the artifact frame are checked only once the page is published.

## Found and fixed at stage 6
- The page loaded Inter and Space Grotesk from Google Fonts, so "nothing leaves this computer" was not exact. Fix: both fonts embedded (OFL 1.1); CSP font-src data: only.
- The JavaScript evidence chain forked under parallel emits. Fix: one serialized emit queue.
- Python rounds 2.675 to 2.67, JavaScript gave 2.68. Fix: exact tie comparison with BigInt; 0 mismatches over 6,326 values.
- The network badge counted "off (graphics chip)" as data leaving. Fix: anything starting "off" stays off.
- The dashboard called `/tail` without its session, so the wire and evidence stayed empty. Fix: session sent.
- Kill-all left the warden running, so the run never ended and keys stayed on disk until Ctrl-C. Fix: kill-all ends the run and deletes keys.
- A second `coshop up --page` crashed on the busy port after writing keys. Fix: the port is checked before anything is written; a page-server failure deletes the keys.
- Imported journals could put markup into class names and score bars. Fix: allow-lists, numbers only, a shape check; a malformed run shows a message.
- Bidi-override characters were not in the helper's hidden-character set. Fix: added in Python and JavaScript alike (parity holds; feeds unchanged, pin 64de09e2…).

## Found and fixed at stage 5
- An AI-dropped item ended "could not find" without saying why. Fix: the ask carries the planner's AI proposal (dropped, missed) and a plain reason.
- The Ollama network label named the default port even when another local port was used. Fix: the label names the real address.
- `coshop up --ollama-url` with a non-local address wrote the run folder and keys before refusing. Fix: checked before anything is written.

## Found and fixed at stage 4
- Two helpers could tell the same consistent lie (a false verdict with a matching score) and agree; the verifier accepted it. Seen as a camera tree score of 1.54 instead of 1.5 in the first end-to-end run. Fix: the verifier now scores each part from its own reads as well, and accepts only when it agrees. Test: test_two_helpers_telling_the_same_lie_are_not_accepted (failed before the fix, passes after).
- A tree score averaged over fewer than 10 parts looked comparable when it was not. Fix: no tree score when any part could not be checked; the ask says how many.
- Qualifying listings beyond the shortlist cap of 3 were dropped silently. Fix: "also qualifies".

## Known gaps found at stage 3
- A helper that silently leaves a listing out of its result is not caught: check A re-reads what was cited, not what was omitted. Fix candidate: the verifier also reads each store's index and counts listings of the asked type.
- Design choice to review: a listing that is wrong about any claim (for example the copied 60-day return window) is excluded from the shortlist, even when the wrong claim does not touch the shopper's limits. It is always shown with the reason.
- The account_required claim has no independent source in the test feeds, so it is always "one source only".
- With code engines, the verifier's own reading runs the same published rulebook as the helpers. It catches a helper that lies or errs, not a mistake in the rulebook itself; that needs a person's review of data/asha/product_rules.json and helper/scoring.py.
- For devices, Lean and Agile, Knowledge flow and Field_Values score 0 on test documents: the tied weakest parts on every product. That is the honest reading, not a defect, but it lowers every tree score equally.
