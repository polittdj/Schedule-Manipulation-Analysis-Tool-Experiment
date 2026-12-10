# Handoff — 2026-12-09 (LAW 1, ruling R-69: a browser that cannot mark every printed sheet — ADR-0565's margin boxes are Chromium-only — now prints ONE sheet: the session's two marking bars and a notice to print from Microsoft Edge or Google Chrome, in the session's language; Chromium's print and every screen unchanged; fail closed · ADR-0566 · v1.0.318)

> **Next-session card (ADR-0564), for the next session on `main`:** model **Opus 5.5** · effort **high** ·
> Ultracode **off** (a single fix) — **on** for a build stage. Why: unchanged from ADR-0564's routing; this PR is
> one LAW 1 fix built and verified by the lead's workflow.

> Built by the lead's workflow (sub-agent FF-b) in its own worktree, branch `claude/polaris-print-guard-non-chromium`
> from `main` @ `59ca3053` (#756, v1.0.317). The archive's top section is ADR-0565's (#756, verbatim); the campaign's
> open disclosures are carried UNCHANGED in the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — Highest ADR on disk **ADR-0566**. Version **1.0.318**: open pull requests #748, #751 and #753 claim
1.0.314-316; #756 took 1.0.317. LODESTAR **2.4.0**, untouched (no member changed; `build_lodestar.py --check`:
current, 1,275,244 bytes). Whether any of this is on `main` is read off `main`'s TREE, never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

## What landed (ADR-0566)

- **`static/printguard.js`** — the FIRST script in `chrome._LAYOUT`'s head and in the boot screen's (`launch.py`):
  a `Chromium` entry at version **131 or later** in `navigator.userAgentData.brands` sets `html.sf-print-marks`.
  Anything else — no `userAgentData` (Firefox, Safari), no `Chromium` brand, an older Chromium, an exception,
  scripting off, the file not loaded — leaves the guard ON.
- **`base.css`**, its own block after ADR-0565's: `.sf-print-guard{display:none}` everywhere; under `@media print`
  without the class, every `body>*` but the two `.cui-banner` bars and the notice is `display:none!important`, and the
  notice prints bold 12 pt, black on its own white ground. **Amended R-70:** the guard FORCES the two bars and the
  notice (`display:block!important`) — an unlayered rule with an id in `:not()` (1,2,2) and the same rule inside
  `@layer sf-print-guard` — so a page's own print rule that hides the body's children cannot take the marking off the
  one sheet. **Amended R-71:** the HIDE rule is held the same two ways — an unlayered copy with the id (1,3,2) and the
  hide rule inside the same `@layer sf-print-guard` block — so a page's own print rule that FORCES a body child
  displayed cannot put the page back on paper. All inside the same `@media print` block; `printguard.js`, the screen
  and Chromium's print unchanged.
- **`chrome._print_guard_html(state)`** — the ONE rendering of the notice (`_PRINT_GUARD_NOTICE`, an i18n key with
  es / fr / de / pt; `lang` and `data-no-i18n` on it), right before the bottom bar on every POLARIS page; re-exported
  from `web.app`. `tests/web/test_axis_titles.py` buckets `printguard.js` as EXEMPT (it draws nothing).
- **`tests/web/test_print_guard_non_chromium_browser.py`** (113 tests: 40 + R-70's 26 + R-71's 36 + R-72's 11; CI's browser census). The other browser is
  simulated in Chromium by an init script that deletes `Navigator.prototype.userAgentData`; the paper is read with
  ADR-0565's std-lib reader.

## What was measured (Chromium 158, `page.pdf`, the module's reader)

- **QC-3 on the unchanged tree:** `userAgentData` exists on `http://127.0.0.1` (a secure context) in the headless
  shell (`[Chromium 158, Not.A/Brand 24, HeadlessChrome 158]`), full Chromium headless and headed under Xvfb
  (`[Not.A/Brand 24, Chromium 158]`); deleting it in an init script removes it in all three. The guard CSS forced on:
  `/help`, no-slide `/onepager`, `/analysis/TP5`, `/`, `/launch`, console and jarvis, Letter and A4 — every print ONE
  sheet (margin marking, top bar, notice, bottom bar, margin marking).
