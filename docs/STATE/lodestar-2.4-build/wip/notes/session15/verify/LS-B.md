# LS-B notes (builder, lane S, lead A181) — checkout wt/LS at 1bd831ae, started 2026-12-10
- Predecessor: no LS notes existed; `git status --short` empty at start -> I am the first editor.
- Import trap: PYTHONPATH=T/src:T/tests -> schedule_forensics under T (printed below).
- BASELINE (untouched, before any edit) `scratch/LS-B/run-base.txt`: launch 5 passed; launch_browser 14 passed; restore_api 15 passed;
  server 197 passed; shortcut 8 passed. (No file under tests/lodestar holds `doors`, `origin` or `main` in its name.)

## Reproduced on the UNTOUCHED checkout (before any edit)
- E-08-F1: `scratch/LS-B/f1/repro.sh <T>` (env -i, PATH='.:/usr/local/bin:/usr/bin:/bin', DISPLAY=:99, planted ./gio ./xdg-open
  ./x-www-browser ./xdg-settings): MARK = `PLANTED gio RAN: ./gio set …/Desktop/LODESTAR.desktop metadata::trusted true`,
  `PLANTED xdg-settings RAN: ./xdg-settings get default-web-browser` (NEW, same class: webbrowser runs it by bare name before
  any browser), `PLANTED xdg-open RAN: ./xdg-open http://127.0.0.1:<port>/launch`. REPRODUCED.
- E-07-F1: `scratch/LS-B/f2/repro.py` -> `f2/repro-head.txt`: foreign WS handshake (Origin http://localhost:5000 + Upgrade,
  no Sec-Fetch-*) /api/state -> 200 30,603 bytes, sentence taken; /onepager-compare -> 200, taken; foreign Origin with NO
  Upgrade -> 200, taken; own Origin + Upgrade -> 200. A program (no headers) 200; cross-site navigate link 200. REPRODUCED.
- E-14-F1: `scratch/LS-B/f4/repro.py` -> `f4/repro-head.txt`: CUI export, today cell typed over as a NUMBER cell (46090),
  restored by the form route into an Unclassified session holding another list: HTTP 500; list after = the FILE's (Ship),
  marking still Unclassified, no log step; next PPTX holds "Ship" under an Unclassified strip. REPRODUCED.
- E-14-F2: same probe: an Unclassified export restored by the form route into a CUI session -> 303 /onepager, marking now
  Unclassified, landed page banner: None. REPRODUCED.

## QC-3 — assumptions and what fell
- P1 "the bridge's Java rule can be REUSED for gio / py / powershell / the browser": FELL (read): `mpp_bridge._java_on_path()`
  hard-wires "java" (no parameter); reuse needs a parameterised `_program_on_path(name)` in `lodestar/mpp_bridge.py`,
  a file this lane does NOT own -> item 1 STOPS for the lead (patch prepared in scratch, not applied to T).
- P2 "webbrowser only runs the browser": FELL: 3.10 and 3.13 run `xdg-settings get default-web-browser` by bare name
  (subprocess.check_output) when DISPLAY/WAYLAND_DISPLAY is set — measured (MARK above). And a full-path xdg-open (a shell
  script on real desktops) inherits PATH and runs gio / x-www-browser by bare name: the child's PATH must hold only full
  entries too (reasoned from xdg-utils; no xdg-open on this machine: UNVERIFIED by execution).
- P3 macOS "left as is (`open`)": FELL as worded: CPython runs `osascript`, 3.13 by full path `/usr/bin/osascript`, 3.10 by
  bare name through `os.popen` (a shell, PATH lookup) — so on 3.10 + macOS the class is present (read only, UNVERIFIED).
