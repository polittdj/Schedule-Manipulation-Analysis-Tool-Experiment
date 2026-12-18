# PRT-V — RETURN (first verifier of R-199, a LAW 1 src change; Fable; LODESTAR 2.5, lead A186, session 20)

**Verdict: 0 PRODUCT. The rule "every sheet marked, or ONE sheet that says so" holds on T in every state and by
every door I could build, in the headless browser AND in the real print pipeline. 8 TEETH (9 mutants that survive
PRT-B's W15 and are red by name in my witnesses), 3 TEXT, 8 NOTES. No lead ruling is needed before the next step.**

T = `/tmp/claude-0/s/633146967856/scratchpad/build/wt/PRT`. Nothing committed, nothing pushed, `/home/user/b738`
only read (`git archive` for my copies), LODESTAR.pyz in T not rebuilt. Every run printed its module path
(`…/wt/PRT/src/…`, or the copy's). Chromium 158.0.8127.88: the headless shell, and the FULL Chrome headed under
Xvfb for the real pipeline. My campaign was written before I read PRT-B's return:
`/tmp/claude-0/s/633146967856/scratchpad/build/notes/PRT-V.md`. Scripts:
`/tmp/claude-0/s/633146967856/scratchpad/build/runs/PRT-V/s/`; logs, JSON and PDFs:
`/tmp/claude-0/s/633146967856/scratchpad/build/runs/PRT-V/out/`.

## (1) Scope — every hunk belongs to the ruling

- `git diff 96097ce` in T is byte-identical (`cmp`) to `patches/PRT-on-96097ce.patch`; 5 files, nothing untracked.
- `lodestar_studio.js` (+36 / -10): `unloaded()`, `NOT_LOADED`, the not-loaded branch of `printPages()`,
  `noPrintPages()` removing it (ruling 1); `askPages()` with the bounded retry, `!r.ok` a failure, `printSlide`
  asking on a press (ruling 2). `lodestar_studio.css` (+10): five rules, all inside `@media print`, all keyed on
  `html.sf-print-marks body.ls-app.ls-unloaded` (ruling 1). No `.py` in `src`, no server, no export.
- `ci.yml` and `MIN_PASSED`: 411 -> 456. Tests: +240 lines (W15, 11 tests). Nothing else moved.

## (2) LAW 1 — every state x every door

My instruments, not PRT-B's: the SERVER holds, drops or refuses `/api/state` (PRT-B used `page.route`); each PDF is
read twice (pdftotext, and a raster of the strips' own colour). RED first: on a pristine copy of 96097ce the same
matrix gave 72 faults of 82 PDFs — "SLIDE 1 of 3" alone in the slow / lost / dialog / healed rows, one ask ever.

| Route | PDFs | Faults |
|---|---|---|
| Headless matrix: {slow, lost, lost then healed by the retry, lost then healed by the button, answer during the dialog, second print, held} x {browser print = `page.pdf` alone, Print button, `window.print()`} x {Timeline, Compare} x {CUI, Unclassified} x {Letter, A4} x {background on, off} x 4 views | 656 | 0 |
| REAL pipeline (full Chrome headed, `--kiosk-printing`, Save as PDF): real `window.print()` and the real Print button, the same states, 16 combinations | 176 | 0 |
| REAL Ctrl+P (pressed through the X server, a trusted `beforeprint`): slow x2, answer released into the open dialog, second print, lost, healed | 12 | 0 |
| No Chromium brand, Chromium 130, scripting off: slow / lost / held, both decks, both markings | 96 | 0 — always the guard's existing notice sheet |

- Every unheld print is ONE sheet whose whole text is the marking, the fixed sentence, the marking. Every held
  print is K sheets, "slide 1 of K" … "slide K of K", two strips each. No print was slide 1 alone.
- **The answer landing while the dialog is open (PRT-B's UNVERIFIED), measured:** with Ctrl+P the page keeps
  running (17-73 timer ticks while the dialog was open); the answer landed (3 slides held at `afterprint`, the
  class still on the body) and the PDF was the not-loaded sheet; the next print was the 3 sheets. With
  `window.print()` the page is frozen (0 ticks), so the answer lands after.
- The button, answer slow: nothing printed in 3 s (real pipeline), one ask, then the K sheets.
- Ink on a 150-dpi raster, 4 views x background on / off: the sentence 18.48 : 1, the strips 10.37 (CUI) and
  5.48 (Unclassified).
- Overlays up while unheld (palette, full screen, tour, DATA + history): still the one sheet.
- R-70's class: the not-loaded sheet survives every hostile rule the nothing-to-print sheet survives
  (`body *` and `body>*`, display / position / visibility).

## (3) Once held, the print is what it was

Pristine copy against T, each in its own process: **75 of 75 PDFs byte-identical** once the two dates and the
trailer ID are blanked; rasters 75 of 75; word boxes 60 of 60. Fixtures: the 130-row Timeline and Compare decks in
all 4 views, both markings; the one-slide page; the committed `.mpp` twin (deck of 2, real upload door); a
1,000-row Compare (17 slides, `/api/state` 525-666 ms) and a 1,000-row Timeline; Letter and A4, background on and
off, the browser's print and the button's. The empty studio and the launch page print the same bytes too. The DOM
before, during and after a held print is the same in both trees on the 70 list rows (the twin's DOM already
differs between two uploads before any print; its PDFs are equal).

## (4) The screen

Pixel-identical to the pristine tree in every state tried (unheld, dialog open, after, held, the button after a
lost answer: 24 of 24 on the re-run). The guard is `display:none`, 0 x 0, in every sample while
`body.ls-unloaded` was set; a control was clicked with the class on. After a not-loaded print the document's
`outerHTML` is byte-identical to before; during it the only additions are the body class and the one `<p>`.

## (5) The retry

| Server | Asks in 30 s | Then |
|---|---|---|
| drops the connection / HTTP 500 / broken JSON | 4, at 0, 1.03, 3.03, 6.03 s | a press of Print: 1 more |
| GONE (socket closed; also the real program killed) | 4 requests, `ERR_CONNECTION_REFUSED` | back on the same port: a press of Print loads the deck, no reload |
| never answers | 1 | the browser's print is the not-loaded sheet; the button waits (as on 96097ce) |
| healed 4 s after boot | — | the 6 s ask loads the deck: held at 6.05 s, pager up, no reload |

Print pressed 10 times in a row with the answer lost: 10 asks, 10 not-loaded prints, nothing after.

## (6) Mutants

46 mutants of every new branch (42 mine + PRT-B's 4 that differ from mine), each run against PRT-B's 11 W15 tests
in a copy AND against my own witnesses. Full table: `runs/PRT-V/out/mutant-table.md`.

- **RED by name in W15, by a behavioural assert: 29 of my 42.** PRT-B's eight are all red again, with PRT-B's
  counts (four re-run as their own, four identical to mine): see the table at the end.
- **Equivalent, with the reason (3 + 1):**
  - `J9` no `return` after the build: the fall-through writes a source line into the zone, which is inside the
    hidden `.ls-root`; same bytes in 10 states, nothing left on the page.
  - `J17` retry without `unloaded()`: `askPages()` itself returns at once when the deck is held.
  - `C2b` the guard's own `visibility`: the guard box paints nothing; its children are forced by the next rule.
  - `J3b` the `bars.length === 2` check dropped: the shell renders the guard with two bars on every studio page.
    (W15 shows it "red", but only because its oracle's anchor moved — not a behavioural kill.)
- **Survive W15, red by name in mine: 9 (in 8 findings) — the TEETH findings below.**

## (7) The gate

- The four print-marking modules on T: **456 passed, 0 skipped** (645 s). `--co`: 97 + 133 + 38 + 188 = 456 on T,
  97 + 133 + 27 + 188 = 445 on 96097ce. ci.yml's floor and `MIN_PASSED` both say 456.
- The two LODESTAR modules that watch a deck boot (`test_lodestar_deck_browser`, `test_lodestar_page_space_browser`)
  on T: 89 passed. I did not re-run PRT-B's other suites (554 browser, 2,832 non-browser).
- The wiring guard: 11 passed. In a copy: ci.yml's floor at 455 and at the old 411, and `MIN_PASSED` at 457, are
  each red by name ("one test fewer passed the job").
- Statics on T: `ruff check .` clean, `ruff format --check .` 2627 files, mypy 2.5.0 strict 195 files clean,
  bandit rc 0, `node --check` on all 70 static scripts.
- Anti-weakening: 0 asserts removed or changed in the diff. ONE pin moved, by name, upward:
  `MIN_PASSED = 411` -> 456, the old line kept as a comment. **Lead note required for it.**

## (8) The archive, in a copy

Rebuilt in `mut/PRT-V/A`: 2,016,592 B, 60 members, sha256 `4769c6e0…a530` (PRT-B's figure). `test_lodestar_pyz` +
`test_lodestar_py310`: 59 passed. Run as a program with `-I` on Python 3.13.18 and on 3.10.20, a deck loaded
through the upload doors: 13 of 13 rows each as on T — held, slow, lost, healed, both pages, both markings; the
program killed for real: 4 requests in 30 s, the not-loaded sheet. In T the two REBUILD NEEDED reds are the
expected ones.

## Findings

### PRODUCT — none

### TEETH — 9 mutants (8 findings) survive PRT-B's W15 and are red by name in my witnesses (`runs/PRT-V/s/mywit.py`)

None is a defect on T: each is a branch of the new code that PRT-B's W15 would not notice breaking (the wider
runs I made are in the last column). A tests-only fix (Sonnet, under the anti-weakening check) can close all of
them.

| # | Mutant | What it breaks | My witness, red by name |
|---|---|---|---|
| T1 | `J1d` the print branch taken only for K >= 3 (and `J1a`, the same bound inside `unloaded()`) | a deck of TWO slides, unheld, prints slide 1 of 2 alone — R-199's own defect, back for K = 2 (the committed twin is K = 2) | "W-K2 a deck of TWO, unheld, prints the not-loaded sheet": `SLIDE1/2` alone. Every W15 fixture is K = 3. `J1d`: W15's 9 behavioural tests pass (2 are red only through the oracle's text anchor on that line). `J1a` also stops a K = 2 deck loading at all, and for that dies outside the print-marking job: 3 tests, each a 30 s timeout (`test_lodestar_deck_browser` `[s120]`, `test_lodestar_page_space_browser` `[compare-dense]`, `[timeline-dense]`) |
| T2 | `J4` the sentence without `.ls-guard-empty` | a browser with no Chromium brand, deck unheld, prints the notice AND the not-loaded sentence | "W-GM no brand, unheld: the guard's notice sheet alone". The two LODESTAR print modules whole: 226 passed |
| T3 | `C6` the five rules without `html.sf-print-marks` | the same sheet with two sentences | the same witness |
| T4 | `C2c` the guard's `position:static` dropped | under `body *{position:absolute;top:-300in}` the not-loaded sheet is BLANK and UNMARKED | "W-HOST body*position" and "body>*position": 0 markings |
| T5 | `C5d` the children's `position:static` dropped | the same blank unmarked sheet | "W-HOST body*position". The two LODESTAR print modules whole: 226 passed |
| T6 | `C3b` the children's `visibility` not `!important` | under `body *{visibility:hidden!important}` a blank unmarked sheet | "W-HOST body*visibility" |
| T7 | `J14` the `!r.ok` check dropped | a not-OK answer in the server's own JSON error shape is not asked again | "W-503 a not-OK JSON answer is asked again: 4 asks": 1 ask |
| T8 | `J20b` `askPages()` without `!unloaded()` | every page, one-slide pages too, asks `/api/state` at boot, and every press of Print on a held deck makes a request and waits for it | "W-QUIET a held deck's Print makes no request", "a one-slide page never asks". `test_lodestar_deck_browser` + `test_lodestar_page_space_browser`: 89 passed |

T4-T6 are mutants of the LAW 1 force itself. W15 holds that force for `display` only (its 11th test); the guard
module holds `position` and `visibility` for the notice and nothing-to-print sheets, whose rules are other rules.
They are unreachable on real inputs today: in the three stylesheets LODESTAR serves, the only `!important`
`position` and `visibility` declarations are the guard's own forces, and there is no `top:…!important` (grep, T).
That is ADR-0564's ground for dismissing a guard survivor; closing them in the tests-only fix costs three rows in
W15's 11th test.

Two smaller ones, not counted above:
- The spacing of the retries is held only indirectly: `J18` (no delay) is red in W15 because the deck "never
  arrived", not because a spacing is asserted.
- W15's lost-answer witness must heal its route before the last timed ask. With the button pressed the asks came
  at 0, 0.4, 1.0, 2.4 and 4.0 s; the witness healed at 1.1-1.4 s on this box under load. Wide, not unlimited.

### TEXT

1. **The sentences a user reads do not know the new sheet (R-97).** `lodestar/README.md`'s Print bullet (:118-129)
   and the rail's Print sentence (`lodestar_studio.py` :2133) say Print makes a sheet for each slide, or one
   sheet in another browser. Neither says a print made before the deck's slides have loaded is one sheet that
   says so. ADR-0569's draft needs R-199 in its Decision, its "Default words" (`NOT_LOADED`, a JS constant), its
   count (411 -> 456) and its UNVERIFIED list.
2. **ADR-0569's disclosed limit 4 gains a member.** The not-loaded sheet is TWO sheets on A5 at 200 % and on A6
   from 140 % (the notice sheet: A6 from 140 % only; the nothing-to-print sheet: A6 from 150 %). Each of the two
   carries ONE strip; at A6 200 % the sentence itself is split. No deck text is on either.
3. **`lodestar_studio.js`'s comment "BOOT_RETRIES times, a second later each time"** reads as one second after
   each failure. Measured: 1 s, 2 s, then 3 s after each failure (asks at 0, 1, 3, 6 s), and a press of Print in
   that window moves the cadence (0, 0.4, 1.0, 2.4, 4.0 s).

### NOTES

1. **After the three retries only the page's Print button asks again** (PRT-B said so; measured): answer healed
   after the retries were spent, three of the browser's own prints (`page.pdf`) over 9 s were all the not-loaded
   sheet, 0 asks; the
   button then loaded the deck with 1 ask. In that state "Wait a moment" on the sheet does not help; "reload the
   page" does. The ruling's words "(…and again when the user presses Print)" are met as PRT-B read them.
2. **A page whose session changed under it** (its list replaced from another window before the answer landed)
   now prints the not-loaded sheet for as long as it stays open: the answer's `continued` differs, nothing is
   held, nothing is retried (1 ask per press of Print). Before, it printed the stale slide 1. Reload fixes it.
3. **An answer that never comes** leaves the Print button waiting without limit. Unchanged from 96097ce
   (measured on both).
4. **The floor lagged.** 96097ce held 445 tests against a floor of 411; "raise the floor with the modules" was not
   done by the changes that added 34. It is right now (456 = 456).
5. **PRT-B's restated witness (a)** — the button prints NOTHING while the answer is slow, then the K sheets — is
   what T did before and what the real pipeline does. I agree it is inside the ruling; the lead should say so.
6. **My own instrument errors, corrected before any number above:** I typed the Unclassified marking wrongly
   (92 false faults; it is "Unclassified • no CUI controls asserted"); my first word-box hash carried the PDF's
   date; one screen mismatch was a page change about 6 s after load that both trees show.
7. PRT-B's return says the two product files are "+56 / -10"; `git diff --numstat` says +46 / -10 (JS +36 / -10,
   CSS +10). Its other figures that I re-measured hold (456, 445, the archive's size and sha256, its mutants' counts).
8. Chrome's own background calls to `www.google.com` (the full Chrome, not the page) were refused by this
   machine's proxy during the real-pipeline runs, as lane P's verifiers saw. LODESTAR's page made none.

## UNVERIFIED

- A hand-driven print dialog in which a setting is changed after the answer lands (the preview drawn again). The
  kiosk route accepts the dialog by itself. The sheet is keyed on a class that stays until `afterprint`.
- Chrome and Edge stable, CI's Chrome 160, real Firefox and Safari, a real printer.
- T1-T8 against the WHOLE suite: I ran four survivors against the modules named in the table only; `C6`, `C2c`,
  `C3b`, `J14` and `J1d` ran against W15 and my witnesses alone.

## PRT-B's mutants, re-run

| PRT-B's mutant | PRT-B | Mine |
|---|---|---|
| m1 the not-loaded state prints slide 1 | 9 failed | 9 failed (7 behavioural, 2 through the oracle's anchor) |
| m2 the sheet without its marking | 7 failed | 7 failed: "… strips read the marking, not 2" |
| m2b the bars' display force dropped (= my `C5c`) | 1 failed | 1 failed: the descendant witness |
| m3 no retry | 4 failed | 4 failed: "the deck never arrived after the answer healed (2 asks)", "1 asks, not the boot ask and three retries" |
| m3b Print does not ask again (= my `J12`) | 2 failed | 2 failed: "Print made 0 asks, not one" |
| m4 the not-loaded sheet while held (= my `J2`) | 10 failed | 10 failed |
| m5 the words missing | 7 failed | 7 failed |
| m6 unbounded retry (= my `J16a`) | 2 failed | 2 failed: "5 asks, not the boot ask and three retries" |

All eight are also red in my own witnesses, except m3b, which is a button path my witnesses do not press.

One thing about W15 (c): its oracle patches the line `if (unloaded() && bars.length === 2) {` by text, so ANY
edit of that line turns its two tests red with "the mutation's anchor moved". That is a change detector, not a
behaviour check; I did not count it as a kill (`J1d`, `J3b`).
