# LANE S — the server's doors, start-up and restore (LAW 1). Lead A181, ruling R-89. Read R-82 and R-89 WHOLE first.

Head H = the commit your checkout was made at. Five confirmed or first-verifier findings and two surviving mutants on LAW 1
guards. For EACH: read the verifier's own files (testimony: reproduce it FIRST on the untouched checkout, command + printed
line in your notes), then a test that is RED on the defect, then the smallest fix. Verifier files are under `/tmp/claude-0/s/563901153162/scratchpad/build/notes/`
(`<area>-v1.json`, `-v1-RETURN.md`, `-v2.json`, `-v2-RETURN.md`) and their probes under `/tmp/claude-0/s/563901153162/scratchpad/build/scratch/<area>/`.

1. E-08-F1 (v1 + v2 CONFIRMED). `src/schedule_forensics/lodestar/shortcut.py` looks `gio`, `py`, `powershell` up with a bare
   `shutil.which`; `src/schedule_forensics/lodestar/__main__.py` opens the browser through `webbrowser.open`, which ran a planted
   `./xdg-open`. FIX: every program LODESTAR starts is found by the rule the bridge already uses for Java (find it in the
   bridge module by name — E-08-v2 cites it — and REUSE it; do not write a second rule): never a relative or empty PATH entry (R-110 X1: a FULL-path entry the user put on PATH is the user's choice), never a
   relative or empty PATH entry. For the browser: do not let `webbrowser` search PATH on its own — find out by READING
   CPython's `webbrowser` module in THIS interpreter and in 3.10 how it resolves a browser, and choose the smallest change that
   makes a planted `./xdg-open`, `./x-www-browser`, `./gio` unreachable on Linux and leaves Windows (`os.startfile`) and
   macOS (`open`) as they are; say what you could not run (Windows, macOS: UNVERIFIED) and never guess an API. If no program
   passes the rule, LODESTAR prints the address and says so — it never falls back to an unsafe lookup.
2. E-07-F1 (v1; the second verifier is still out). A page of another origin reaches the state, a page and an export, and takes
   the one-shot sentence, through a WebSocket handshake (no `Sec-Fetch-*`, only `Origin` + `Upgrade`). FIX in
   `src/schedule_forensics/lodestar/server.py` (`_may_get` and what it serves): a request that carries an `Origin` that is not
   this server's own, or an `Upgrade` / `Connection: upgrade` header, is refused BEFORE any state is read or changed — fail
   closed; the page's own same-origin requests and a plain address-bar navigation still work (prove both, in a real Chromium).
   Correct the false sentence the verifier names (E-07-F3: "an old browser, a program").
3. E-07-T1 (TEETH). Nothing pins the listening address: bound to 0.0.0.0, 385 tests pass. ADD the test that reads the BOUND
   socket's own address of the real server and is red BY NAME on that mutant.
4. E-14-F1 (v1 + v2 CONFIRMED; also in released 2.4.0). `restore_payload` (find it: `reports/session_payload.py`, and its caller
   in `web/onepager_actions.py` / `web/lodestar_actions.py`) writes the record's lists to the session, THEN raises on a data
   date that is not yyyy-mm-dd, BEFORE the record's marking is applied. FIX: everything that can refuse is read and judged
   BEFORE the session is touched; a bad date is refused BY NAME (the house wording for a refused record), the session unchanged
   to the byte (lists, marking, settings — assert it); no HTTP 500. Then look for the CLASS: every other value of the record
   read after the first write to the session (the second verifier lists sites in `E-14-v2.json`) — fix each the same way or say
   why it cannot raise.
5. E-14-F2 (v1 + v2 CONFIRMED). On the no-script form route a restore that changes the session's marking says nothing. FIX: the
   restore's sentence reaches the landed page's banner on the form route as it reaches the toast on the scripted one (the
   verifier points at `web/lodestar_actions.py`), escaped, on both pages. DO NOT change WHETHER a restore may lower the marking:
   that is asked of the operator; build nothing for it.
6. E-06-F1 (TEETH). `web/lodestar_studio.py`'s file card: with `_e(doc.source)` removed, 256 tests pass. ADD the test that feeds
   a file NAME holding the five marks through the real upload route and counts the elements the card makes; red BY NAME on it.

YOU OWN: `src/schedule_forensics/lodestar/shortcut.py`, `src/schedule_forensics/lodestar/__main__.py`,
`src/schedule_forensics/lodestar/server.py`, `src/schedule_forensics/reports/session_payload.py`,
`src/schedule_forensics/web/lodestar_actions.py`, `src/schedule_forensics/web/onepager_actions.py` (the restore path only), and
NEW test modules `tests/lodestar/test_lodestar_lane_s_*.py`; an EXISTING test file only to move a pin BY NAME with its reason.
NOT YOURS (other lanes hold them): `reports/schedule_read.py`, `web/lodestar_schedule.py`, `reports/onepager*.py`, every
`web/static/*`, `web/lodestar_shell.py`, `web/lodestar_launch.py`, `web/lodestar_studio.py` (item 6 adds a TEST only),
`reports/xlsx.py`. If a fix needs one of them: STOP with `lead_ruling_needed`.
EVERY module here is carried by the archive: Python 3.10 syntax, std-lib only, a 3.10 probe of each changed module, "REBUILD
NEEDED". MUTANTS in copies, each red BY NAME: the PATH rule bypassed for each of the tools; the Origin check removed; the
Upgrade check removed; the date judged after the first write; the banner sentence dropped; 0.0.0.0. The full gate of the
common brief; additionally run EVERY file under `tests/lodestar/` whose name holds `server`, `restore`, `shortcut`, `main`,
`doors`, `origin` or `launch`, one at a time, before your edit and after.

## AMENDED BY R-93 (read it WHOLE in the rulings file; it WINS)
- YOU ALSO OWN `src/schedule_forensics/lodestar/mpp_bridge.py` for ONE change (`_program_on_path(name)`, same body;
  `_java_on_path()` returns `_program_on_path("java")`), `tests/ai/test_txlog_law1.py` for ONE pin move BY NAME, and the new
  `tests/lodestar/test_lodestar_lane_s_tools.py`. The predecessor's patch `scratch/LS-B/item1-E-08-F1.patch` is prepared and
  was proven in a scratch copy: apply it to T, then RUN everything R-93 conditions it on (the bridge-identity pins untouched;
  each `tests/lodestar/*bridge*` file before / after; the shortcut and start-up tests; the 3.10 probe).
- N1 of the predecessor (3.10 and 3.11+ read a record's data date differently) is NOT yours to fix: say what the lane's own
  E-14-F1 fix does with `20250207` on each interpreter (refused by name on both? on one?) — if the two interpreters DIFFER on
  what is refused, that is a `lead_ruling_needed`.

## AMENDED BY R-94 (it WINS)
- ITEM 7 (new): every date read from a RECORD (the data date; the window's two dates) is checked for the shape yyyy-mm-dd FIRST,
  on every interpreter, then parsed; anything else is refused by the name the lane already uses. Prove the record's writer
  writes no other shape (read it; round-trip the pinned populations); red first on 3.13 for `20250207` and `2025-W06-5`, and
  the same answer under Python 3.10 (run both); mutant "shape check removed" red BY NAME.
- N6: the FIRST VERIFIER measures whether LODESTAR's own process opens any connection (see R-94); the builder changes nothing for it.

## AMENDED BY R-98 (it WINS) — for the FIXER after the first verifier
- F1: a record's marking that is present but neither word is treated as CUI (applied, and named in the restore's sentence); red first.
- N1: on win32 the opener calls `os.startfile` itself; on failure it prints the address; no bare-name fallback (simulate the failure).
- T1 / T2: tests that kill "a relative-NAMED PATH folder is taken" for each tool and for the opener's PATH, BY NAME. T3, T4, X1 too.

## AMENDED BY R-103 AND R-105 (read both WHOLE in LEAD-RULINGS-A182.md; they WIN) — for the FIXER after the SECOND verifier
- R-103: a record with NO marking at all is CUI — applied and SAID in the restore's sentence — on every door (the second verifier
  measured the premise: no released and no current writer omits the key). Red first.
- ITEM 8 (R-105, the operator's ruling): a restore may RAISE the session's marking, NEVER lower it. Do exactly what R-105 says,
  item by item: every site where a record's marking is applied to a session; the sentence on both routes; red first through
  every door; pins that pinned a LOWERING restore moved BY NAME; the four mutants; the list of every route of either program
  that reaches the change, before and after. You OWN for it what the lane already gives you (the restore path in
  `reports/session_payload.py`, `web/lodestar_actions.py`, `web/onepager_actions.py`), the lane's new test modules, and an
  existing test file only to move a pin BY NAME. If the rule cannot be built at ONE site, STOP with the map.
- R-108's Nd, for the FIXER after the SECOND verifier: MEASURE what `POST /marking` does with a word that is neither `cui` nor
  `unclassified` (lane X's second verifier saw it TOGGLE the marking). If it can lower a CUI session, it is a LAW 1 PRODUCT
  finding: red first, then the smallest fix (an unknown word changes nothing and is refused by name). If it can only raise, say
  so with the printed line. Do NOT touch the marking toast's words (X2 is the carry-in JOIN step's, R-108).

## AMENDED BY R-110 (LEAD-RULINGS-A182.md; it WINS) — for the FIXER after the SECOND verifier: the WHOLE list, in this order
1. LS-V2-F1 + R-103 (absent marking = CUI, applied and said, every door). 2. R-105 item 8 (a restore never lowers the marking).
3. R-108 Nd (measure `POST /marking` with an unknown word; fail closed if it can lower). 4. T1-T8 of LS-V2.json, each killed BY
NAME (a padded / re-cased "unclassified" is unreadable -> CUI). 5. G1 (unknown Sec-Fetch-Site -> refused). 6. E1 (fixed words,
if its site is in a file you own; else say where it is). 7. X1 (correct the WORDS, not the rule) and X2 (the docstring).
NOT this lane: D1, D2, H1, N3 (lane R), H2, P1 (backlog), X2 of lane X (the marking toast's words — the carry-in JOIN step).
If items 1 and 2 meet at one site, build them there together and say so; if 2 cannot be built at ONE site, STOP with the map.