- P4 "no ordinary flow sends Upgrade": no WebSocket / EventSource in any static JS or lodestar module (grep: 0). Browser proof below.
- P4 PROVED: `scratch/LS-B/p4/flows.py` -> `p4/flows.txt`: a real Chromium (scripting on and off) through /launch, both studios,
  the page's own file input, the studio's fetch GET + POST, an export download, the no-script forms: 96 requests, Sec-Fetch-Site
  values {none, same-origin}, 0 with `Upgrade` / `Connection: upgrade`, 0 with Origin but no Sec-Fetch-Site. So the Upgrade
  refusal is KEPT (the launch message's condition is met).

## Item 2 E-07-F1 — DONE (server.py `_may_get` + the module docstring's false sentence, E-07-F3)
- Fix: in `_may_get`: `Upgrade` header or a `Connection` token `upgrade` -> refused; no Sec-Fetch-Site and an Origin that is not
  this server's own -> refused, by the POST door's own `_same_origin` (reused, no second rule). GET/HEAD only (POST's door
  already reads Origin). Re-run reproducer: `f2/repro-fixed.txt` all five foreign cases 403, sentence still waiting; a program 200;
  a link 200.
- Tests NEW `tests/lodestar/test_lodestar_lane_s_doors.py`: 18 passed on the fix. RED on the untouched server.py (copy m0):
  11 failed (10 refusal cases + the Chromium test, red by "sentence taken") `red-doors-m0.txt`.
- Mutants (copies): m1 Origin check removed -> 3 red by name (foreign-origin-no-upgrade, another-loopback-port, origin-null);
  m2 Upgrade check removed -> 3 red (own-origin-upgrade, no-origin-upgrade, connection-upgrade-only).
## Item 3 E-07-T1 — DONE: `test_the_real_server_listens_on_the_loopback_address_only[0|busy]` reads `srv.socket.getsockname()`;
  m3 (0.0.0.0) -> both red by name; green on the tree.

## Item 4 E-14-F1 — DONE (`reports/session_payload.py` restore_payload)
- Everything that can refuse is read BEFORE the first `st.` write: lists (as before), the page's doc / idents / labels / links
  (`links_from_record` cannot raise past its own except: KeyError/TypeError caught; a record that is a dict per parse_payload),
  the data date (ValueError -> PayloadError(DATA_DATE_REFUSED), fixed words, value never echoed), the marking value, the risk
  register (reader called first; OverflowError -> PayloadError(RISKS_REFUSED)). Then the writes, byte-for-byte the old ones.
- Class sites checked: deck path after restore (`_marked`, `_names_ids`, `_from_shapes`: pure on dicts the PPTX reader
  enforces, pptx_read.py `isinstance(got, dict)`) cannot raise; `lodestar_actions` logs after success only.
- Reproducer after the fix `f4/repro-fixed.txt`: 303, banner "Nothing restored from typed.xlsx: the record's data date is not a
  date written yyyy-mm-dd.", session unchanged True, next deck has no "Ship".
## Item 5 E-14-F2 — DONE (`web/lodestar_actions.py` restore branch): got.message -> the LANDED page's banner (msg, is_error
  False) before the log step (the `_done` pattern). Reproducer: landed banner "Restored the Timeline slide from unc list.xlsx: 4
  item(s). The computer's date and marking Unclassified applied to both pages." Escaped by `toast_html` (`_e`).
- Tests NEW `tests/lodestar/test_lodestar_lane_s_restore.py`: 11 passed. RED on untouched session_payload + lodestar_actions
  (m4): 11 failed (6 x HTTP 500, 2 door cases, 2 banner cases, 1 constant) `red-restore-m4.txt`.
- Mutants: m5 date judged after the first write -> 7 red (6 HTTP cases + door[data-date]); m6 banner sentence dropped ->
  2 red (timeline, compare); m7 register read after the first write -> door[risk-figure] red.
## Item 6 E-06-F1 — DONE: NEW `tests/lodestar/test_lodestar_lane_s_card.py` (hand-written multipart, all five marks, real
  /onepager/upload, card element census): green on the tree; m8 `_e(doc.source)` removed -> red BY NAME
  (`['b', 'b', 'img', 'div'] == []`).

