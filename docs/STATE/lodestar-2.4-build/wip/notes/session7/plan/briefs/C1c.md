# Brief C1c — the PAGE's hygiene: the browser's opt-outs; with scripting off, no dead control and the tables SHOWN; "Excel layout"

(NEW in the plan's attack: small page-wide truths the card's builder should not carry. C1a the server, C1b the script, C1c the page.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: `$B/plan/STAGE-C-PLAN.md` §2.1 (4), (5), §2.4 and §3 rows 33, 40, 43;
`$B/plan/REVISION-C.md` rows SKC1-01, SKC3-01, SKC3-06, SKC3-16 (g); `$B/maps/C-M2.md` §8; `$B/maps/C-M4.md` §1.3;
`docs/DESIGN-SYSTEM.md` §7. Group 1: C0, C1a, C1b, C2a → C2b and C3 run beside you and share none of your files.
You add NO card, NO section and NO control: those are C5a's, C5b's, C6's and C9's, who inherit two of your files.

## You OWN
`src/schedule_forensics/web/lodestar_shell.py` — the `<html>` tag and the `<head>` it writes ONLY (every page: the studio's two, the
launch page, the stopped page); `src/schedule_forensics/web/lodestar_studio.py` and `src/schedule_forensics/web/static/lodestar_studio.css`
— for the five edits below ONLY (C5a inherits both); NEW `tests/lodestar/test_lodestar_page_hygiene.py` (NO browser: these claims
must block a merge, and CI's browser job does not) and NEW `tests/lodestar/test_lodestar_page_hygiene_browser.py`.

## Build
1. **The page asks the browser not to send it anywhere (SKC1-01; R-L1 (5)).** Microsoft's own privacy page for Edge (read today, twice):
   Find on page's "related matches" is ON by default and "sends the text of the webpage" to a Microsoft service; Translate samples the
   page and, where the user chose "always translate", sends its text without a prompt; text prediction sends "the text in the text
   box". Stage C puts on the page exactly the texts G35 and G49 keep out of every export. As served today (`$B/scratch/skc-law1/
   p4_static.py`, part A — run it first): `<html lang="en" class=no-js data-theme=dark>`, no opt-out of any kind. Add, on EVERY page the
   shell writes: `translate="no"` on `<html>` and `<meta name="google" content="notranslate">` in `<head>`. Whether Edge honours either
   on a loopback page, and what Find on page does there, is UNVERIFIED (no Edge here): say so; it is the operator's test build's.
2. **Every text box of both pages** carries `autocomplete=off spellcheck=false writingsuggestions=false` (today the title box has
   `autocomplete=off` alone; name each box you find).
3. **With scripting off, a control that does nothing is not shown (SKC3-06).** Executed (`$B/scratch/skc-arch/p05_controls.py` — run it
   first): four VISIBLE controls no form owns, each dead when pressed — "How to read this" (`data-ls-explain`), "Data grid"
   (`data-ls-data`), "Full-screen slide" (`data-ls-full`), "Print" (`#lsPrint`). The page's standing convention hides a script-only
   control (`.no-js .ls-js-only, .no-js [data-ls-jsonly]{display:none!important}`: the palette, the view switch and the tour already
   use it). Mark the four.
4. **With scripting off, the tables are SHOWN (SKC3-06).** The DATA drawer (`#lsData`) is IN the no-script document — its rows, its
   headings, the three driving-slack columns with their values — under a `hidden` attribute its button cannot lift. So with scripting
   off ruling 2's slack values (and, after C9, ruling 16's figure) stand NOWHERE on the page. ONE rule in the stylesheet shows it there
   and leaves it closed until asked with scripting on (`.no-js #lsData[hidden]{display:block!important}` did both in the probe). LOOK at
   what it does to the main column: seventeen headings must scroll inside their own box, not push the page wide.
5. **"Excel layout".** The upload form's "Layout" select is read on the WORKBOOK path only (C-M4 §1.3): beside a slot that holds a
   schedule it still shows and means nothing for the next .mpp. Label it "Excel layout" — in every slot's form (one word; no logic).
6. **The stylesheet holds no colour literal but three (SKC3-16 g).** Counted on main: 0 hex literals, `rgba(0,0,0,.45)` once and
   `rgba(0,0,0,.5)` twice (two shadows and a scrim of components stage C is not about). The test types those three as its allowlist, BY
   SELECTOR; a fourth literal — any stage-C class painted without a token — is red by name.

## Red first — tests BY NAME
`tests/lodestar/test_lodestar_page_hygiene.py` (a live in-process server; the page read as text):
- `test_every_page_opts_out_of_the_browsers_translation[timeline|compare|launch|stopped]` — RED today.
- `test_every_text_box_of_both_pages_turns_off_autocomplete_spellcheck_and_writing_suggestions` — every `input[type=text]`, `[type=search]`
  and `textarea` of both pages in an empty, an Excel and a schedule state. RED today on the title box.
- `test_the_four_script_only_controls_are_marked_so` — each carries `data-ls-jsonly` (or `ls-js-only`). RED today.
- `test_the_stylesheet_hides_script_only_controls_and_shows_the_tables_without_scripting` — the two rules, by selector, in the served CSS.
- `test_the_upload_forms_layout_picker_says_it_is_excels`
- `test_the_studios_stylesheet_holds_no_colour_literal_but_the_three_named` — RED under a fourth literal appended in memory.
`tests/lodestar/test_lodestar_page_hygiene_browser.py` (`java_script_enabled=False`, Dark — a no-script page has ONE view):
- `test_with_scripting_off_no_visible_control_is_dead[timeline|compare]` — every visible `button, select, input, textarea,
  [role=button], a` is a control of a form or a link with an `href`. RED today: the four.
- `test_the_tables_are_readable_with_scripting_off[timeline|compare]` — the drawer's rows are visible; on a schedule pair with a target
  the three driving-slack headings and a value are. RED today (`hidden`).
- `test_with_scripting_on_the_drawer_stays_closed_until_asked_and_the_four_controls_work`

## Pins
MOVE BY NAME: any test that pins the word "Layout" as the select's label (grep; name each: old → new). MUST HOLD, unchanged: all of
`tests/lodestar/test_lodestar_studio_api.py` (`test_with_scripting_off_the_pages_own_forms_do_the_whole_job`),
`tests/lodestar/test_lodestar_surface_uid.py`, `tests/web/test_onepager_matching_notice.py`, the fifteen one-per-slot tests, (browser)
`tests/lodestar/test_lodestar_studio_browser.py` and `tests/lodestar/test_lodestar_frame_browser.py`,
`tests/lodestar/test_lodestar_schedule_words.py`; POLARIS²'s pages (`tests/web/test_i18n.py`: its `<html lang=…>` is another shell).

## Mutants (yours, at most 3)
The `translate` attribute left off the stopped page; the drawer's rule without `.no-js` (the scripting-on test must name it); one of
the four controls left unmarked.

## Gate
The common gate; `tests/lodestar/test_lodestar_page_hygiene.py`; (browser) the hygiene browser file; `tests/guards/test_browser_resolver.py`;
`tests/lodestar/test_lodestar_studio_api.py tests/lodestar/test_lodestar_surface_uid.py tests/web/test_onepager_matching_notice.py`;
(browser) `tests/lodestar/test_lodestar_studio_browser.py`; (browser) `tests/lodestar/test_lodestar_frame_browser.py`;
`tests/lodestar/test_lodestar_schedule_words.py`; `tests/reports/test_record_2_2.py`. Python 3.10: both pages rendered. REBUILD NEEDED.

## Rendered (the budget: SAVE six, LOOK at six)
Scripting OFF, Dark: the Timeline with the example list; Compare with the example pair; Compare with two schedules, fields chosen and a
target (the tables shown — do the slack columns read?). Scripting ON, Dark: the same three (the four controls still there, the drawer
closed). Say what a no-script analyst now sees where the slide would be.

## Return
C-COMMON's shape, plus: the text boxes found (by id); the two stylesheet rules as written; the sentence stage F's README should carry on
the browser's own features, with its UNVERIFIED (Edge on a loopback page; `writingsuggestions` in Edge).
