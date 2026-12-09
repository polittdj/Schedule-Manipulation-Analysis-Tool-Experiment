# ADR-0566 — A browser that cannot mark every printed sheet prints ONE sheet that says so

**Status:** Accepted · **Date:** 2026-12-09 · **Extends:** ADR-0565 (every printed sheet carries the
marking), ADR-0426 (one derivation of the marking) · **Ruling:** R-69 (Law 1; the operator's "1. Y")

## Context

ADR-0565 marks sheets 2..n-1 of a printed POLARIS page by drawing the marking in `@page` margin boxes, a
Chromium feature. Its own LIMIT (the lead's ruling 8; a Codex review's P1 on #756): a browser that does not
paint margin boxes prints the two in-flow `.cui-banner` bars on the FIRST and LAST sheet only, the sheets
between them unmarked — and `launcher.py` opens the OS default browser (`webbrowser.open`), which need not
be Chromium. The operator ruled (R-69): in such a browser a print of ANY POLARIS page is ONE sheet — the
session's marking top and bottom and a notice to print from Edge or Chrome, in the session's language —
and nothing of the page's content; fail closed; Chromium's print unchanged; the screen unchanged.

## The plan, attacked (QC-3) — every assumption run on the unchanged tree `59ca3053`

| Assumption | Verdict |
| --- | --- |
| `navigator.userAgentData.brands` shows Chromium here | **SURVIVED** — on the served app (`http://127.0.0.1`, a secure context: `isSecureContext` true, which `userAgentData` needs): headless shell `[Chromium 158, Not.A/Brand 24, HeadlessChrome 158]`; full Chromium headless and HEADED (Xvfb) `[Not.A/Brand 24, Chromium 158]` |
| an init script can simulate a browser without it | **SURVIVED** — `delete Navigator.prototype.userAgentData` before any page script: `'userAgentData' in navigator` false in all three builds |
| `@media print` can hide every body child but the two bars and a notice, ONE sheet | **SURVIVED** — forced on in Chromium (CSS appended to the served `base.css`, the notice inserted): `/help`, no-slide `/onepager`, `/analysis/TP5`, `/`, `/launch`; console and jarvis; Letter and A4 — every print ONE sheet: margin marking, top bar, notice, bottom bar, margin marking; no content word |
| every POLARIS page loads its scripts in `chrome._LAYOUT`'s head or `launch.py`'s | **SURVIVED** — the only two documents that load `base.css`; LODESTAR's pages load neither (`lodestar_shell`, `lodestar_launch`); `exhibits/report_html.py` is a CLI file with no marking and no server route |
| no test pins `theme.js` as the FIRST script | **SURVIVED** — the pins are relative (`gantt.js` < `chartframe.js` < `<main>`, the loader tag, presence); #756's module needs `@page cui` and `body::after` to stay in ONE rule each, so the guard is its own block |
| the notice can be in the session's language with scripting off | **SURVIVED** — `i18n.translate(text, lang)` server-side; `translate.js` reads the language from the per-render boot JSON (a switch reloads), and `data-no-i18n` keeps it from sending the notice to the AI fallback |
| a class on `<html>` is safe | **SURVIVED** — no static script assigns `documentElement.className` |
| the notice can inherit the print block's `body{color:#000}` | **FELL** (measured on the built tree) — the boot screen's own grey ink: the notice printed at **2.6:1**. The notice now carries its own black on white |
| two prints of one page are identical | **FELL** — the sysmon HUD (fixed, every sheet, `/api/system` polled every 2 s) changes CPU/RAM text between prints; the comparison answers every poll with one response |
| Firefox / Safari have no `userAgentData`, Edge / Chrome list `Chromium`, margin boxes arrived in Chromium 131 | **UNVERIFIED** here (no Firefox, Safari, Edge or Chrome binary). Each failure direction is closed: a browser without the brand prints the notice |

## Decision

1. **`static/printguard.js`**, the FIRST script in both heads, synchronous: a `Chromium` entry at version
   **131 or later** (margin boxes, ADR-0565) in `navigator.userAgentData.brands` sets `html.sf-print-marks`;
   anything else — no `userAgentData`, no `Chromium` brand, an older Chromium, an exception, scripting off,
   the file not loaded — leaves the guard on. It reads nothing of the page and sends nothing.
2. **`base.css`**, a block after ADR-0565's: `.sf-print-guard{display:none}` (every medium), and under
   `@media print` with `html:not(.sf-print-marks)`: every `body>*` but the two bars and the notice
   `display:none!important`; the notice `display:block!important`, bold 12 pt, centred, `color:#000` on its
   own `background:#fff` (`print-color-adjust: exact`) — as the print block above sets the body, legible on
   every theme's ground and on the boot screen's.
3. **`chrome._print_guard_html(state)`** — the ONE rendering of the notice (`_PRINT_GUARD_NOTICE`, an i18n
   key with es / fr / de / pt), `lang` and `data-no-i18n` on it, right before the bottom bar in `_LAYOUT` and
   in the boot screen; re-exported from `web.app` (the monolith contract).

The version floor (131) is stricter than "Chromium-based": an older Chromium does not paint margin boxes,
so it prints the notice too (fail closed). **The cost of failing closed:** Chromium with scripting OFF prints
the notice, not the page (measured: `/help` one sheet).

## Verification

`tests/web/test_print_guard_non_chromium_browser.py` (40 tests; CI's browser census) prints with Chromium and
reads the paper with ADR-0565's std-lib reader. Guard on (the simulated browser): ONE sheet; the content area's
first and last line the page's own bar text; between them the notice and nothing else; the margin bands only
the marking; bars and notice at 4.5:1 or more as printed — `/help` and the no-slide One-Pager, Letter and A4;
`/launch` and `/`, backgrounds off and on; UNCLASSIFIED; Spanish (the notice in Spanish, the bars standard);
four themes x backgrounds off and on; scripting off in Chromium. The brand decision on five lists (Edge 158 and
Chrome 131 lift; Chromium 130, no `Chromium` brand, no brands keep). Guard lifted (Chromium): the page printed,
the change taken out of it in place (its two rules, the notice, the class), printed again — every line, size,
alpha, fill, glyph run and painted shape of every sheet equal, `/help` and the One-Pager, Letter and A4. The
screen: every element's box and computed style with the change and without it, one synchronous step, four
themes x Chromium / not.

- **Green:** 40 passed under the default fonts and 40 passed under CI's font set. ADR-0565's module, whole:
  30 passed under each.
- **Red on `59ca3053`** (the module run against a `git archive` of it): **36 failed, 4 passed** — by name
  `prints 21 sheets, not one` + `no notice on any sheet` (`/help`, every theme, UNCLASSIFIED, scripting off),
  6 / 5 sheets (the One-Pager), the boot screen `no notice on the sheet` + its content, Edge / Chrome not
  lifted, the strip finding 0 rules. The 4 passes are the cases whose truth the old tree shares (Chromium 130,
  no `Chromium` brand, no brands: not lifted; the lifts-everywhere twin: every sheet, no notice).
- **Twins, red by name, in the suite:** the guard never set — the script lifting it everywhere, and the CSS
  guard removed (each: `prints n sheets, not one`, `no notice on any sheet`, n from the PDF); the guard set in
  Chromium too (the script never lifts: `prints 1 sheets; without the guard the page prints n`); the notice
  without the marking (`no marking bar at the top / bottom of the sheet`); the guard as `@media all` (the
  screen). The legibility check went red first on the built tree (the boot screen, 2.6:1). In scratch, `printguard.js` served
  through a route with no version floor, a floor of 132, any brand, or `/Chrom/` matching: each red on its brand case.
- **An independent oracle** (scratch): the SAME session served by `59ca3053` and by this tree, each printed by
  Chromium as served — `/help`, no-slide `/onepager`, `/analysis/TP5`, `/`, `/settings`, `/launch`; console and
  jarvis; Letter and A4: **20 of 24 papers identical** in every recovered part. The 4 others are `/` sheet 1,
  text identical, one accent shape's extent differing by ~3 pt — and two `59ca3053` servers differ the same
  way (an animated shape): noise, not this change.

## Consequences

- In a browser not shown to be Chromium 131+, every print of a POLARIS page is ONE sheet that says to print
  from Edge or Chrome: never content without the marking on a sheet. The screen is unchanged there too.
- Chromium (Edge, Chrome) prints exactly as before. With scripting off it prints the notice (fail closed).
- v1.0.318 (#748 / #751 / #753 claim 1.0.314-316; #756 took 1.0.317); the wheel and the nine installers
  rebuilt. LODESTAR untouched (no member changed; `build_lodestar.py --check` current).

## Deliberately NOT done

- No print in Firefox, Safari, Edge or Chrome was run: the brand lists and the absence of margin boxes there are
  documentation, not measurements (UNVERIFIED); the simulation deletes `userAgentData` in Chromium.
- A browser that spoofs a `Chromium` brand without painting margin boxes would lift the guard; nothing in a page
  can tell it apart.
- Polaris²'s One-Pager slide sheets live on #738, not on `main`: out of scope. The exhibit report
  (`exhibits/report_html.py`, a CLI file with no marking) is not a served page.
- `tests/web/test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis]` fails here
  on this tree AND on `59ca3053` (`[20, 19]`): pre-existing, not touched.
