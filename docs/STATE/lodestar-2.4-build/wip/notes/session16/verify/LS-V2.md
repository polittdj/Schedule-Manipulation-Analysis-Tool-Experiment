# LS-V2 notes — verifier 2 of 2 (Fable 5.2), lane S (LAW 1), lead A182 — T = wt/LS @ 1bd831ae (lane staged in the index). I edit no tracked file.
Started 2026-12-11 00:04Z (date -u). Scratch: scratch/LS-V2/ (probes/, mut/, out/, rel/, cpython/).
- READ WHOLE: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A182.md (R-101..R-104), LEAD-RULINGS-A181.md's lane-S rulings
  (R-82, R-89, R-93, R-94, R-96, R-98) — the rest of A181 by its index only, lanes/LS.md whole, LS-B.md + RETURN, LS-V1.md + .json + RETURN,
  LS-FIX1.md + RETURN, LS-RV1.md + RETURN. All testimony; every earlier scratch is GONE: every probe / mutant here is re-created from its description.
- Import trap: PYTHONPATH=T/src:T/tests -> T/src/schedule_forensics/__init__.py, 3.13.18 (printed 00:04Z).
- `git -C T status --short`: 13 lines (7 M, 6 A), all staged; `git diff HEAD --stat`: 13 files, +1471 / -44. Diff of src + tests/ai READ WHOLE.
- ARCHIVE built in a COPY (scratch/LS-V2/arch/c: src + tools/lodestar + lodestar): "wrote lodestar/LODESTAR.pyz (1,854,825 bytes, 59 members)",
  sha256 ef55feee… = scratch/LS-V2/NEW.pyz. T's committed archive ae3c69fb… (pre-lane) = scratch/LS-V2/OLD.pyz, the control. T untouched.
- Probe client `probes/lib.py`: the archive started as a PROGRAM (`python3.10 -I NEW.pyz --port N --no-browser --no-shortcut`), raw http.client,
  hand-built multipart; imports nothing of the checkout.

