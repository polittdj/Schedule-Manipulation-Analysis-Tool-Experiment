# PW-CHECK — RETURN (LODESTAR 2.5 build, lead A186, session 20; Fable, LAW 1)

PW-DIAG's diagnosis SURVIVED my attempt to refute it. The product does print a SHORT deck in a real
window, and that needs the lead's ruling. No print I could produce was unmarked.

Trees: my own, detached at aba695c, nothing committed or pushed, `src` untouched in each.
- pristine `/tmp/claude-0/s/633146967856/scratchpad/build/wt/PW-CHECK`
- fixed `/tmp/claude-0/s/633146967856/scratchpad/build/wt/PW-CHECK-FIX` — its diff is byte for byte
  `/tmp/claude-0/s/633146967856/scratchpad/build/patches/PW-fix-on-aba695c.patch`
- lead's hunk `/tmp/claude-0/s/633146967856/scratchpad/build/wt/PW-CHECK-LEAD`

Every run printed its import path (`…/wt/PW-CHECK[-FIX|-LEAD]/src/schedule_forensics/__init__.py`).
Scripts, PDFs and each run's text: `/tmp/claude-0/s/633146967856/scratchpad/build/pwcheck/` (`out/`).
Working notes with the raw lines: `/tmp/claude-0/s/633146967856/scratchpad/build/notes/PW-CHECK.md`.

Browser: playwright 1.63.0, chromium 158.0.8127.88. CI ran playwright 1.66.0 and the FULL Chrome 160
(log line 718: `chromium-1259/chrome-linux64/chrome`). Here `chrome_kwargs()` picks the headless
shell, so I also ran the full Chrome 158 by path. Chrome 160 could not be fetched (the proxy refuses
`cdn.playwright.dev`): nothing below was run on CI's own browser.

## (a) The mechanism — CONFIRMED

I forced it three ways, none of them PW-DIAG's browser-side fetch wrap.