- **FELL:** the notice inheriting the print block's black — the boot screen's grey ink printed it at **2.6:1** (the
  module's legibility check, red first); the notice now carries its own ink and ground. Two prints of one page are
  NOT identical — the sysmon HUD's CPU/RAM text changes; the comparison freezes `/api/system`.
- **Fail-closed cost:** Chromium with scripting OFF prints the notice (`/help`: one sheet).
- **R-70 (a verifier, on a TRIAL merge with #738):** #738's deck rule `body.op-paged>:not(.op-print-pages)
  {display:none!important}` hid both bars under the guard — the deck (K = 1, 2, 3) printed the notice ALONE. Proved on
  `main`'s own pages at `d54ec39e`: a page print stylesheet of three shapes (`body>*`, `body.X>:not(.Y)`, one with two
  ids) on `/help`, `/launch`, `/onepager` x Letter, A4 — 18 of 18 red by name (`no marking bar at the top / bottom of
  the sheet`; the two-id shape also `no notice on the sheet`; 24 of 24 with R-72's fourth shape, which also loses the
  notice). In Chromium 158 the layered `!important` alone holds
  against all four shapes (R-72 added the fourth); the unlayered rule alone (a browser without `@layer`) holds against
  the class-only shapes — `body>*` (0,0,1) and `body.X>:not(.Y)` (0,2,1) hold WITHOUT its id too (below the id-less
  0,2,2: the first evidence here could not test the id), and the 0,5,1 class-only shape holds only WITH the id
  (R-72: without it, no bars and no notice). On
  the trial merge (read-only) with the fixed `base.css` in the page: the bars `block`, ONE sheet, no fault, K = 1, 2, 3;
  Chromium's deck papers identical with and without the fix.
- **R-71, the converse — CLOSED:** a page print rule that FORCES a body child displayed above the guard's hide rule
  (**0,3,2**, measured: a 0,3,1 force-show printed one clean sheet, a 0,3,2 tie declared later 21 sheets; R-70 wrote
  0,2,2) beat it — `:root:not(#sf-a) body>main{display:block!important}` printed `/help` as 21 sheets. Latent: no
  shipped stylesheet of a POLARIS page carries one (`main`, #738's `app.css`). On the R-70 tree, four force-show shapes
  x `/help`, `/launch`, `/onepager` x Letter, A4: 12 of 24 red by name — the 0,6,1 class-only shape and the two-id
  shape (`prints 21 sheets, not one` on `/help`, `prints 2 sheets, not one` on `/onepager` — measured in a WHOLE-module
  run and in a selected run alike, R-72; `the sheet holds more than the notice` on `/launch`); the 0,0,2 and 0,2,1
  shapes already held. After the fix: 24 of 24 one clean sheet.
- **Outside the class, disclosed, NOT fixed (R-71):** a page that takes the bars off by `visibility`, `opacity`, an
  inline `style="…!important"`, or an `!important` rule in a page cascade layer declared before `sf-print-guard` (no
  `@layer` exists in `src/` apart from the guard's). In a browser that drops `@layer`, a force-show with two ids still
  beats the id copy (measured, a twin).

## How it was verified

- **Green (before R-70):** the module 40 passed under the default fonts and 40 under CI's font set; ADR-0565's module whole, 30
  passed under each.
- **Red on `59ca3053`** (a `git archive` of it, the module copied in): **36 failed, 4 passed**, by name
  (`prints 21 sheets, not one` + `no notice on any sheet`; the One-Pager 6 / 5 sheets; the boot screen's content; Edge
  and Chrome lists not lifted). The 4 passes: the three keep-the-guard brand lists and the lifts-everywhere twin — the
  old tree shares their truth.
- **Twins red by name in the suite:** the guard never set (the script lifting it everywhere; the CSS guard removed),
  the guard set in Chromium too, the notice without the marking, the guard as `@media all` (the screen). In scratch,
  `printguard.js` mutants each red on the brand cases: no version floor, floor 132, any brand, `/Chrom/` matching.
- **Independent oracle (scratch):** one session served by `59ca3053` and by this tree, Chromium as served — `/help`,
  no-slide `/onepager`, `/analysis/TP5`, `/`, `/settings`, `/launch` x console, jarvis x Letter, A4: **20 of 24 papers
  identical** in every recovered part; the 4 others are `/` sheet 1 (text identical, one animated accent shape ~3 pt
  apart), which differs the same way between two `59ca3053` servers.
- **R-70:** red on `d54ec39e`'s `base.css` (a scratch worktree, the module copied in): the class test 18 failed of 18 by
  name; green: the module 66 passed (83.9 s, default fonts; CI's font set not re-run here). New twins red by name in
  the suite: both force rules removed (the two bar faults), the layer removed (the two-id shape: the bar faults and
  `no notice on the sheet`). The twin "the notice without the marking" now takes the force rules out with the
  exclusion — the old mutant printed a clean sheet on the fixed `base.css` (measured `[]`).
- **R-71:** red on the R-70 tree: 12 of 24 by name (above); green: the module **102 passed** (118.2 s, default fonts;
  CI's font set not re-run here). Twins red by name in the suite: the layered hide removed -> the two-id shape `prints
  21 sheets, not one` (the 0,6,1 shape stays clean: the id copy holds it); `@layer` stripped and the id copy removed ->
  the 0,6,1 and the two-id shapes each `prints 21 sheets, not one` (the 0,2,1 shape stays clean). The twin's red assert
  on the unmutated `base.css` fails (1 sheet). Every force-show rule is first shown to change a computed `display`
  under print media (guard lifted for one step, over a control sheet). The twin "the notice without the marking"
  mutates all three hide rules; its locator pin re-derived 1 -> 3.
- **R-72 (the verifier's FAIL on R-70 + R-71; tests and docs only — `src/` and `base.css` unchanged, no wheel or
  installer rebuilt):** (1) the id in the unlayered force rule had no product assert (both no-layer shapes sit below the
  id-less 0,2,2): the shape `classes-out-rank-the-force` (0,5,1) is added to `HOSTILE` and to the no-layer test, plus a
  twin that takes the id out — red by name on a copy of the verifier's `force-unlayered-no-id` tree
  (`no marking bar at the top / bottom of the sheet`, `no notice on the sheet`), green on this tree. (2) ADR-0566's R-70
  QC-3 row ("an id in `:not()` …") said SURVIVED on evidence that could not refute it; corrected there and in the R-70
  bullets here and in SESSION-LOG. (3) `/onepager` in the class tests depended on test order (the served session keeps
  the date window the `?empty-window` cases set): pre-fix, in a whole-module run all 14 class-test `/onepager` opens
  drew NO slide (a scratch plugin logged `#opHost`), in a selected run they did; now `_open("/onepager")` clears the
  window by `POST /onepager/window` (`action=clear`) and asserts a slide is drawn — 16 of 16 in a whole-module run. The
  `/onepager` figure "prints 2 sheets, not one" re-measured on the R-70 tree's `base.css`, whole module AND selected: 2.
  The module **113 passed**. (4) Disclosed below. Anti-weakening, whole-module runs on copies: the fixer ran 8 of the
  verifier's 16 mutants, the R-72 re-verifier all 16 and the unmutated control (113 passed) — every mutant stays red and
  no product-fault red was lost (`force-unlayered-no-id` 8 -> 13 failed, now by a product fault name); across the 16,
  FIVE tests red before are green now, each a `Route.fulfill` cascade or locator artifact in the verifier's run
  (SESSION-LOG names them).
- Statics, selections, wheel and installers: SESSION-LOG's ADR-0566 entry.

## Deliberately NOT done

- No print was run in Firefox, Safari, Edge or Chrome (none on this machine): their brand lists, their lack of
  `userAgentData`, the Chromium version that first painted margin boxes (131) and their `@layer` support are
  documentation — UNVERIFIED.
- A browser that spoofs a `Chromium` brand without painting margin boxes would lift the guard.
- Polaris²'s One-Pager slide sheets (#738) are not on `main`. The sysmon HUD still prints on Chromium sheets and the
  installer builder's linked-worktree blind spot stands (ADR-0565's separate tasks; built with `SF_MPXJ_REF=163d1942…`).
- **A locator helper that fails inside a playwright route handler is attributed badly (backlog, R-72 ruling).** The
  `css=` rewrites run INSIDE a route handler: when a locator pin (`_force_removed`, `_no_layer`, `_HIDE_*`) does not find
  its rule, the assertion raises in the handler, `route.fulfill` never runs, and the test surfaces as a `Page.goto`
  timeout (30 s each) and later, unrelated tests as accumulated `Route.fulfill` errors. Measured, on the verifier's
  `force-unlayered-no-id` tree: 11 selected tests, 5 failed, ONE by a product fault name — the rest are the locator and
  the cascade. The suite still FAILS CLOSED; only attribution after the first mismatch is noise. Costed fix (~30
  minutes, tests only): wrap the handlers in `_rewriter` to catch the error, record it in a list and abort the route,
  then have `_open` assert the list is empty by name; one test proving a missing locator is reported by name.
- **The class tests no longer put a hostile shape on the EMPTY-window One-Pager** (R-72 made their `/onepager` the
  default page in every order). The guard held there before R-72 (the fixer's pre-fix whole-module trace: 28 records,
  each ONE sheet, faults `[]`). Costed backlog (~10 minutes, tests only): add `/onepager?empty-window` to
  `HOSTILE_PAGES`.
- `test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis]` fails on this tree AND on
  `59ca3053` (`[20, 19]`): pre-existing.

## Traps this work paid for

- **A playwright route handler with a defaulted second parameter is called with `(route, request)`** — the request
  overwrote the closure's `rewrite`; build handlers with a factory.
- **Two prints of one page differ** (the sysmon HUD), and `/` differs even between two prints of the same tree (an
  animated shape): compare against a baseline from the same page, or an independent run of the old tree side by side.
- **A notice that inherits its ink inherits the page's** (the boot screen's grey): give a print-only notice its own.
- **A guard that only EXEMPTS what it relies on from its own rule does not protect it** (R-70): any page rule can still
  hide it. Force it — and a mutant of the old exemption goes green once the force exists, so re-aim that twin.
- **…and its converse** (R-71): a guard's HIDE rule is beaten by any page rule that forces the hidden thing back with
  higher specificity; hold the hide the same way as the force. `document.adoptedStyleSheets` is a LIVE array — copy it
  before you reassign it, or the sheet you meant to toggle is gone.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
