# Lane P — FIX ROUND (session 19, lead A185): P-FIX1 -> P-RV1 -> P-V2 (ADR-0564's one loop + the LAW 1 second verifier)

GROUND (R-175): $B = /tmp/claude-0/s/288750596897/scratchpad/build. T = $B/wt/PB = #738's head f197e16 (detached) + lane P's
BUILD (P-B.patch, 16 files, UNCOMMITTED — the lead commits). Pristine twin: $B/wt/T0 (35bb85e; same code minus f197e16's
type annotation — use it for RED-on-base runs, after copying the two new test modules in; never edit T0 itself, copy it).
IMPORT TRAP: the machine's editable install points at /home/user/b738/src (NOT T). Every pytest / python run sets
`PYTHONPATH=T/src:T/tests` (or the copy's) and you print `schedule_forensics.__file__` once to prove it.
Browser: playwright 1.63.0 python, chromium 158.0.8127.88 via `tests/web/browser_chrome.py` `chrome_kwargs()`; full Chromium for
a REAL dialog: /opt/pw-browsers/chromium-1243/chrome-linux64/chrome. Python 3.10: `uv python find 3.10`.
Harness (P-A2 / P-F2, scratch): $B/lanep/dlg2/ (`run_red.py` real dialog; `p-f2/run_ls3.py`, `p-f2/pdfm3.py`) — the .py copies sit
beside the committed .py.txt. P-V1's scratch (mutant maker, hostilehide.py, nojsunc.py) is GONE (old container): rebuild what you need.
RULES: QC-1 / QC-2 / QC-3 (CLAUDE.md). Times from `date -u` only. Every heredoc QUOTED. No tool call longer than ~4.5 min: long
suites run in the background with output on disk, polled. Never measure a tree you (or anyone) is editing: mutants in COPIES
(`cp -r T $B/scratch/<you>/m<name>` without .git, or rsync of src/tests/tools/lodestar/pyproject.toml/.githooks).
Do NOT rebuild lodestar/LODESTAR.pyz in T (the lead does at carry-in; the 4 lockstep reds of test_lodestar_pyz are "REBUILD
NEEDED"); build it in a COPY when you need the archive. Commit nothing; push nothing.
READ: this brief; lanes/P-BUILD.md; LEAD-RULINGS-A184.md R-168 … R-174 and session19's LEAD-RULINGS-A185.md (in /home/user/b738/docs/
STATE/lodestar-2.4-build/wip/notes/session19/); lanep/DESIGN-P-v3.md WHOLE; notes/P-B-RETURN.md.

## STEP 1 — P-FIX1, the FIXER (Sonnet 5.5, ADR-0564 anti-weakening). Notes $B/notes/P-FIX1.md; RETURN $B/notes/P-FIX1-RETURN.md
Read also notes/P-V1.md WHOLE and notes/P-V1-RETURN.md (the findings you fix). Fix EXACTLY these (R-173), nothing else:
- TEETH-1 (LAW 1, R-70's class): the guard's FORCE copies in lodestar_studio.css's guard block (the plain, the id-boosted and the
  @layer copies of the non-Chromium "show the guard" rules) have NO witness under a HOSTILE page print rule. Port POLARIS's R-70
  witnesses — tests/web/test_print_guard_non_chromium_browser.py's `test_a_page_print_rule_cannot_hide_the_bars_or_the_notice`
  and its force twins (read that file whole; reuse its four HOSTILE hide shapes, e.g. "out-ranks-the-guard",
  "classes-out-rank-the-force") — into tests/lodestar/test_lodestar_print_guard_browser.py for LODESTAR's guard (a guarded,
  non-Chromium deck: the sheet must read the marking + the notice under each hostile shape). FIRST make the mutants in COPIES and
  show each SURVIVES the current 59 tests (red-before-green on the mutant): vForceLayer (the @layer copy removed), vForceId (the
  id-boosted copy removed), vForcePlain (the plain copy removed). THEN add the witnesses and show vForceLayer and vForceId each
  RED BY NAME; vForcePlain red by name OR shown EQUIVALENT with the printed reason (P-V1 measured it equivalent to T without @layer).