## QC-3 — what my verdicts rest on, each attacked
- A1 "the fixer's rule is reached by every door": FELL for two doors — see F1 below (measured before reading the fixer's note as fact).
- A2 "no writer omits the marking key" (fixer's + re-verifier's claim, R-103 asks): SURVIVES — measured on the 48 archives ever committed, not on src alone.
- A3 "a PDF's record can be edited by hand and still read": SURVIVES (pdf_read reads the EmbeddedFile stream raw or Flate, /Length or endstream; no xref check on read).

## (a) fixer 1's marking rule through EVERY door — `probes/marking.py <310|313> <new|old>` -> out/marking-*.txt
An Unclassified session holding KEPTONE; a CUI export of SECRETSHIP (made by the program itself) with its marking rewritten; restored through the
real route under the hostile file name `Area & "Team" <b>'s.<ext>`. 24 shapes x 4 doors (xlsx settings row; PPTX custom-XML record; PPTX with the
record REMOVED = the Title's alt text; PDF embedded record) x form route (303 + landed banner) and scripted (Accept: application/json, toast)
x both restore routes x a Timeline and a Compare record (sampled off the main diagonal): 312 cases.
- NEW archive, 3.10 and 3.13: outputs BYTE-IDENTICAL (cmp). Every PRESENT value that is not exactly `unclassified` -> marking CUI, strips CUI in the
  next PowerPoint, sentence "... and marking CUI applied to both pages." (case, leading / trailing space, newline, ZWSP, full-width, '', null, 0, 1,
  true, false, a list, an object, 200,000 characters, the five marks, the sentinel, 'secret', 'U'): 0 failures. Exactly `unclassified` -> Unclassified, SAID.
  0 HTTP 5xx. (xlsx cannot hold null / list / object: 12 N/A.)
- OLD archive (control): 244 of 312 rows leave the CUI list on an Unclassified session, silent = LS-V1-F1 reproduced; gone on NEW.
- **F1 (PRODUCT, LAW 1; R-103 (a))**: the key ABSENT from a JSON record: PPTX record 8 of 8 and PDF 8 of 8 (both routes, both record pages, form
  and scripted): the CUI list lands, marking stays `unclassified`, the next PowerPoint carries SECRETSHIP under an Unclassified strip, and the
  sentence names no marking ("Restored the Timeline slide from cui list.xlsx: 6 item(s). The computer's date applied to both pages.").
  The xlsx door (row removed) and the record-less deck (key removed from the Title's alt text) default to CUI and SAY so: 16 of 16 fine.
  Printed: `ABSENT(key removed) ; pdf ; form ; onepager ; timeline ; 303 ; took ;  ; unclassified ; UNC-strip ; deckhas=True ; SILENT on marking ; PRODUCT…`

## (b) R-103 — can a real export WITHOUT the key exist? `probes/writers.py scratch/LS-V2/rel` -> out/writers.txt
- `git log --all -- lodestar/LODESTAR.pyz`: 48 commits; each archive extracted (`git show <c>:lodestar/LODESTAR.pyz`) and its OWN
  `reports/session_payload.py` parsed (ast): versions 1.0.0 (x2), 1.0.1, 1.0.2, 2.0.0 carry NO record writer at all (no session_payload.py; their
  decks carry no `LODESTAR slide:` / `LODESTAR item:` alt text either — git grep at ad2cfa14: 0 — so nothing of theirs restores);
  every archive from 2.1.0 (64643f37, ADR-0544) on — 2.1.0, 2.2.0, 2.2.1, 2.2.2, 2.4.0 and every #738 build, 43 archives — writes
  `"marking": 'unclassified' if getattr(st, 'unclassified', False) else 'cui'` UNCONDITIONALLY in build_payload's one dict; no pop / del of it anywhere.
  There is NO 2.3.x archive in any ref. The marking switch itself (`unclassified` in lodestar/server.py) is in 1.0.0 already.
- The CURRENT writer (T): the same unconditional line; build_payload has two callers (onepager_actions), both through it. POLARIS²'s session has no
  `unclassified` attribute -> writes "cui".
- VERDICT: no released and no current writer can write a record without the key; such a record is a hand-edited (or foreign-tool) one.
  R-103's premise STANDS: F1 is a PRODUCT finding for the fixer, not a STOP.

## (c) the win32 opener — READ, not run (no Windows host): UNVERIFIED on Windows
- CPython's own `Lib/webbrowser.py`, 3.10.20 (this machine's) and 3.13.18: `WindowsDefault.open` = `sys.audit("webbrowser.open", url)` [3.13 also
  `self._check_url(url)`], `os.startfile(url)`, `except OSError: return False`, else True; `register_standard_browsers` on win registers
  "windows-default" FIRST, then every one of firefox / firebird / seamonkey / mozilla / netscape / opera / IEXPLORE (3.10) or firefox / seamonkey /
  mozilla / chrome / opera / msedge / MicrosoftEdge.exe (3.13) that `shutil.which` finds, as `BackgroundBrowser(<bare name>)`; then `BROWSER`
  (os.pathsep-split) is PREPENDED (preferred=True) on every platform.
- CPython's `Modules/posixmodule.c` `os_startfile_impl`, branches 3.10 and 3.13 (fetched from raw.githubusercontent.com, cpython/3.10 and /3.13;
  scratch/LS-V2/cpython/): identical bodies — `NotImplementedError` when ShellExecute is not there; two audit events; `Py_ShellExecuteW`;
  `rc <= 32` -> `win32_error_object("startfile", …)` = an OSError.
- So LODESTAR's `try: os.startfile(url) except OSError: return False; return True` IS the standard library's own Windows way, minus the fallback:
  the simulation (a module-local `sys`, `os.startfile` patched to raise OSError) is FAITHFUL to the Python level. Two differences, both NOTES:
  (i) `BROWSER` is no longer read on Windows (webbrowser tried a BROWSER choice BEFORE the default handler — itself a bare-name start);
  (ii) NotImplementedError (a Windows with no ShellExecute) escapes, as it did through webbrowser.open (same behaviour, a traceback at start).

## The record FUZZED through the real door — `probes/fuzz.py <310|313> new pptx` -> out/fuzz-310-new-pptx.txt, fuzz-313-new-pptx.txt (DONE 00:34Z)
A CUI export made by the program (list + 1 logic link + the risk template's register + window + data date + title; and a Compare pair), its
JSON record rewritten ONE field per case (every key of the record, of each list, of a link, of the register; a row's number and cells; each
replaced by REMOVED / null / 0 / -1 / 7 / 1.5 / 10**400 / 1e999 / NaN / true / [] / ['x'] / rows / {} / '' / 100,000 characters / far dates /
far windows / an impossible date / ' ' / the five marks / 5,000-deep nesting), restored by the scripted route through the PPTX record door into an
Unclassified session holding KEPTONE; then every page, state and export of the session is asked. 1,975 cases an interpreter.
- BOTH interpreters: 0 "refused but session touched"; the only "CUI list on an Unclassified session" rows are `rec.marking <- REMOVED` (timeline,
  compare) = F1. 1,960 ok; what answers 500 or hangs (the same 16 rows on 3.10 and 3.13):
  * `rec.window` ending 9999-12-31 (4 rows): the restore's answer is HTTP 500 — N3 below (a crash AFTER a correct restore).
  * a list ROW NUMBER of 10**400 (3 rows): restored; then GET /export/xlsx/<page> never answers — H1.
  * a risk-register CELL of 100,000 characters (6 rows): the restore never answers (>30 s, the program frozen) — H2.
- **3.10 != 3.13 on 79 of 1,975 cases — exactly the 5,000-deep-nesting ones (finding D1).** `diff` of the two outputs: 158 lines, all `<- deep`.
  3.10: all 79 "Nothing restored from fuzz.pptx: the record is not JSON." (json.loads raises RecursionError; the sentence is false: it IS JSON).
  3.13: 38 refused by ANOTHER sentence ("names no page", "carries no lists", "format [[[[…") and 41 RESTORED (e.g. `rec.links <- deep`: restored with
  0 links; `rec.marking <- deep`: restored, marking CUI and said). One record, two answers: R-94's rule ("one input must give one answer on every
  interpreter the archive supports") does not hold for a record nested between 3.10's recursion limit and 3.13's. No writer nests past ~6. LAW 1
  holds on both (what 3.13 restores it marks CUI unless the record says `unclassified`).
- The proxy reported "www.google.com:443 connect_rejected x9" while the first fuzz ran (00:14Z): my processes then were python + the archive only,
  no browser (R-98's settled class: another agent's full Chromium). Not traced.

## N3 (the first verifier's note) — WHERE the 500 is raised: `probes/n3.py` in process on T's source -> out/n3.txt
- `restore_payload` RETURNS ("Restored the Timeline slide from cui list.xlsx: 2 item(s). The computer's date and marking CUI applied to both
  pages."); session after it: unclassified=False (the marking APPLIED), the file's list, window (2027-01-01, 9999-12-31), the banner set, the log
  step recorded. THEN the page's render raises `OverflowError: date value out of range` at reports/onepager.py `plot_window`
  (`window[1] + dt.timedelta(days=1)`), reached from `build_deck` <- `_timeline` <- web/onepager.py `_onepager_deck` <- `studio_state`.
  => NOT E-14-F1's class: a plain crash AFTER a correct restore; nothing of the record is on the session under the wrong marking.
- The page's OWN window control does the same with no record at all (perform(window) accepts 2027-01-01 → 9999-12-31; the page then raises at
  the same line). End 9999-12-01 raises ValueError; 9998-12-31 renders (0.48 s). A window starting 0001-01-01 renders.
- WHAT THE USER SEES (measured through the program by the fuzz): scripted — the restore's fetch is answered 500 "LODESTAR hit an unexpected
  error." (text/plain, no page, no marking strip); then /onepager, its state and its three exports answer 500 until the window is cleared
  (POST /onepager/window action=clear recovers: my reset did it 4 times) — the other page still answers 200. Pre-existing, reports/onepager.py
  (not the lane's file). NOTE for the backlog (a window's end is not bounded).

## H1, H2 — values that make a door HANG (the one session lock is held: every other request waits) — out/n3.txt, pre-existing, beside the lane
- H1 a list row NUMBER (the record's `rows[i][0]`, any JSON integer; `_check_rows` asks only `isinstance(int)`): the workbook export builds its
  restore sheet one row per number up to the last (`_rows_table`: `range(2, last + 1)`). Measured in process: last row 100,000 -> 1.1 s, +80 MB;
  1,000,000 -> 12.2 s, 15 MB of .xlsx, +1,057 MB RSS; 3,000,000 -> 37.9 s, +2,389 MB; 10**400 -> never (memory until the process dies).
  A REAL list reaches it too: Excel's last row is 1,048,576 (a stray cell at the foot of a sheet) — UNVERIFIED through an upload (not run).
- H2 a risk-register cell's LENGTH: the page's render is quadratic in it — swimlane of 1,000 characters 0.08 s; 4,000 -> 1.0 s; 16,000 -> 18.4 s
  (32,767 = Excel's own cell limit: see out/n3.txt); 100,000 -> no answer in 30 s. Reachable by a plain risk-register upload as well.

## The foreign-origin doors in a REAL Chromium 158.0.8127.88 — `probes/doors.py new` -> out/doors-new.txt (rc 0, 00:39Z)
41 vectors the first verifier's 24 did not hold, from a page of another origin on `localhost:<F>` (cross-site) AND `127.0.0.1:<F>` (same-site) = 82
rows; each aimed FIRST at an echo server (what Chromium really sends) THEN at LODESTAR (the archive as a program, 3.10). Outcome read by a
header-less GET afterwards: the analyst's one-shot sentence still waiting, the marking still CUI, the program alive.
- img, script, stylesheet, iframe, object, embed, audio, video poster, CSS background, link preload, fetch no-cors / cors / with credentials, XHR,
  fetch no-cors POST /marking, fetch JSON POST /api/marking (its preflight), no-cors text/plain POST /api/marking, sendBeacon POST /marking,
  auto-submitted form POST /marking (top level, in an iframe, text/plain), multipart form POST to the restore route, form POST /quit, form POST
  /undo, form GET to the state, top-level navigation to the state / an export / a static file, meta refresh, window.open, WebSocket,
  EventSource, a Worker's fetch, and through a REDIRECT of the foreign server: 302 img / fetch / iframe / navigation to the state, a 307 of a
  form POST onto /marking, a 303 of a form POST onto the state: **79 of 79 leave the sentence, the marking and the program as they were.**
  What Chromium sends is in the file per vector (e.g. `POST /marking site=cross-site mode=navigate dest=document origin=foreign`; the 307 one
  `origin=null`; from 127.0.0.1:<F> `site=same-site`): every one carries Sec-Fetch-Site, so each is refused by the gate that was there; the
  lane's Origin / Upgrade lines are reached only by the WebSocket handshake (refused).
- THE NAMED LIMIT, for the record (4 rows): a top-level navigation (direct, or through the foreign server's 302) to a PAGE opens it: 200, the
  sentence is taken and SHOWN in that window. As server.py says.
- DNS REBINDING's Host (Chromium started with `--host-resolver-rules=MAP rebind.test 127.0.0.1`): http://rebind.test:<L>/onepager-compare -> 400
  `{"error": "invalid host header"}`; that origin's own fetch 400, its own POST /marking 400; the sentence still waits, marking CUI.
  http://0.0.0.0:<L>/ -> the same 400s. `localhost` and `127.0.0.1` are the server's own names (200).
- Host by raw request: evil.example, evil.example:<own port>, empty, `localhost.`, `127.0.0.1` with no port, `[::1]:<L>`, `0.0.0.0:<L>`,
  `127.1:<L>`, `x@127.0.0.1:<L>` -> 400 for GET and POST, nothing read or changed. `LOCALHOST:<L>` and ` 127.0.0.1:<L> ` (spaces) are taken as own.
- A form POST with NO fetch metadata (raw; what a browser without Fetch Metadata sends): foreign Origin 403; `Origin: null` 403; another loopback
  port 403; `http://127.0.0.1:<L>@evil.example` 403; own Origin 303 (also spelled https, upper case, with a path).
  **NO Origin at all + a foreign Referer -> 303 and the marking IS switched to Unclassified** (NOTE P1: the POST door's limit — SEC-2's
  "absent-Origin non-browser clients pass", web/security.py — is a browser's too where it sends neither header on a form POST: Internet Explorer
  11, Firefox before 70. server.py names the GET limit; it does not name this one. Pre-existing; not the lane's change.)
  (One printed line of that loop shows `marking=unclassified` beside a 400: it is the state my previous raw POST left — the loop resets AFTER each row.)

## (5) What a user does TODAY, real Chromium, scripted AND JavaScript off — `probes/flows.py new` -> out/flows-new.txt (rc 0, 00:41Z)
- /launch 200, /onepager 200; a list loaded through the page's own file input under the name `Area & 'Team' <b>'s S1.xlsx` (0 elements made;
  page census {b: 11, img: 0, script: 5, iframe: 0} = its benign twin); xlsx / pptx / pdf downloaded by the page's own links (5,596 / 11,432 /
  4,845 bytes); the marking switched by the page's button (both bars flip; with scripting the bars repaint with no reload).
- Each CUI export restored through the page's own restore control into an Unclassified session holding KEPTONE: the bars read
  "Controlled Unclassified Information • CUI" afterwards — WITHOUT a reload in the scripted mode — and the page says "Restored the Timeline slide
  from …: 6 item(s). The computer's date and marking CUI applied to both pages." (banner with scripting off; 0 elements made). 3 of 3 formats x 2 modes.
- fixer 1's rule through the PAGE: xlsx marking cell 'CUI', xlsx marking row removed, PPTX record 'Unclassified' -> CUI bars, said. 6 of 6.
- **F1 through the PAGE, both modes: the PPTX and the PDF with the record's marking key removed -> SECRETSHIP drawn under
  "Unclassified • no CUI controls asserted" bars, sentence "… The computer's date applied to both pages."** (4 of 4.)
- HOSTILE FEED (4): a record whose own list name and title are `Area & "Team" <b>'s S1<b>&"'` restored: the sentence shows them as text, 0
  elements made in the banner / toast, census unchanged, both modes; the same record with a hostile data date: refused by the fixed words.
- 201 (scripted) / 421 (no script) requests: 0 with Upgrade, 0 answers >= 400, 0 page errors.
- A probe artefact, checked and dismissed (`probes/refused_dom.py`): after a refused restore the scripted page's text still held "SECRETSHIP" —
  in the inert boot data (`<script id=lsState>`, the state the page was LOADED with, from an EARLIER successful restore); the server's session
  held KEPTONE only and nothing visible showed it. Not a finding.

## The PATH rule through the PROGRAM, shapes the first verifier did not hold — `probes/pathrule.py 310 new` -> out/pathrule-310-new.txt (rc 0)
Marker programs under 25 names in the working folder and in ./rel; HOME fresh (first run), DISPLAY set; one start per PATH.
(My first run of this probe ended each program after 2 s — before the first run's icon was drawn — and proved nothing: discarded, re-run waiting
for the shortcut's marker file.)
- `./`, `./.`, `rel/`, `rel/..`, an EMPTY PATH, PATH UNSET, `:`, a space entry, `~`, a RELATIVE symlink to the working folder: 0 planted
  programs ran in 10 of 10; the console says "No browser was opened: open http://127.0.0.1:<port>/launch in your browser."
- Control (`.::rel:./:<safe>:/usr/bin:/bin` and full entries with a trailing slash): the safe gio and xdg-open are started by their full path;
  the opener's PATH is `<safe>:/usr/bin:/bin`; its inner bare `gio open` resolves to the safe one. (The SHORTCUT's gio child inherits PATH
  whole — a real gio is a binary that starts nothing: noted, not a finding.)
- **A FULL path that IS the working folder — a full-path symlink to it, its own full path, `/proc/self/cwd` — IS asked: `./gio` and
  `./xdg-open` RAN in 3 of 3** (`PLANTED ./gio RAN: <T>/work/gio set …/LODESTAR.desktop metadata::trusted true`,
  `PLANTED ./xdg-open RAN: <T>/work/xdg-open http://127.0.0.1:<port>/launch`). That is the rule as built ("only folders PATH names by a FULL
  path are asked") and the product's twin (ADR-0556 / 0561) — but the lane's own words are stronger: lanes/LS.md item 1 "never the working
  folder", shortcut.py's docstring and the tools test's docstring "never the working folder, never a relative or empty entry". -> X1 (TEXT) and a
  question for the lead (should a full entry that resolves to the working folder be passed over?).

## (1) the ORIGINAL defects, each rebuilt by me from the first verifiers' claims, OLD archive = red, NEW = gone (the program under Python 3.10; 3.13 where said)
- Item 1 E-08-F1 — `probes/pathrule.py 310 old` -> out/pathrule-310-old.txt: planted programs RAN on `./`, `./.`, `rel/`, `rel/..`, `:`, an empty
  PATH, a relative symlink and the control's `.::rel:./…` (e.g. `PLANTED rel/gio RAN: rel/gio set …/LODESTAR.desktop metadata::trusted true`,
  `PLANTED ./xdg-settings RAN: xdg-settings get default-web-browser | PATH=`, `PLANTED rel/xdg-open RAN: rel/xdg-open http://127.0.0.1:<port>/launch`).
  NEW (out/pathrule-310-new.txt): 0 on every relative / dot / empty / unset shape. GONE.
- Item 2 E-07-F1 — `probes/doors.py old websocket eventsource img` -> out/doors-old-control.txt: the foreign page's WebSocket (Chromium sends
  `GET /api/state site=- mode=- dest=- origin=foreign upgrade=websocket`) TAKES the sentence from both foreign hosts (2 of 2 "NOT OK"); NEW: the
  same vector leaves it (out/doors-new.txt). GONE.
- Item 3 E-07-T1 — `probes/listen.py` (the kernel's table for the program's own socket inodes): 127.0.0.1 only, one socket, under every flag
  (see below); the mutant 0.0.0.0 is in mut.py.
- Items 4, 5, 7 — `probes/e14.py <310|313> <new|old>` -> out/e14-*.txt: a CUI export whose `today` cell is a NUMBER (46090), words, `20270301`,
  `2027-W09-1`, restored into an Unclassified session holding KEPTONE, form and scripted route.
  OLD 3.10: HTTP 500 x8, the FILE's list on the session, marking unclassified, next PowerPoint "SECRETSHIP=True, UNCLASSIFIED strip" (E-14-F1).
  OLD 3.13: 500 for the number and the words; `20270301` / `2027-W09-1` RESTORED ("Data date 20270301 … applied") — the R-94 split.
  NEW 3.10 == 3.13 (cmp: byte-identical): 8 of 8 "Nothing restored from typed.xlsx: the record's data date is not a date written yyyy-mm-dd.",
  session KEPTONE (unchanged), marking unclassified, next PowerPoint has no SECRETSHIP; the untouched export restores, marking CUI, said. GONE.
  E-14-F2: an Unclassified export restored by the FORM route into a CUI session: OLD landed banner `[]`; NEW `['Restored the Timeline slide from
  unc list.xlsx: 6 item(s). Data date 2027-03-01 and marking Unclassified applied to both pages.']`. GONE.
- Item 6 E-06-F1 (TEETH): the card test + its mutant in mut.py; in Chromium the hostile file name makes 0 elements (flows).

## (c) continued — the win32 opener and the rule's Windows branch, SIMULATED (Python level only; UNVERIFIED on Windows)
- `probes/win_sim.py <archive>` under python3.10 -I and 3.13 -I -> out/win-sim.txt: sys.platform "win32", os.startfile raising OSError, a
  `firefox.EXE` in the working folder, PATHEXT=.EXE, CPython's OWN webbrowser reloaded under that platform, subprocess.Popen a recorder.
  NEW (both interpreters): `open_browser -> False ; os.startfile called with ['http://127.0.0.1:1/launch'] ; programs STARTED: [] ; webbrowser's
  try order was built: None`. The pre-lane call (`webbrowser.open`, both archives' webbrowser): `-> True ; try order ['windows-default',
  'firefox'] ; programs STARTED: [['firefox', 'http://127.0.0.1:1/launch']]` with `shutil.which('firefox') -> ./firefox.EXE` (LS-V1-N1 reproduced).
- `probes/winrule_sim.py <NEW.pyz | tree>` -> out/winrule-sim.txt (3.10 from the archive, 3.13 from T/src): `_WINDOWS` True, CPython's Windows
  `shutil.which` body. A full folder alone holds py / powershell / java: each found by its full path; the shortcut's interpreter is the full
  `py`. The WORKING FOLDER holding planted py / powershell / pwsh / java too: every lookup answers None (the working folder's copy is found
  first and refused as no full path) -> the shortcut falls back to the running interpreter and "PowerShell was not found": nothing planted is run.
  NO TEST runs this branch for py / powershell (the lane's "windows tools" test patches `shortcut.sys` only; the rule runs its POSIX body) — see
  the mutants M1 / M2.
- macOS, READ only: 3.10's webbrowser runs `os.popen("osascript", "w")` (a shell, a bare name), 3.13's `/usr/bin/osascript` — R-93's recorded
  limit stands; UNVERIFIED.

## The listening address under every start-up flag — `probes/listen.py 310 new` -> out/listen-310-new.txt (3.13 the same on the address)
13 starts ((no flag), --no-browser, --no-shortcut, --shortcut, their pairs, --shortcut with --no-shortcut, --port 0 / a free one / a BUSY one /
70000 / -1 / 1): the kernel's table shows ONE listening socket of the process, on 127.0.0.1, read 1.5 s after the start AND again after the
first run's shortcut was written (asserted equal); /proc/net/tcp6 is absent on this machine (no IPv6: UNVERIFIED there). A busy, a too-large and
a negative port fall back to a free one on 127.0.0.1. The shortcut is written unless --no-shortcut (which wins over --shortcut); with no opener
on PATH the console says "No browser was opened: open http://127.0.0.1:<port>/launch in your browser."
(My first run of this probe ended each program before the first run's icon was drawn: its shortcut column was void and was re-run.)

## (a) Compare's two slots and the Timeline's list slot as doors — `probes/slots.py 310 new` -> out/slots-310-new.txt
A CUI export (xlsx healthy / marking row removed / 'CUI' / 'unclassified'; pptx; pdf; each also with its marking key removed; a pptx and a pdf
named .xlsx; an xlsx named .xml) dropped on /onepager/upload, and on /onepager-compare/upload slot=prior and slot=current, form and scripted, into
an Unclassified session holding KEPTONE: 66 drops, 0 taken — "That workbook is a LODESTAR export, not a list — drop it on “Restore a slide”…" /
"That is a PowerPoint, not a list…" / "That is a PDF, not a list…"; session and marking unchanged.

## The OTHER two doors fuzzed — `probes/fuzz2.py <310|313> new` -> out/fuzz2-310-new.txt (3.13: see below)
The workbook's settings sheet (each of its rows' value x 21 replacements, each sheet dropped) and a deck that LOST its record (each key of the
Title's alt text and of an item's alt text x 18 JSON values), Timeline and Compare: 1,309 cases, scripted route, the same oracle.
- 3.10: 1,259 ok; 0 hangs; 0 "refused but session touched". xlsx `marking` cell: 20 of 21 shapes -> CUI and said (the row removed too); only
  `unclassified` lowers, and SAYS "marking Unclassified applied". 46 answers of HTTP 500:
  * 6 = a window ending 9999-12-31 (xlsx `window` cell x2 x 2 pages; the deck's `window` x 2 pages): N3 (after a correct restore).
  * 40 = a deeply nested value in the deck's alt text ("deep", 3,000 levels): HTTP 500 "LODESTAR hit an unexpected error." with the session
    UNTOUCHED (took=False, marking unchanged) — D2: `pptx_read._record` catches ValueError only; json's RecursionError escapes `read_pptx`
    (whose docstring says "Never raises on the bytes a drop can hand it"). Not the lane's file; pre-existing.
- `probes/deep.py <archive>` -> out/deep.txt, the depth at which the interpreters part: nesting <= 900 both read; 1,100 / 3,000 / 5,000: 3.10
  refuses the record ("the record is not JSON") and answers 500 on the deck door, 3.13 reads both (and a restore goes on); 20,000 and up: both
  refuse the record and both raise on the deck door.

## N6 re-measured for my own start (strace -f, the NEW archive, 3.10, env -i, a first run + 5 requests): socket() 1, bind 127.0.0.1, connect() 0;
   execve: python3.10, /usr/bin/gio (full path) and my own `timeout`. The proxy's "www.google.com:443 refused" lines seen during my probes
   (00:14Z x9, 00:37Z x7) came while I ran no browser or only chrome-headless-shell against loopback: not traced further (R-98's class).
- fuzz2 on 3.13 (out/fuzz2-313-new.txt): 1,299 ok, 6 x HTTP 500 (the six 9999 windows). `diff` against 3.10: 80 lines = exactly the 40
  deep-nesting cases of the deck door — 3.10 answers HTTP 500 (session untouched), 3.13 RESTORES them (marking CUI, said). So over both fuzzes:
  3,284 cases an interpreter; 3,165 give ONE answer on 3.10 and 3.13; the 119 that do not are all nesting between the two interpreters' limits (D1).

## G1 — the GET gate fails OPEN on a Sec-Fetch-Site value it does not know (raw requests; out/gate-open.txt)
`GET /api/state` with `Sec-Fetch-Site: cross-origin` (or `xyz`) + `Origin: http://evil.example`: 200, the answer carries the one-shot sentence
(taken); the same headers on POST /marking: 403. `_may_get` asks the lane's Origin line only when Sec-Fetch-Site is ABSENT, and lets every
value but `cross-site` / `same-site` through; the POST door lets only `same-origin` / `none` through. No browser sends another value today
(the standard has four): unreachable on real inputs — NOTE (hardening), not a finding against the lane's item 2.

## Mutants — first attempt stopped (00:56Z), no result kept from it
The copy lacked tools/mpxj: test_lodestar_mpp_bridge.py ran 5.5 min with 12 reds on the UNMUTATED copy (the converter-dependent tests). The run
was stopped before any mutant was applied (the mutated files compared byte-equal to T's: cmp x9). Fixed: tools/mpxj copied in; the bridge file
is run by its PATH-rule tests only (-k, named in mut.py); mut.py now prints an unmutated BASELINE first. Re-running (chainC.sh).

## Python 3.11 and 3.12 (the first verifier's UNVERIFIED) — the archive as a program under /usr/bin/python3.11 (3.11.18) and python3.12 (3.12.3)
- `probes/e14.py 311 new`, `312 new`: byte-identical to 3.10's output (cmp). `probes/marking.py 311 new`, `312 new`: the 312-case matrix
  byte-identical to 3.10's (so F1 is on all four interpreters; fixer 1's rule holds on all four).
- NOT run on 3.11 / 3.12: the two fuzzes (so where 3.11 / 3.12 stand on the nesting difference D1 is UNVERIFIED).
- CI, READ (.github/workflows/ci.yml): the `test` matrix is 3.11 + 3.13; the `lodestar-py310` job runs `tests/lodestar/test_lodestar_py310.py`
  only. `test_lodestar_lane_s_dates.py::test_python_3_10_gives_the_same_answer_as_this_interpreter` finds its 3.10 by LODESTAR_PYTHON310 or
  `python3.10` on PATH and SKIPS with neither — so whether any CI job RUNS R-94's 3.10 half is UNVERIFIED (not run; the first verifier's N5 stands).

## Mutants, second attempt (01:00Z): five ran RED by name (B-gio / B-py / B-powershell bare which: 4 red each; browser through webbrowser: 8;
   opener inherits PATH: 2) — then I STOPPED the run again: test_lodestar_server.py takes 3 min 11 s in the copy and has 34 reds on the UNMUTATED
   copy (its schedule-upload tests; a copy artefact, not chased), which would have read as false reds for the three server mutants. The copy's
   one mutated file was restored from T (cmp), its archive rebuilt (== NEW.pyz). The server file is now run by its door tests only (-k, in
   mut.py); the run continues from the sixth mutant (chainD.sh).

## (6) MUTANTS — `mut/mut.py` in the COPY mut/tree (never T), each test file run whole and alone; out/mutants.txt (DONE 01:08Z)
BASELINE of the unmutated copy (its archive rebuilt = NEW.pyz): 16 test files, all green (tools 19, doors 18, restore 11, marking 16, dates 35,
card 1, txlog 63, restore_api 15, shortcut 8, session_payload 18 / _schedule 94 / _uid 41, record_2_2 22, deck_fallback 28; the bridge's 14
PATH-rule tests and the server's 33 door tests by -k).
- 42 mutants. **34 RED BY NAME**:
  * the lane brief's families, re-created from their descriptions (15): gio / py / powershell bare which 4 red each; browser through webbrowser 8;
    opener inherits PATH 2; the rule = bare which 21 (tools 14 + the bridge's 7); Origin check removed 3; Upgrade check removed 3; 0.0.0.0 2;
    date judged after the first write 20 (restore 7 + dates 13); banner dropped 2; card escape removed 1; data-date shape check removed 6;
    window shape check removed 7; the old census pin 1.
  * the first verifier's four survivors, now red: V11b 4, V19 1, V16 1, V9 1.
  * fixer 1's six: F1a 14, F1b 2, F1c 18, N1a 2, N1b 1, N1c 1.
  * mine: M4 marking applied on the Timeline only 2 (restore + record_2_2); M7 Linux falls back to webbrowser when no opener 5; M8 own origin
    by host name only 3; M9 Upgrade refused only for "websocket" 1 ([connection-upgrade-only]); M10 Origin check skipped on a page path 1
    ([origin-null]); M12 a REFUSED restore still raises the marking 18; M13 os.startfile through a verb 2; M16 bound to "" 2.
- **8 SURVIVE** (behaviour of each shown in a second copy, `mut/show.py <name> <case>` -> out/mutant-behaviour.txt):
  * **M1** the rule's WINDOWS branch still hard-wired to "java" (`shutil.which("java")`): tools 19, bridge 14, shortcut 8 passed. Simulated win32:
    `py -> <T>/full/java.EXE ; powershell -> <T>/full/java.EXE ; … shortcut._interpreter() -> '<T>/full/java.EXE'` — the shortcut would start java.
  * **M2** the WINDOWS branch takes an answer that is no full path, for every program but java: the same files pass. Simulated win32, planted
    tools in the working folder: `py -> ./py.EXE ; powershell -> ./powershell.EXE ; pwsh -> ./pwsh.EXE` — E-08-F1 on Windows. LAW 1 GUARD.
  * **M3** `marking.strip() == "unclassified"`: marking 16, restore 11, restore_api 15, session_payload 18 passed. A CUI record marked
    `unclassified ` (a trailing space) into an Unclassified session: `unclassified=True ; … marking Unclassified applied`. LAW 1 GUARD
    (R-98's rule: only the exact word lowers; the tests hold case, an empty cell, `cui `, a number, null, a list — never a padded `unclassified`).
  * **M5** the workbook door's default for an ABSENT marking row = "unclassified": 7 files pass. A CUI export with the row removed into an
    Unclassified session: `unclassified=True ; … marking Unclassified applied`. LAW 1 GUARD (no test removes the row).
  * **M6** the record-less deck door's default = "unclassified": 6 files pass; `unclassified=True` likewise. LAW 1 GUARD.
  * **M14** the opener's PATH drops `.`, the empty entry and names beginning `rel` only: tools 19 passed. PATH `bin:tools/x:..:rel:/usr/bin:/bin`
    -> the opener gets `bin:tools/x:..:/usr/bin:/bin`. LAW 1 GUARD — said plainly: this mutant is written against the fixture's own folder name
    (`rel`); the hole it shows is that ONE relative name is sampled (no assert that every entry of the child's PATH is a full path).
  * M11 the restore's sentence written to BOTH pages' banners: restore 11, restore_api 15 passed — the other page then shows a stale "Restored the
    Timeline slide…" too. Not a LAW guard.
  * M15 a record window of THREE entries is taken by its first two: dates 35 passed. Not a LAW guard.

## (7) THE GATE — T, one file per pytest run (out/gate.txt), 01:09-01:12Z
- lane files: card 1, dates 35, doors 18, marking 16, restore 11, tools 19 passed; tests/ai/test_txlog_law1.py 63; test_windowless_subprocess 15.
- shortcut 8, launch 5, launch_browser 14, restore_api 15, server 197, mpp_bridge 263, review_findings 29, session_payload 18 / _schedule 94 /
  _uid 41 / _done_part 62, record_2_2 22, deck_fallback_schedule 28, test_launcher 14 — all passed.
- tests/lodestar/test_lodestar_pyz.py: 2 failed / 34 passed = test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (the lockstep pair): **REBUILD NEEDED**.
- `ruff check .` rc 0 "All checks passed!"; `ruff format --check .` rc 0 "2276 files already formatted"; `python -m mypy src/` rc 0 "no issues
  found in 195 source files"; `bandit -q -r src` rc 0 (nosec warnings only).
- 3.10: the six changed modules parse (feature_version 3.10) and compile under python3.10; in the COPY (its archive rebuilt, == NEW.pyz)
  tests/lodestar/test_lodestar_py310.py with LODESTAR_PYTHON310 set: 11 passed; every probe above ran the built archive under python3.10 -I.
- (2) the diff read whole (src, tests/ai): no existing assert deleted (one test line removed: the census pin, moved by name to a LARGER exact
  set, R-93 / R-98); no new file written, no socket made; two new program starts, both pinned in the census (`subprocess.Popen` = xdg-open by
  its full path; `os.startfile`); the one new page sink is the landed page's banner (escaped: 0 elements under the hostile feed).
- `git -C T status --short`: 13 lines as at my start; `git diff` (unstaged) empty; T's archive ae3c69fb… untouched. I edited no tracked file.
- One program of mine was found still running at the end (the archive on a scratch port, left by a flows.py run that had stopped on a
  timeout at 00:40Z): stopped by its pid at 01:13Z. Nothing of mine runs now.

## WHAT FELL IN MY QC-3 / what I got wrong on the way (each re-run)
- "every door applies fixer 1's rule": FELL for the PPTX record and the PDF (F1).
- "2 s is enough for a first run": FELL — the first run draws its icon for seconds under 3.10; the first PATH and flag probes ended the
  program before the shortcut or the opener: void, re-run waiting for the shortcut's marker file.
- "the copy is a faithful instrument for every test file": FELL twice (no tools/mpxj; the server file's schedule tests red on the unmutated
  copy): the mutant run was stopped twice, the copy checked byte-equal to T and its archive rebuilt before each restart; a BASELINE is printed.
- "SECRETSHIP in the page's text means it is shown": FELL — the scripted page keeps the state it was LOADED with in an inert script (refused_dom.py).
- "3.10 and 3.13 give one answer on every record": FELL for nesting between their limits (D1).

## UNVERIFIED
Windows and macOS (everything there is read or simulated at the Python level); a real `xdg-open` (none on this machine: marker scripts stood
in); Firefox / Safari / Edge; Excel itself; a machine with IPv6; H1 through a plain upload of a workbook whose last row is 1,048,576; the two
fuzzes on 3.11 / 3.12; whether CI runs the dates test's 3.10 half; the source of the proxy's www.google.com refusals seen during my runs.

## STATUS: FINDINGS — 1 PRODUCT (F1, LAW 1, R-103), 6 TEETH on a LAW 1 guard's branch (M1, M2, M3, M5, M6, M14) + 2 other survivors (M11, M15),
   2 TEXT, notes N3 / H1 / H2 / D1 / D2 / P1 / G1 / W1 / E1. Items 1-7 of the lane brief and fixer 1's F1 (present-but-neither-word), N1, T1-T4, X1 HOLD.