| Forcing | Tree | Result |
|---|---|---|
| The Python server holds `/api/state` 150 ms | pristine | `[k3]` and `[pair]` FAILED: `Left contains one more item: 'Letter: prints 1 sheets, not 3'` (CI's own line); `[one]` passed |
| The same, 1.5 s | pristine | `[k3]`, `[pair]` FAILED on Letter and A4 |
| Machine load only (8 busy processes, 4 cores), full Chrome, nothing instrumented, 15 runs | pristine | 12 runs red, each `[pair]` alone with CI's exact line; `[k3]` and `[one]` never red |
| No forcing, full Chrome, 20 runs | pristine | 20 green (it does not show unforced here) |

The machine-load row is CI's whole signature: `[pair]` only, Letter only, A4 clean.

Slides held, read before each print (server delay):
- 150 ms: `[0, 3]` before Letter / A4 for both decks.
- 300 ms: `[0, 0]`.
- 50 ms: `[pair]` `[0, 3]` with no fault (the answer landed between my read and the print); `[k3]` `[3, 3]`.

Why `[pair]` and not `[k3]` — CONFIRMED: the handler's median was 58.75–80.65 ms for Compare against
7.5–8.15 ms for Timeline.

The lead's refutation could not have refuted it — CONFIRMED: renderer-only CDP throttling makes the
race LESS likely. `[pair]`, 10 runs each, slides held right after `LSStudio` appears:
- x1: `[3,0,0,0,3,3,3,0,3,0]`
- x6: `[3,3,3,3,3,3,3,3,3,3]`

UNVERIFIED: that this is what happened on the runner. The log has no timestamp for the boot answer.
It would be settled by a CI run of the pristine witness that prints `LSStudio.state().pages` before
each print.

## (b) What the one sheet is, and what a user can get

The sheet, read three ways (the repo's `_Paper`, `pdftotext`, a `pdftoppm` render I looked at):
- 792 x 612 pt, landscape.
- TWO strips, each reading "CONTROLLED UNCLASSIFIED INFORMATION • CUI".
- ONE source line: `Prior: prior.xlsx · Current: current.xlsx · 130 rows · … generated 2026-09-30 by LODESTAR`.
- It is slide 1. Its small sub-line ends "· slide 1 of 3".
- It is not the guard's sheet (no notice, no "Nothing on this page prints").

File: `/tmp/claude-0/s/633146967856/scratchpad/build/pwcheck/out/pair-delay-native.pdf` (render:
`/tmp/claude-0/s/633146967856/scratchpad/build/pwcheck/out/pair-delay-native-big-1.png`).

**An unmarked sheet: REFUTED for every state I could build.** Each printed sheet had two strips and
one source line: answer delayed, answer failed, and the mixed state (beforeprint while unheld, the
answer lands, then the layout with the studio's listener muted); both decks; the browser's own print
and the Print button.

**A short print with no warning: CONFIRMED.**

| Path (deck of 3) | Boot answer | Printed |
|---|---|---|
| The browser's own print (Ctrl+P / menu) | still out | 1 sheet, slide 1 of 3 |
| The page's Print button | still out | 3 sheets (it waited 2021 ms, then built 3) |
| The browser's own print | never arrives | 1 sheet; the same 1.5 s later |
| The page's Print button | never arrives | 1 sheet (`window.print` called after 85 ms, 0 sheets built) |

- The browser's own print needs no harness: `page.pdf()` alone fires a TRUSTED `beforeprint`
  (`held: 0, trusted: True`). The witness's manual dispatch is not what builds the sheets.
- With the answer lost, nothing tells the user: no pager, no toast (`toasts: []`), no retry.
- The only cues on paper are the sub-line "slide 1 of 3" and "130 rows" in the source line.
- A browser with no Chromium brand (emulated) prints the guard's one sheet whether or not the slides
  are held: W6 `[deck-*]` and `[pair-*]` passed while printing an unheld deck.

How wide the window is (warm `/api/state`, this machine):

| Rows | Timeline | Compare |
|---|---|---|
| 130 | 9–14 ms | 56–69 ms |
| 500 | 27–32 ms | 222–270 ms |
| 1000 | 57 ms | 494–506 ms |
| 2000 | 76–78 ms | 855–923 ms |

The committed twin (`Large_Test_File.mpp`, deck of 2), reloaded 5 times: slides held −5 to 27 ms after
the load event. So a hand cannot hit it on a small deck; on a large Compare deck there is up to about
a second.

UNVERIFIED: a real headed Chrome / Edge print dialog, and real Firefox / Safari.

## (c) The fix (`open_page` waits until the boot answer has settled) — CONFIRMED

- **Red without, green with**, real node ids:
  - server delay 1.5 s and 150 ms: pristine `2 failed, 1 passed`, fixed `3 passed`.
  - machine load: pristine 12 of 15 red, fixed 15 of 15 green.
- **Consecutive green runs of the three cases, fixed tree:**
  - 20 of 20, full Chrome, no forcing.
  - 20 of 20, headless shell, server delay 150 ms.
  - 20 of 20, full Chrome, machine load (after the 15 above).
- **The witness is not blunted** (fixed tree, server delay 0 and 1.5 s, all three cases FAILED each
  time, every fault a SIZE fault, no count fault):
  - a later `@page{size:portrait}`; the rule's own word `portrait`; `@page{margin:.4in}` (no size); the
    rule removed.
  - first fault each time: `'Letter: sheet 1 is 612.0 x 792.0 pt, not 792.0 x 612.0'`; 6 items for a
    deck, 2 for one slide.
- The module's own portrait twins under the delay: pristine `[k3-later-rule]`, `[k3-own-word]` FAILED
  (count faults mixed into the names); fixed 4 passed.
- A product mutant that stops building the sheets (the `beforeprint` listener removed), fixed tree:
  `[k3]`, `[pair]` FAILED `'Letter: prints 1 sheets, not 3'`. The count check keeps its teeth.
- Both LODESTAR modules, fixed tree: 215 passed with no delay (186 s) and 215 passed under a 1.0 s
  delay (263 s). `ruff check` and `ruff format --check` clean on the file.

One thing the fix changes: a deck whose slides never arrive is now red as
`Page.wait_for_function: Timeout 30000ms exceeded`, not as a named fault.

## (d) Who else shares the exposure

Both LODESTAR modules, pristine, server delay 1.0 s, with a census of every `page.pdf()`:
`7 failed, 208 passed`, and **65 tests printed a deck page that held NO slides** (69 prints).

The 7 that fail (all in `test_lodestar_print_sheets_browser.py`):
- the witness `[k3]`, `[pair]`
- `test_mutation_portrait_sheets_are_named_by_size[k3-later-rule]`, `[k3-own-word]`
- `test_every_strip_is_legible_on_the_paper_with_background_graphics_off[deck-cui]`, `[deck-unclassified]`
- `test_mutation_a_strip_without_its_print_colour_rule_is_named[deck]`

The other 58 PASS without measuring the deck's sheets. They are the guard module's deck and pair
cases, which sleep a fixed 200 ms (`_opened`). I proved the class with one mutant: the guard's three
hide copies made to spare `#lsPrintPages`, so a browser that cannot mark every sheet prints the deck
beside the guard's sheet. On `test_a_browser_that_cannot_mark_every_sheet_prints_one_marked_sheet`:

| Tree | Server delay | Result |
|---|---|---|
| pristine | 0 | `[deck-cui]`, `[deck-unclassified]`, `[pair-cui]`, `[pair-unclassified]` FAILED `prints 4 sheets, not one` |
| pristine | 1.0 s | **10 passed — the mutant survives** |
| fixed | 1.0 s | the same 4 FAILED `prints 4 sheets, not one` |
| fixed | 0 | the same 4 FAILED |

With the fix the census reads 143 deck prints by 77 tests, 0 unheld, under the delay and without it.

Not exposed:
- The sheets module's W1, W2, W4 and `m7in` wait for `#lsPager`; the schedule test waits in `load_twin`.
- The two POLARIS modules: every `goto` is followed by `wait_for_load_state("networkidle")`, and they
  open no LODESTAR deck page. Census, no forcing: 230 passed, 216 prints, 0 deck pages. One `/help`
  print had a request in flight; I did not trace it (UNVERIFIED — the module's own frozen
  `/api/system` poll is the likely one).

## Where PW-DIAG's return is wrong

`test_mutation_a_strip_without_its_print_colour_rule_is_named[deck]` does not "pass by accident"
under the delay. It FAILS: `assert ['sheet 2', 'sheet 3'] == ['sheet 1', 'sheet 2', 'sheet 3']`.
Seven tests fail, not six. Nothing else in its return fell.

## The lead's hunk

Right but partial — CONFIRMED. Under a 1.5 s delay the witness passes (3 passed) and five siblings in
the same module still fail; the 58 guard-module prints are untouched. Under machine load it held 6 of
6. Drop it and take the `open_page` hunk.

## For the lead to rule (PRODUCT; `src` is frozen, I changed nothing)

1. **A print started before the slides arrive is one sheet of K.** The browser's own print
   (`beforeprint` → `printPages`, `lodestar_studio.js:742-770`) cannot wait as the button does
   (`:711-718`). The sheet is marked and sourced, so LAW 1's marking holds; the print is short.
2. **A lost boot answer is never asked for again** (`:1072-1077`; the catch is silent). Every print
   from that page is then slide 1 of K, by the button too, with no pager and no word to the user.
3. With the fix in, **no test witnesses either behaviour.** Before it, the witness caught the first
   one by accident.

## Notes

- `/home/user/b738` gained three STAGED test files during my run that I did not touch
  (`test_lodestar_compare_headings.py`, `test_lodestar_drawn_dates.py`,
  `test_onepager_progress_layout.py`). I ran nothing with that tree as the working directory.
- I made two worktrees beyond the one asked for (`PW-CHECK-FIX`, `PW-CHECK-LEAD`); both are registered
  in b738's git metadata and can be removed with `git worktree remove`.
- One early probe (`probeB.py`) showed the fault with no delay, but its page was instrumented (a
  fetch wrap and a MutationObserver). I do not count it as an unforced reproduction.