- TEETH-2 (the safe direction): W7 (scripting off) runs CUI only, so `frame()` passing `print_guard(False)` always (vFrameAlwaysCui)
  survives — an UNCLASSIFIED session with scripting off then prints the guard sheet marked CUI. Add a W7 Unclassified case (deck
  AND launch page): the guard sheet reads the Unclassified marking. vFrameAlwaysCui (and vLaunchAlwaysCui, if it survives) RED BY NAME.
- CI-1 (the LEAD's allowed edit outside lane P's files): .github/workflows/ci.yml — the `browser` job gains the `test` job's JDK
  permission step, the SAME words (copy the step: name, run line `sudo chmod -R go-w /usr/lib/jvm`, its comment), placed before
  the browser job's test step. Then run, one file per run, EVERY test that reads ci.yml (grep tests/ for "ci.yml") — all green.
- TEXT-1: lodestar/README.md "Printing clears any text you have selected on the page" — a slide-title box's selection SURVIVES the
  print (P-V1 D8: after.sel 12); the box is still not offered. Make the sentence TRUE (the operator's words: say in your notes
  "OPERATOR'S WORDS TO CHANGE"). Grep tests/ for any pin on that sentence and keep it consistent (a pin you must move: BY NAME,
  old line kept in a comment, R-173 named as the reason).
- TEXT-2: src/schedule_forensics/web/lodestar_launch.py module docstring "…loads nothing of Polaris²'s here" — now false (it loads
  /static/printguard.js). Make it true. (It ships in the archive: REBUILD NEEDED at carry-in.)
- TEXT-3: tests/lodestar/test_lodestar_server.py comment near :463 ("loads its OWN files and none of Polaris²'s") and
  tests/lodestar/test_lodestar_launch.py module docstring near :11 ("loads NONE of Polaris²'s files"): make them true.
ANTI-WEAKENING (ADR-0564): NO existing assert is deleted or changed (only the TEXT pins named above, by name, with a lead note).
New tests only ADD. Re-run v3 §7's mutants (m7in, mInk, mInkZone, mPG, mHide, mVis, mEmpty, mMark, mGuardInk, mSel, mSelAsync,
mIdHide, mLayerHide) in copies after your change: each still RED BY NAME. STOP RULE: if a fix would change BEHAVIOUR (any src
line other than TEXT-2's docstring, or any CSS / JS), do not make it: return status STOP, name the change, and the lead rules.
GATE: ruff check . / ruff format --check . / mypy src/ / bandit -q -r src (exit code) on T; the two new lane P modules; every test
file naming a thing you changed (one file per run); test_print_marking_ci_wiring.py; tools/browser_modules.py's census if it reads ci.yml.

## STEP 2 — P-RV1, the RE-VERIFIER (Opus high). Notes $B/notes/P-RV1.md; RETURN $B/notes/P-RV1-RETURN.md. Edits nothing tracked.
(1) `git -C T diff f197e16` read WHOLE: P-FIX1's changes are only the files above, only those fixes; the 16 build files otherwise
as P-B.patch left them (compare against `git apply` of $B/wip/P-B.patch on a clean copy of f197e16). (2) Every new witness RED on
the build-without-the-fix (P-B.patch only) where it should be (the force mutants) and GREEN on T. (3) Re-run the stage's LAW 1 and
marking guards against the verifier's mutants, in copies: vForceLayer, vForceId, vForcePlain, vFrameAlwaysCui, vLaunchAlwaysCui,
and v3 §7's set — each RED BY NAME or proved equivalent; a survivor REOPENS the stage (a PRODUCT-class finding). (4) Anti-weakening:
no existing assert deleted or changed beyond the named TEXT pins (read every hunk under tests/). (5) ci.yml: the new step is the
test job's words exactly; every ci.yml-reading test green. (6) TEXT-1..3 true against what the build does (re-measure TEXT-1 in a
browser: a title-box selection before print, after print). Findings PRODUCT / TEETH / TEXT / NOTE, each with reproducer + printed
line. lead_ruling_needed = one-line list of PRODUCT/TEETH ids, else empty.

