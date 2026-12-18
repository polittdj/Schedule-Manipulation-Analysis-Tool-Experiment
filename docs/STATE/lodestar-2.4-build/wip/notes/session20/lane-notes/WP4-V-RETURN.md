# WP4-V — RETURN (verifier of the user documents; LODESTAR 2.5.0 close-out, lead A186, session 20)

Tree T = /tmp/claude-0/s/633146967856/scratchpad/build/wt/CLOSE (323e2c1). Edited ONLY lodestar/README.md and
docs/USER-GUIDE.md (DESIGN-SYSTEM.md and README.md: nothing false found, unchanged). Patch of my edits:
/tmp/claude-0/s/633146967856/scratchpad/build/notes/WP4-V.patch. Probes: /tmp/claude-0/s/633146967856/scratchpad/build/mut/WP4-V/s/
(each a COPY of an archive in mut/WP4-V/w/<name>/ with tools/mpxj copied beside as mpxj, fresh HOME + TMPDIR,
`python3 -I LODESTAR.pyz --no-browser --port N`). Released archives: `git show <c>:lodestar/LODESTAR.pyz`,
`--version` read: 64643f3 = 2.1.0, aaea250 = 2.2.1, 92d6427 = 2.2.2, bb33bd2 = 2.4.0. Nothing committed or pushed;
/home/user/b738 not touched; no byte under src/ changed; `build_lodestar.py --check` -> "current (2,016,613 bytes)",
sha256 4f34c4f2…cf1b.

## The two KNOWN ISSUES of R-202 (a) — were MISSING from the README; added (Limits of 2.5, first two bullets)
1. Data date typed digit by digit — REPRODUCED here (Chromium headless, en-US, 150 ms/key): box 12/18/2026, typed
   03142025 + Tab -> six POSTs (03-18, 01-18, 04-18, 02-18, 02-18, 05-18), box ends 2026-05-18. Same six POSTs and
   result on the released 2.4.0. Workaround measured: a slider drag sends ONE apply (2027-03-10). The calendar button
   (a native popup) cannot be driven here: the README says "was not tried". Also fixed the README's own Timeline line
   that TOLD the user to "type it" for today's date (now: slider or calendar button, not digit by digit).
2. Year 0002-0099 — measured on 2.4.0 AND 2.5 (HTTP, a twin workbook, text cells): "0026-03-01/0026-03-28" and
   "Mar 1 0026/Mar 28 0026" -> DATA 0026-03-01..0026-03-28, labels "3/1/26" "3/28/26", takeaway "26 to 2028";
   "3/1/0026" -> 2026-03-01, no word. IDENTICAL on 2.4.0 — this SETTLES R-202's UNVERIFIED clause: 2.4.0 does the same
   for the ISO and "Mar 28 0026" forms. README says "LODESTAR 2.4 does the same" for both issues.
   POLARIS² (in-process TestClient) reads the list the same way (shared parser) -> one sentence added to USER-GUIDE
   item 12. POLARIS²'s data date has an Apply button (no submit on change), so issue 1 is not POLARIS²'s.

## Every WP-4 sentence, classed
TRUE (how checked):
- Released readers (re-run, my own 300-row 8-lane list, one FRESH program per restore): 2.2.2 / 2.4.0 restore the
  2.5 list pptx/pdf/xlsx and draw ONE slide leaving the last rows off by name (2.4.0: 130 drawn / 170 off; 2.2.2:
  139 / 161; 2.5: 6 slides). Schedule export pptx/pdf/xlsx -> "Nothing restored from sched.*: the record is format 4;
  this program reads formats 1 and 2." in both. Record-less schedule pptx -> "2 swimlanes, 6 milestones and 0
  activities" (fixture tasks are one-day; 2.5 restores 6 activities). 2.1.0: schedule pptx/pdf "format 4; this program
  reads format 1", xlsx "Restored" with an empty slide; UID list pptx/pdf "format 2 …".
