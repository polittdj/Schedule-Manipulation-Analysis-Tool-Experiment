# PRT-B — RETURN (builder, R-199; LODESTAR 2.5, lead A186, session 20)

Tree T = /tmp/claude-0/s/633146967856/scratchpad/build/wt/PRT (96097ce). Nothing committed or pushed.
/home/user/b738 was not touched: the patch was made with a private index AND a private object dir.
Every run printed `.../wt/PRT/src/schedule_forensics/__init__.py` (the mutant runs printed the copy's).
Chromium 158.0.8127.88, headless shell. Working notes: /tmp/claude-0/s/633146967856/scratchpad/build/notes/PRT-B.md.
Runs: /tmp/claude-0/s/633146967856/scratchpad/build/runs/PRT-B/.

## STEP 1 — the defect on pristine T, and the remedy's premises (QC-3)

I reproduced the defect with `page.route` on `/api/state` (probe1.py, step1.txt, PDFs in step1/). In each
case the answer was either held back ("delayed") or aborted ("lost"). The browser print is `page.pdf`
on its own, which fires a trusted `beforeprint`.

| boot answer | path | printed on T |
|---|---|---|
| delayed | browser print | ONE sheet, slide 1 of 3, marked, k3 and pair |
| delayed | Print button | nothing until the answer lands, then 3 marked sheets |
| lost | browser print | ONE sheet, slide 1 of 3 |
| lost | Print button | ONE sheet, slide 1 of 3 |
| lost | 3 s later | the page still holds no slides; nothing asks again |

**Premises.** I tested a prototype (runs/PRT-B/build_edit.py, applied to copies) by serving it IN
MEMORY over pristine T (probe2.py, step1-premises.txt). All 54 checks passed:

- **P1 — the guard's sheet, from a trusted `beforeprint`, while no slides are held:** survived.
  Tested on k3 and pair, CUI and Unclassified, all 4 views, Letter and A4, background graphics off:
  32 of 32. Each print was ONE sheet reading exactly marking + words + marking, with 2 strips and
  every line at least 4.5 : 1.
- **P4 — a browser with no Chromium brand:** survived. It still prints the guard's notice sheet,
  unchanged.
- **P2 — a slow answer:** survived. There is exactly one ask while the answer is out, so the retry
  changes nothing. The button waits, then prints K sheets. Nothing asks after a success.
- **P3 — a lost answer:** survived. The retry is bounded, both print paths give the not-loaded
  sheet, and once the route is healed the deck loads.
- **P5 — slides held:** survived. Every sheet has the same words and strips as pristine.

**One premise FELL as worded: witness (a)'s "a BUTTON print during the delay prints ONE sheet".**
On T the button already waits for the boot answer and then prints the K sheets. Ruling (1) is a
condition on the state at the moment of printing, and (3) / "nothing else changes" keep that wait.
I therefore restated (a): during the delay the button prints NOTHING, and once the answer is in it
prints K sheets. The not-loaded sheet from the button is witnessed where it can actually happen,
when the answer is lost (b). I judged this not to be a STOP, because the ruling's own words hold as
written. The lead should confirm.

## The build (2 product files, +56 / -10)

**`lodestar_studio.js`**
- `unloaded()` is true when `S.continued` has 2+ entries and `S.pages` is null.
- `NOT_LOADED` holds the ruling's default words verbatim. They are the operator's to change.
- In that state `printPages()` builds `<p class="ls-guard-empty ls-guard-unloaded">` before the
  guard's second bar, sets `body.ls-unloaded`, and builds no deck. If the guard and its 2 bars are
  not there, the old path runs instead.
- `noPrintPages()` removes both.
- The one-shot boot fetch becomes `askPages()`:
  - `!r.ok` now counts as a failure.
  - A FAILED ask is asked again after 1 s, 2 s and 3 s (3 retries).
  - It returns the ask already in flight, so a slow answer is never asked twice.
- `printSlide` waits on `askPages()`, so a press of Print asks once more when the deck is not held
  and no ask is in flight.

**`lodestar_studio.css`**
- 5 rules, keyed on `html.sf-print-marks body.ls-app.ls-unloaded`, all inside `@media print`.
- No existing guard line or test anchor moves.
- The paragraph is an `.ls-guard-empty`, so the guard mode's child force never shows it.

## STEP 2 — the witnesses (section W15 of tests/lodestar/test_lodestar_print_sheets_browser.py, 11 tests)

I wrote the witnesses before the product edit. On T, 10 of them were RED (red-on-T.txt):
- (a), 4 tests: "the sheet reads 'CONTROLLED…LONG LIST…'".
- (b) lost, 2 tests: the same message.
- (b) retries, 2 tests: "1 asks, not the boot ask and three retries".
- (c), 2 tests: red only because its oracle's anchor is missing on T. (c) is a no-change property,
  and its teeth come from m4.

The 11th witness (a descendant print rule cannot unmark the sheet) came after mutant m2b survived.

The witnesses, all green on the built tree:
- **(a)** k3 and pair × CUI and Unclassified, one view each. With the answer delayed, the browser
  print on Letter and A4 is the not-loaded sheet, with ink checked. The button prints nothing until
  the answer lands and then prints K sheets. After the answer lands, the browser print is K sheets.
- **(b)** With the answer lost, the browser print and the button print are both the not-loaded
  sheet. Once healed, the auto-retry loads the deck and K sheets print. A second test checks that
  the retry stops at exactly 4 asks (one boot ask and three retries), with no 5th ask in the next
  4.5 s, and that a press of Print then makes the 5th ask and prints K sheets.
- **(c)** A held deck prints the same words and strips, browser print and harness print, Letter and
  A4, as the same page with the R-199 branch taken out in memory.

**Mutants** (run in a copy, final run in mutants-final.log). All were RED by name:

| mutant | what failed |
|---|---|
| m1 — the not-loaded state prints slide 1 | 9 failed |
| m2 — the sheet without its marking | 7 failed: "0 strips read the marking, not 2" |
| m2b — the bars' display force dropped | 1 failed: the descendant witness |
| m3 — no retry | 4 failed: "the deck never arrived after the answer healed (2 asks)" and "1 asks, not the boot ask and three retries" |
| m3b — Print does not ask again | 2 failed: "Print made 0 asks, not one" |
| m4 — the not-loaded sheet while the slides ARE held | 10 failed |
| m5 — the words missing | 7 failed: "the sheet reads 'CONTROLLED…CUICONTROLLED…CUI'" |
| m6 — unbounded retry | 2 failed: "5 asks, not the boot ask and three retries" |

## STEP 3 — the gate in T

- **Statics:** clean. That is ruff check over the whole tree, ruff format (2627 files), mypy on src
  (195 files), bandit rc 0, and node --check on lodestar_studio.js.
- **The four print-marking modules:** **456 passed, 0 skipped** in 583.66 s:

  | module | tests |
  |---|---|
  | cui (POLARIS) | 97 |
  | POLARIS guard | 133 |
  | LODESTAR sheets | 38 = 27 + 11 |
  | LODESTAR guard | 188 |

  96097ce held 445. **The count rose, so I set ci.yml's floor and `MIN_PASSED` to 456.** I kept 411
  as a by-name re-pin comment (lead note). The wiring test passes (11). With ci.yml left at 411 it
  is RED by name: "one test fewer passed the job".
- **Every other tests/lodestar browser module, plus test_onepager_deck_browser:** 554 passed,
  0 skipped.
- **Non-browser tests/lodestar, tests/guards and two web files:** 2832 passed, 5 skipped (these
  skips were already there), and 2 failed. The 2 failures are the expected REBUILD NEEDED reds in
  test_lodestar_pyz.
- **LODESTAR.pyz rebuilt in a COPY:** 2,016,592 B, 60 members, sha256 4769c6e0…a530.
  test_lodestar_pyz + test_lodestar_py310 on Python 3.10.20: 59 passed.
- **A held deck, byte for byte:** 28 of 28 PDFs are identical to 96097ce's assets served in memory,
  with the PDF date stamps stripped. The comparison can fail: a 1-px change made 7 of 7 differ.
- **Patch:** /tmp/claude-0/s/633146967856/scratchpad/build/patches/PRT-on-96097ce.patch (sha256
  842646ab…6c8b). `git archive 96097ce` plus this patch is identical to T in every tracked file.

## For the lead

- **The words** are a JS constant, `NOT_LOADED` in lodestar_studio.js. ADR-0569's "Default words"
  list, the README's Print bullet, and the 411 → 456 floor in the ADR and HANDOFF need the lead's
  text.
- **The retry runs only on the Print button.** The ruling says "when the user presses Print". The
  browser's Ctrl+P does not ask again; after the 3 retries, "reload the page" is the remedy the
  sheet names.
- **A hung answer (never answered, never failed) still makes the button wait without limit.** That
  is unchanged from T.
- **UNVERIFIED:**
  - The real print dialog (headed Chrome / Edge). The sheet is keyed on a class set at
    `beforeprint`, so an answer landing while the dialog is open cannot change it, but that was not
    run in the dialog.
  - Real Firefox and Safari.
  - CI's Chrome 160.
- **REBUILD NEEDED:** LODESTAR.pyz in T, and the lead's rebuild.sh (wheel / installers).