## Item 1 E-08-F1 — PREPARED, NOT APPLIED TO T (STOP: needs `lodestar/mpp_bridge.py`, not owned)
- Copy `scratch/LS-B/i1` (T + the patch). Patch `scratch/LS-B/item1-E-08-F1.patch` (`git apply --check` clean on T):
  mpp_bridge: `_java_on_path()` -> `return _program_on_path("java")`, the SAME body parameterised (one rule, no second one);
  shortcut: py / powershell / pwsh / gio via `_program_on_path`; __main__: `open_browser(url)` — win32 / darwin keep
  `webbrowser.open` (os.startfile; osascript), elsewhere `xdg-open` by the rule, started by its FULL path, argv [opener, url],
  env PATH = only full entries (`mpp_bridge._full`), else False and the console says "No browser was opened: open <url> in
  your browser."; tests/ai/test_txlog_law1.py census pin moved BY NAME: "lodestar/__main__.py" {"webbrowser.open"} ->
  {"webbrowser.open", "subprocess.Popen"} (reason in its comment). NEW `tests/lodestar/test_lodestar_lane_s_tools.py` 13 passed.
- Reproducer on the copy `f1/repro-i1.txt`: MARK none; console says the address.
- Mutants (copies t1-t6): gio bare which -> 3 red; py bare which -> 3 red; powershell bare which -> 3 red; browser through
  webbrowser.open again -> 5 red; opener inherits PATH whole -> 1 red (the control's child PATH); the rule itself = bare
  which -> 10 red. In the copy: test_txlog_law1 63 passed (after the pin), test_lodestar_mpp_bridge 263 passed,
  test_java_search_roots 39 passed, review_findings 29 passed; shortcut 7/8 — the 1 red is the copy's symlinked `lodestar/`
  (the archive path resolves into T; and that archive is not rebuilt): a copy artefact, re-run in T after the lead applies.
- Tests monkeypatch a module-local `sys` proxy (patching `sys.platform` globally sends shutil.which into its win32 body).

## Gate (T)
- ruff check . : All checks passed; ruff format --check . : 2273 files already formatted; mypy src/: no issues in 195 files;
  bandit -q -r src: exit 0.
- 3.10: a scratch archive built from a copy (`scratch/LS-B/arch`, T's archive untouched) run under python3.10 -I: both
  reproducers pass (`probe310.txt`). REBUILD NEEDED (server.py, session_payload.py, lodestar_actions.py are archive members).
- IN PROGRESS: `run-gate.txt` (48 files naming a changed thing, one at a time).

## NOTES for the lead (not built; each outside the brief)
- N1 (LAW 2-ish): `dt.date.fromisoformat` reads a record's data date differently by version: 3.11+ accepts "20250207",
  "2025-W06-5"; 3.10 refuses them. The fix kept fromisoformat's semantics (moved + named), so a record dated "20250207" is
  restored on 3.13 and refused by name on 3.10. `_window` has the same split. A strict yyyy-mm-dd check would change 3.13's
  behaviour: not done.
- N2 (LAW 1, macOS, read only): CPython 3.10's `MacOSXOSAScript.open` runs `os.popen("osascript")` — a shell, bare name, PATH
  lookup (3.13 uses /usr/bin/osascript); 3.10 on darwin also runs the X branch (xdg-settings etc.) when DISPLAY is set. The
  prepared item-1 fix keeps darwin on webbrowser.open as the brief says: UNVERIFIED, same class on macOS + 3.10.
- N3: `/onepager/risks/upload` with a 400-digit impact -> 500 (E-14-v2 r1, onepager_risks.read_impact); not LAW 1, not fixed.
- N4: a record `today` that is not a string (a JSON number) still silently means "the computer's date" (pre-existing).
- N5 TEXT: tests/lodestar/test_lodestar_server.py::test_a_get_with_no_fetch_metadata_is_answered_as_before docstring ("an old
  browser") left as is (the test's claim, no Origin, still holds). README :192 (E-07-F2) is stage F's.
- GATE DONE `run-gate.txt`: 47 test files naming a changed thing, one at a time: ALL green except
  tests/lodestar/test_lodestar_pyz.py (2 failed, 34 passed): test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim — the expected lockstep reds: REBUILD NEEDED.
  After-edit runs of the brief's files: launch 5, launch_browser 14, restore_api 15, server 197, shortcut 8 — all passed.
- Item-1 copy statics on its 5 files: ruff clean, format clean; mypy src/ (copy) clean; bandit exit 0; 3.10 compiles them.
- STATUS: items 2-6 DONE in T; item 1 STOPPED for the lead (patch ready). Next step: the lead rules on mpp_bridge.py.

# ===== SECOND BUILDER (LS-B, relaunched after R-93), 2026-12-10 =====
- Read: _COMMON-S15-BUILD, STAGE-RULES, LEAD-RULINGS-A181 whole (R-93 wins), lanes/LS.md whole incl. "AMENDED BY R-93",
  this file, LS-B-RETURN, E-07-v2-RETURN (E-07-F1 CONFIRMED by its second verifier).
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py (printed).
- My scratch: scratch/LS-B/r2/.
- Item 1 REPRODUCED again on T before the patch (item-1 files `git diff --quiet`): `r2/repro-T-before.txt`: PLANTED gio,
  xdg-settings, xdg-open all RAN.
- QC-3 (mine): A1 patch applies clean on T now; A2 no bridge-identity pin covers `_java_on_path` (grep: identity pins are
  `_links_on_the_way` source, roots/globs, vendors, `_java_version_key` — none is `_java_on_path`); A3 the patch's
  `subprocess.Popen` in __main__ passes tests/test_windowless_subprocess.py — SUSPECT on reading: the patch passes NO
  `creationflags` (that census demands it) and the predecessor did not run that file on the copy. To be run.
- IN PROGRESS: r2/run-items2to6.txt, r2/run-before1.txt (background).
- ITEMS 2-6 VERIFIED by one run (not rebuilt) `r2/run-items2to6.txt`: doors 18 passed, restore 11 passed, card 1 passed.
- BEFORE item 1 (T, patch not applied) `r2/run-before1.txt`: mpp_bridge 263, shortcut 8, launch 5, launch_browser 14,
  java_search_roots 39, txlog_law1 63, windowless 15, review_findings 29 — all passed.
- PATCH APPLIED to T (`git apply`, check clean). A3 FELL: `tests/test_windowless_subprocess.py::
  test_every_subprocess_spawn_is_windowless_and_stdin_safe` RED on T+patch: "__main__.py:91 subprocess.Popen missing
  ['creationflags']". Smallest fix (item 1's own file): `creationflags=mpp_bridge._NO_WINDOW` on the opener's Popen (0 on
  POSIX; the bridge's constant). Re-run: 15 passed. (Red seen, then green.)
- Reproducer AFTER on T `r2/repro-T-after.txt`: MARK none; console "No browser was opened: open http://127.0.0.1:<p>/launch in
  your browser."
- AFTER item 1 `r2/run-after1.txt` (+ `run-after2.txt`): lane_s_tools 13, windowless 15, txlog 63, mpp_bridge 263 (the bridge-
  identity pins untouched and green), shortcut 8, launch 5, launch_browser 14, java_search_roots 39, review_findings 29,
  test_launcher 14, server 197, restore_api 15, lane_s doors 18 / restore 11 / card 1, intake 38, desktop_icon 10 — all passed;
  test_lodestar_pyz 2 failed / 34 passed = the lockstep pair (members not their source: __main__, mpp_bridge, server, shortcut,
  session_payload, lodestar_actions): REBUILD NEEDED.
- MUTANTS on T's item-1 state, copies r2/mA..mF `r2/mutants.txt`: mA gio bare which -> 3 red; mB py/powershell bare which -> 3
  red; mC browser through webbrowser.open -> 5 red; mD opener inherits PATH -> 1 red (the control); mE rule = bare which -> 10
  red; mF old census pin -> test_every_transport_primitive_lives_in_a_pinned_module red ("reaches ['subprocess.Popen'] it is
  not pinned for"). All by name.
- STATICS (T) `r2/statics.txt`: ruff check . All checks passed; format 2274 files already formatted; mypy no issues in 195;
  bandit rc 0.
- 3.10: scratch archive from a copy of T (`r2/arch`, T's archive untouched; members == T's sources): repro under 3.10.20 -I:
  MARK none + console sentence (`r2/repro310-fixed.txt`); the committed old archive under 3.10: gio / xdg-settings / xdg-open
  RAN (`repro310-oldarchive.txt`, the control). test_lodestar_py310.py in the copy, on the fresh archive: 11 passed.
- N1 MEASURED (`r2/n1probe.py` -> `r2/n1.txt`, restore_payload with an empty list record): '20250207' and '2025-W06-5' are
  RESTORED as 2025-02-07 on 3.13.18 and REFUSED BY NAME on 3.10.20 ("not a date written yyyy-mm-dd"); '2025-02-07' restored on
  both; '2025-038', '2025-02-07T00:00', '2025-2-7', '46090' refused on both; session untouched on every refusal. THE TWO
  INTERPRETERS DIFFER -> lead_ruling_needed (brief). On 3.13 the refusal's words are also not the rule applied.
- STATUS: lane S complete in T (items 1-6); lead ruling owed on N1.

# ===== THIRD BUILDER (LS-B, relaunched after R-94), 2026-12-10 =====
- Read: _COMMON-S15-BUILD whole, STAGE-RULES whole, LEAD-RULINGS R-74..R-94 (R-93/R-94 whole), lanes/LS.md whole incl. the
  R-93 / R-94 amendments, this file, LS-B-RETURN. Scratch: scratch/LS-B/r3/.
- Task: verify items 1-6 by one run of each test file; build ONLY item 7 (R-94: record dates shape-checked yyyy-mm-dd first).

# ===== FOURTH BUILDER (LS-B, relaunched: the third was stopped while building ITEM 7), 2026-12-10 =====
- Read: _COMMON-S15-BUILD whole, R-93 / R-94 whole, lanes/LS.md whole incl. both amendments, this file, LS-B-RETURN, r3 scratch.
- State found: items 1-6 in T (diff as the second builder left it); NEW untracked tests/lodestar/test_lodestar_lane_s_dates.py
  (the third builder's, item 7's test) — session_payload.py has NO shape check yet (data date and _window still call
  fromisoformat directly). r3 census of record dates was cut off at tests/web/test_onepager_links_page.py (no DONE).
- Scratch: scratch/LS-B/r4/.
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py (printed).
- ITEMS 1-6 VERIFIED by one run each (not rebuilt) `r4/run-verify16.txt`: doors 18, restore 11, card 1, tools 13, txlog 63 passed.
- ITEM 7 RED on T before my edit (3.13.x) `r4/red-dates-before.txt`: 12 failed / 23 passed — data date 20250207, 2025-W06-5,
  2025W065 restored (3 red); window first/last x those three taken (6 red); the hand-written probe (1); the restore form x2.
  The 3.10 test PASSES before the fix (3.10 already strict) — expected.
- MEASURED `r4/fromiso-both.txt`: date.fromisoformat on 3.13 reads 20250207, 2025-W06-5, 2025W065 (-> 2025-02-07); NOT 2025-038,
  2025-02-07T00:00, 2025-2-7, 46090, trailing space, full-width digits. 3.10 reads none. -> the third builder's comment "3.11+
  reads the first five" FELL; corrected in the test text (and "the whole of ISO 8601", and "3.11+" -> "3.13": 3.11/3.12 not run).
- QC-3 (item 7): Q1 "the record's writer writes only yyyy-mm-dd": READ — build_payload writes `window[i].isoformat()` and
  `today.isoformat()`; `today: dt.date | None`; its two callers pass st.onepager_today; every setter of onepager_today /
  onepager_window / onepager_compare_window in src (grep) assigns a dt.date from parse_date (dt.date(...), strptime().date(),
  _EXCEL_EPOCH + timedelta) or from the restore itself -> date.isoformat = %04d-%02d-%02d. CENSUS: r3 (13 files) 1063 written all
  shape, read-xlsx/restored non-shape only the lane's own injected refusals (46090, next Tuesday); r4 census of the remaining
  population on a COPY (`r4/ctree`, pre-fix, never the instrument) -> `r4/census-rest.*`.
  Q2 "a helper with the shape rule exists": `_iso` (the positional reader's row dates) = `_ISO.fullmatch` [0-9]{4}-[0-9]{2}-[0-9]{2}
  then fromisoformat in try -> REUSED, no second rule. `[0-9]` is ASCII-only (full-width refused).
  Q3 "the window has a refusal by name to reuse": FELL — _window never refused anything (an unreadable window -> None = all dates,
  on both interpreters). Built: the window shape-checked by `_iso`, a non-shape window NOT TAKEN (3.10's answer). The brief's
  "refused by the name the lane already uses" has no window name (DATA_DATE_REFUSED names the data date) -> lead_ruling_needed.
- FIX (session_payload.py): data date -> `_iso(today)`, None -> PayloadError(DATA_DATE_REFUSED); `_window` -> `_iso` on both dates.
- Mutants prepared r4/m1 (data date back to fromisoformat), m2 (window back to fromisoformat), m3 (`_iso` without the fullmatch).
- CENSUS DONE on the copy `r4/census-rest.{txt,jsonl,-summary.txt}`: 19 more files, all passed (rc=0 x19), 633 record events
  (545 written, 5 read-xlsx, 83 restored) ALL yyyy-mm-dd or None. With r3's 13 files: 1608 written, none of another shape.
  Q1 SURVIVES.
- GREEN on T `r4/green-dates.txt`: 35 passed (the 3.10 test RAN, not skipped; also with LODESTAR_PYTHON310 named: 1 passed
  `r4/py310-named.txt`). 3.10 py_compile of session_payload OK; the 3.10 probe inside the test runs restore_payload under 3.10.
- MUTANTS `r4/mutants-dates.txt`: m1 data-date shape check removed -> 6 red by name (3 data-date shapes, hand-written probe,
  restore form x2); m2 window shape check removed -> 7 red (6 window cases + probe); m3 `_iso` without its fullmatch -> 12 red.
- CLASS (R-94) `r4/class.txt` (probe through the committed archive; onepager.py unchanged since 1bd831ae): typed dates go
  through `onepager.parse_date` (set_today, set_window/parse_window, the preview's `today`) — SAME answer on 3.13 and 3.10 for
  all 11 cases (no fromisoformat; does NOT share `_iso`) -> unchanged. `lodestar_actions.today_or` (fromisoformat(value[:10]))
  DIFFERS (20250207 / 2025-W06-5 / 2025W065 -> 2025-02-07 on 3.13, the fallback on 3.10) but has NO caller in src or tests
  (dead) and does not share the helper -> lane R's list, not changed.
- IN PROGRESS: r4/run-gate.txt (21 files + test_lodestar_pyz).
- GATE `r4/run-gate.txt` (21 files naming a changed thing + the brief's server/restore/shortcut/launch/doors files, one at a time):
  all passed; test_lodestar_pyz 2 failed / 34 passed = the lockstep pair -> REBUILD NEEDED. NOTE: a COMMENT-only edit to
  session_payload.py landed while this gate ran; re-ran dates (35) and test_session_payload (18) after it.
- STATICS `r4/statics.txt` + `r4/final-check.txt`: ruff check . All checks passed (after fixing the dates test's E501 x2 and
  RUF001 full-width literal -> \uff.. escapes, same value); format 2275 already formatted; mypy no issues in 195; bandit rc 0.
  Mutants re-run on the final test file: m1 6 red, m2 7 red, m3 12 red; T 35 passed.
- STATUS: lane S complete in T (items 1-7). lead_ruling_needed: the WINDOW's answer for a non-shape date (not taken vs refused).