## STEP 3 — P-V2, the SECOND VERIFIER (FABLE, effort high: ADR-0564 met for a LAW 1 stage). Notes $B/notes/P-V2.md; RETURN
$B/notes/P-V2-RETURN.md. Edits nothing tracked. BLIND: do NOT read notes/P-V1*.md, P-RV1*.md or P-FIX1*.md until your own campaign
(1)-(6) is written down; then read them and say where you agree / differ. Verify lane P (T = P-B + P-FIX1) against DESIGN-P-v3,
R-168 … R-176, lanes/P-BUILD.md STEP 2's list (1)-(7) and THIS step: (1) the diff vs f197e16 WHOLE — only owned files + ci.yml's
one step; (2) witnesses W1-W12 + the new R-70 / W7-Unclassified witnesses RED on base (T0 copy with the modules copied in, or
P-B-only) and GREEN on T; (3) YOUR OWN mutant hunt on the LAW 1 guard and the sheet rule — every rule, listener, constant and
server door lane P added: what can be dropped or flipped with no test going red? (in copies; each survivor examined: equivalent
with a printed reason, or a finding); (4) the BUILT archive (build in a COPY: `python tools/lodestar/build_lodestar.py`), served
under `python3.10 -I`, the REAL dialog battery D1-D8 (prove the harness red first with run_red.py; re-run a timeout ALONE once;
never read a "Print preview failed." run) — D7 select-all on K = 1 and K = 3, D8 the selection rows (the scripting-off partial row
must still be ONE blank UNMARKED sheet = the disclosed limit; marked = a change to report); add an UNCLASSIFIED session row and a
hostile-hide row; (5) anti-weakening read of all pins moved by P-B and P-FIX1; (6) the gate on T + test_lodestar_py310.py on the
copy's archive + test_lodestar_pyz.py on the copy (36 expected). Each finding PRODUCT / TEETH / TEXT / NOTE with reproducer and
printed line. lead_ruling_needed = one-line list of PRODUCT/TEETH ids, else empty.

## LOOP 2 (R-181) — P-FIX2 (Sonnet 5.5, anti-weakening) -> P-RV2 (Opus high) -> P-V2 (STEP 3 above, Fable)
Read notes/P-RV1.md and P-RV1-RETURN.md WHOLE (P-RV1's probe: $B/scratch/P-RV1/probe_pos.py; its mutator under $B/scratch/P-RV1/).
- P-FIX2 fixes EXACTLY: TEETH-A — add HOSTILE POSITIONING shapes to tests/lodestar/test_lodestar_print_guard_browser.py beside the
  four display shapes: `body>*{position:absolute!important;top:-300in!important}`, its position:fixed twin, and the body-class
  (0,2,1) version P-RV1 used — on deck / one / launch, with and without @layer as the display shapes are. First show vForcePlain and
  vPos SURVIVE the current 65 (in copies), then add the witnesses, then each RED BY NAME (behaviour reds, not "anchor moved").
  TEXT-A — the HOSTILE comment's specificity: `body>*` is (0,0,1), not (0,0,2) (POLARIS's comment says (0,0,1)).
  NOTE-B is NOT built (a named limit: a page rule at higher specificity than (0,2,2) forcing visibility:hidden blanks the guard on
  T, as on POLARIS — the ADR discloses it). Same rules as STEP 1: tests only, no src / CSS / JS line; re-run v3 §7's 13 mutants +
  vForceLayer / vForceId / vFrameAlwaysCui / vLaunchAlwaysCui: all still RED BY NAME. Notes $B/notes/P-FIX2.md, RETURN P-FIX2-RETURN.md.