- Exposure sentence REPRODUCED from ANOTHER OS USER (`runuser -u nobody`, stdlib urllib) against a root-run 2.5:
  read /api/state (the owner's task), downloaded the PPTX, uploaded its own workbook (drawn), retitled, switched the
  marking (state cls cui -> unclassified), POST /quit -> LODESTAR exit 0. Cross-site: Origin other / Sec-Fetch-Site
  cross-site / Origin null -> 403; no header -> 303. Wording is fair: exact, not alarmist, not understated.
- Opt-outs: html translate="no" + notranslate meta on /onepager, /onepager-compare, /launch; every text box carries
  autocomplete=off, spellcheck=false, writingsuggestions=false (date inputs are not text boxes). Edge/Chrome honouring
  them: UNVERIFIED, already said so.
- Print (Playwright page.pdf, pdftotext, strips counted per sheet): /launch and empty /onepager -> ONE sheet, 2 strips,
  "Nothing on this page prints"; a deck with /api/state aborted -> ONE sheet, 2 strips, the NOT_LOADED words; A6 1.3,
  A5 1.9, Letter 2.0 -> 1 sheet; A6 1.4, A6 2.0, A5 2.0 -> 2 sheets, ONE strip each, no slide text; reload with the
  answer -> 6 sheets, 2 strips each. Code: retries 1 s, 2 s, 3 s after each failure (BOOT_RETRIES 3 -> ~1, 3, 6 s);
  printSlide asks again and prints only when the answer is in (never-answer = waits).
- Data date: an XML with StatusDate 2026-03-04 -> "the data date is 2026-03-04 (the file's status date)"; typed
  2026-06-30 -> "(set with the Data date control)"; none -> "(the computer's date)"; 9999-12-31 -> "Data date not
  applied — a slide draws dates from 0002-01-01 to 9998-12-31 only."
- Bounds: restore > 20 MB -> "Nothing restored — file exceeds the 20 MB cap.", page unchanged; list row and risk row
  dated 9999 skipped by name; declared ISO-8859-1 -> the UTF-8 refusal. Code constants: MAX_JSON_DEPTH 64,
  LAST_ROW 1,048,576, LAST_COLUMN 16,384, MAX_PADDED_CELLS 20,000,000, MAX_SCHEDULE_BYTES 64 MB, TASKS 200,000,
  ELEMENTS 5,000,000, MAX_EXTRAS 6, Text1-30 / Flag1-20 (SCHEDULE_HELP), SWEEP_AFTER_S = 180+120 = 300 s, MAX_LINKS 200,
  MAX_STEPS 60; _PIN 25 entries = tools/mpxj classes/** + lib/*.jar = 25 files; tempfile.mkdtemp (0700).
- Shortcut: 2.4.0 first run (Icon …/LODESTAR.png) -> 2.5 copied over: .desktop mtime unchanged, star kept ->
  `--shortcut`: served 200 AND Icon …/LODESTAR-compass.png.
- Driving slack: the archive's own format_days: -2940/480 -> -6.13 d, 271.525 -> 271.53, -1/480 -> 0.00 d, 0.625 ->
  0.63 (ROUND_HALF_UP = half away from zero). The aggregate 3,181 / 3,163 / 11 / 7 is ADR-0554's own measurement and
  its own suggested README sentence; tests/parity/test_ssi_path_page_slack.py pins a five-file subset. Not re-run.
- 400-digit risk impact -> HTTP 500 "LODESTAR hit an unexpected error.", the loaded list kept.
- POLARIS² (USER-GUIDE): list row 9999 skipped by name, data date and window 9999 "not applied" (TestClient). Word:
  always CUI (docx.py has no marking input). Excel follows the session marking (test_workbook_marking* green).
- DESIGN-SYSTEM: build_deck, paginate, Deck, slide_of (" · slide k of n"), CONTINUED (" (continued)"),
  ON_SLIDE_REASON, build_layout, left_off, LEGEND_CHIPS_YIELD all in reports/onepager.py; 5.0-pt floor (ruling 28);
  --lane-N-done 10 × 4 views in sf-themes.css, --viz-N-done in lodestar_tokens.css; the tone formula is the test's;
  printguard.js is the first script of both LODESTAR heads (served pages + lodestar_shell.py / lodestar_launch.py).
- Root README: Python-only for xlsx / XML; .mpp needs Java 17+ and mpxj; SF_MPXJ_HOME is one of the pins
  (mpp_bridge docstring) — consistent with WP-4's P21.

FALSE -> fixed in T (old -> new):
- README Timeline: "to draw today's date, type it" -> "set it with the slider or the calendar button (not digit by
  digit — see *Limits of 2.5*)" — the old text told the user to do the known issue.
- README 2.5-export paragraph: "(a list of 300 rows that 2.5 drew on 6 slides: 107 rows drawn, 193 left off)" read
  as universal -> "(in one list of 300 rows that 2.5 drew on 6 slides, 107 rows were drawn and 193 left off; how many
  depends on the list and the version)" — my 300-row list: 130/170 (2.4.0), 139/161 (2.2.2).
- README temp folder: "or on Windows its console window closed" stated as fact (no Windows host; code comment
  only) -> "and, we expect, its console window closed on Windows, which was not tried there".
- README Limits: "(2.4 was as slow)" -> "(2.4 was slow too)" — WP-4's own numbers: 16,000 chars 3.5 s on 2.4.0 vs
  5.5 s on 2.5.
- USER-GUIDE item 12: "a list row or risk row dated outside is skipped" on POLARIS², which has no risk upload route
  -> "a list row … (in LODESTAR a risk row too)".

UNVERIFIABLE HERE (each now SAID in the document): the calendar button; a closed Windows console; Edge/Chrome honouring
the opt-outs; very old browsers. Carried, not re-run: ADR-0554's aggregate; the 16,000 / 32,767-character timings
(CPU shared; WP-4's P11b).

## Constraints checked
- README: no 2.2.2 / 2.2.1 / 2.2.0 / 2.1.0 (count 0); "Version 2.5.0." present; no http / www added in any of the four
  files (diff vs 419c1e0).
- Tests that read the four files: 408 passed, 43 xfailed, 1 FAILED — tests/audit/test_audit_20260923_doc.py::
  test_a0923_doc_014 ("Highest ADR 0568" in docs/STATE/NEXT-SESSION-PROMPT.md vs tree ADR 0575): it reads only
  NEXT-SESSION-PROMPT.md, docs/adr/ and pyproject — not my files; caused by WP-5's ADRs 0569-0575; WP-6's to fix.
  After my last edits the README readers re-ran green (74 passed).

## Findings
- TEXT (fixed): the two R-202 known issues were missing from the README; added with workarounds.
- TEXT (fixed): the README told the user to type today's date; the 107/193 example read as universal; a Windows claim
  stated as measured; "2.4 was as slow"; USER-GUIDE's risk row on POLARIS².
- NOTE: R-202 (a)(2)'s UNVERIFIED clause is now MEASURED: 2.4.0 reads "0026-03-28" / "Mar 28 0026" as year 26 with
  "3/28/26" labels, the same as 2.5. The ADR / handoff text that carries "UNVERIFIED" can be updated.
- NOTE: doc_014 red on T from NEXT-SESSION-PROMPT.md's ADR number (WP-5/WP-6's file, not mine).
- NOTE: POLARIS² shares the year misreading (USER-GUIDE now says so) but not the typed-digit data date issue (Apply
  button).
