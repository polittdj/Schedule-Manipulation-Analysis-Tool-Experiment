# PW-DIAG — RETURN (LODESTAR 2.5 build, lead A186, session 20)

Tree: own worktree `/tmp/claude-0/s/633146967856/scratchpad/build/wt/PW-DIAG` at aba695c (detached).
Nothing committed and nothing pushed. `/home/user/b738` was only read, never changed.
Import path printed once: `.../wt/PW-DIAG/src/schedule_forensics/__init__.py`. Local playwright is 1.63.0
with chromium 158.0.8127.88 (headless shell). CI had playwright 1.66.0 and Chrome for Testing
160.0.8195.19 (`chromium-1259/chrome-linux64/chrome`). CI's log shows no warning that bears on this. It
installed only the fonts that `--with-deps` adds, and no step was slow apart from the suite itself
(445 tests, 6m04s).

## MECHANISM (PROVEN, reproduced with the exact CI signature)

1. A deck page (`/onepager`, `/onepager-compare`) is served WITHOUT `pages` (its weight bound). At boot
   `lodestar_studio.js:1070-1078` asks `/api/state?page=…` for the slides once, asynchronously, and
   sets `window.LSStudio` (line 1079) synchronously, BEFORE that answer lands.
2. `open_page` waits only for `!!window.LSStudio`. The E-12-F3 witness (`landscape_faults`) then prints
   straight away. Unlike its siblings, it has no `wait_for_selector("#lsPager")`.
3. `beforeprint` → `printPages()` (line 742) is synchronous. With `S.pages` still null, `pages()` is
   null, so it builds NO deck sheets and the print is the one-slide `.ls-print-zone`: ONE sheet.
4. On CI the answer landed between the Letter print and the A4 print, so only Letter was short.

Why [pair] and not [k3]: Compare's `/api/state` costs about 10x as much as Timeline's. Warm, measured
locally: compare 52-72 ms against timeline 7 ms. The cold first call was 572 ms against 403 ms. So the
race window is far wider on [pair].

Why the lead's refutation fell wrongly: CPU throttling slows the RENDERER, not the in-process Python
server that answers `/api/state`. Throttling therefore delays the moment `LSStudio` appears while the
answer stays as fast, and that makes the race LESS likely. The hypothesis "printed before the deck's
slides were held" was RIGHT. The experiment could not refute it.

Reproduction: a browser-side delay on the `/api/state` response (an init script that wraps `fetch`).
Pristine witness [pair] under each delay:
- delay 150 ms → `['Letter: prints 1 sheets, not 3']`. A4 has no fault, which is CI's EXACT signature.
- delay 300 / 500 / 1500 ms → Letter AND A4 each print 1 sheet.
- delay 0 → green, which matches what was seen locally.
- [k3] is red too at 1500 ms. [one] stays green (it has no deck).

## WHAT THE ONE SHEET IS (read off the printed PDF)

It is MARKED: two strips, and each reads "CONTROLLED UNCLASSIFIED INFORMATION • CUI". It carries ONE
source line, the page's own line. It is NOT the print guard's sheet. It is SLIDE 1 of the deck, and its
header reads "SLIDE 1 OF 3". Slides 2 and 3 are missing. So it is not an LAW 1 marking defect. It is a
SHORT print: marked, and saying "1 of 3" on the paper, but with no warning.

## A REAL USER (probe2, the pair deck)

- **Boot answer delayed, then Ctrl+P / the browser menu (the `beforeprint` path):** 0 deck sheets are
  built, so the user gets one zone sheet, slide 1 of 3.
- **Boot answer delayed, then the page's own Print button:** it waits on `bootPages`, so all 3 sheets
  print, which is correct.
- **Boot answer FAILED (route aborted):** the pager never appears. Ctrl+P AND the Print button both
  print ONE sheet (slide 1 of 3), for as long as the page stays open. The `.catch` swallows the failure
  ("the pager waits for the next answer"), and nothing asks again.

So in Chromium / Edge a user who presses Ctrl+P within the first tens of ms after the page loads (more
time on a heavy schedule or a slow machine) gets a short print. After a failed boot fetch, every print
is short.

UNVERIFIED:
- Real Firefox / Edge / headed Chrome. There is no Firefox here.
- That non-Chromium browsers get the guard's sheet whatever the race. I infer it from the guard's CSS
  and the W6 tests' emulation; I did not run it.
- The real `/api/state` latency on an operator-sized schedule.

## CLASSIFICATION

- TEST defect (TEETH): the witness prints a page that does not yet hold its deck. The same race is
  in:
  - `test_mutation_portrait_sheets_are_named_by_size[k3-*]`: under the delay, its name assertion
    fails on the count fault.
  - `test_every_strip_is_legible…[deck-*]`: under the delay, "sheet 2: no strip line".
  - `test_mutation_a_strip_without_its_print_colour_rule_is_named[deck]`: it passes by accident (the
    missing sheets still yield "sheet 2/3" faults).
  - The guard module's deck/pair cases: they get only `wait_for_timeout(200)`.
- PRODUCT (lead ruling): the `beforeprint` path does not wait for, or report, a deck whose slides
  have not arrived. A failed boot fetch makes every print short.

## FIX (tests only) — `/tmp/claude-0/s/633146967856/scratchpad/build/patches/PW-fix-on-aba695c.patch`

The fix is one hunk in `open_page`. After `LSStudio` it waits until the boot fetch has settled:
`!!S.pages || (S.continued||[]).length < 2`. This is the same predicate
`test_lodestar_page_space_browser.py:197` already uses. The race is fixed for every caller, including
the guard module's `ps.open_page`. ruff check and ruff format are clean.

Proof, using the driver `/tmp/claude-0/s/633146967856/scratchpad/build/pwdiag/test_forced.py`:

| Run | Result |
|---|---|
| Pristine, delay 1500 | witness [k3] and [pair] RED; mutation twin [k3] RED; W5 deck RED |
| Fixed, delay 1500 | all 6 GREEN |
| Fixed and pristine, delay 0 | GREEN |
| Fixed, delay 1500, mutant B3w (a later `@page{size:portrait}`) | RED by size on every sheet for k3, pair and one |
| Fixed, delay 1500, mutant "`@page` without size" (`@page{margin:.4in}`) | RED by size on every sheet for k3, pair and one |
| Fixed, full `test_lodestar_print_sheets_browser.py` + `test_lodestar_print_guard_browser.py`, no delay | 215 passed, 0 skipped, 160 s (`notes/PW-DIAG-full-fixed-run.txt`) |

Under both mutants the faults are size faults only: "sheet 1/2/3 is 612.0 x 792.0 pt" on Letter and
"595.9 x 842.9 pt" on A4, with no count fault.

## THE LEAD'S HUNK

RIGHT in mechanism: it waits for exactly the missing condition. With it, witness [k3] and [pair] are
green under the delay.

PARTIAL: under the same forced delay its sibling mutation twin [k3] and W5 [deck] are still RED.

Recommendation: drop it in favour of the `open_page` hunk. Either one is fine for the witness alone.

## Not done / remaining

- Not tested: CI's Chrome 160. The local 158 reproduces it only with a forced delay.
- The CI log gives no timestamp for the boot fetch, so "the answer landed between Letter and A4 on CI"
  is inferred from the matching signature. It is not observed on CI.