- P-RV2 (Opus high) re-verifies loop 2 as STEP 2 does for loop 1 (the diff since P-FIX1's tree; every LAW 1 mutant incl. vForcePlain
  and vPos red by name; anti-weakening; the comment true). Notes $B/notes/P-RV2.md, RETURN P-RV2-RETURN.md.
- P-V2 (Fable) then runs STEP 3 on the tree after loop 2, blind to P-V1 / P-RV1 / P-RV2 / P-FIX1 / P-FIX2 notes until its own
  campaign is written. NOTE-B is a known limit: P-V2 may re-measure it but reports it as a NOTE unless it finds it reachable.

## LOOP 3 (R-182) — P-FIX3 (OPUS high: a CSS behaviour change in a LAW 1 guard) -> P-RV3 (Opus high) -> P-V2 (STEP 3, Fable)
Read notes/P-RV2.md + P-RV2-RETURN.md WHOLE (probe $B/scratch/P-RV2/probe_more.py; mutator mut2.py) and P-FIX2-RETURN.md.
- P-FIX3 builds PRODUCT-1: a DESCENDANT page print rule at (0,0,1) — `body *{display:none!important}` and
  `body *{position:absolute!important;top:-300in!important}` — blanks LODESTAR's guard on T (the force copies hold the guard ELEMENT;
  its CHILDREN — the two `.ls-mark-bar.ls-guard-mark` bars, `p.ls-guard-notice`, `p.ls-guard-empty` — have only visibility forced).
  Remedy in lane P's own `lodestar_studio.css` guard block: force the guard's children too (display AND position), in the same
  three copies as the element's force (plain, id-boosted, @layer) so the R-70 shapes hold at every specificity the element holds —
  WITHOUT breaking the `.ls-guard-empty` toggle (shown only on a page with nothing to print; hidden otherwise): the forced show of
  `.ls-guard-empty` must keep its condition. FIRST: the witnesses — add `body *` display and position HOSTILE shapes (deck / one /
  launch, with and without @layer, and the empty-page case where `.ls-guard-empty` must show and the non-empty case where it must
  NOT) — seen RED on T (P-RV2 measured blank sheets), then the CSS, then GREEN. Mutants in copies, each RED BY NAME: each new
  child-force copy removed alone; the `.ls-guard-empty` condition dropped (it must then show on a deck page — red); all earlier
  LAW 1 mutants (v3 §7's 13, vForceLayer, vForceId, vForcePlain, vPos, vFrameAlwaysCui, vLaunchAlwaysCui) still red by name.
  The colour census / token rule (DESIGN-SYSTEM) still green; W1-W12 green; the real dialog: D2 rows (non-Chromium guard sheet,
  empty page, flip) on the archive built in a COPY, prove the harness red first. TEXT-1: the POSITIONING comment's limit re-worded
  to what is TRUE after the fix (name exactly which shapes are held and which are not — e.g. a rule above the force's specificity).
  Keep P-FIX2's reworded twin docstring (P-RV2 NOTE-2: true). Notes $B/notes/P-FIX3.md, RETURN P-FIX3-RETURN.md. STOP if the fix
  needs any file other than lodestar_studio.css + the guard test module (+ the sheets module if a pin there must move: by name).
- P-RV3 (Opus high): re-verify loop 3 (the diff since P-FIX2's tree read whole; every witness red on the pre-fix tree, green after;
  every mutant red by name with YOUR OWN mutator; try to break the empty toggle and the Chromium path (the K-sheet deck must be
  unchanged: W1-W5 + a D1 row in the real dialog); hunt one more hostile shape of the same class). RETURN P-RV3-RETURN.md.
- P-V2 (Fable) then runs STEP 3 on the final tree, blind until its own campaign is written.
- NOT this lane: P-RV2's NOTE-1 (POLARIS's guard has NO position force — `body>*{position:absolute!important;top:-300in}` blanks
  /help and /launch's guard sheet). POLARIS is paused: the lead records it for the POLARIS backlog (R-182).
