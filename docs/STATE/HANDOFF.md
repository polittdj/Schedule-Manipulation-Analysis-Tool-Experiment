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
  notice prints bold 12 pt, black on its own white ground.
- **`chrome._print_guard_html(state)`** — the ONE rendering of the notice (`_PRINT_GUARD_NOTICE`, an i18n key with
  es / fr / de / pt; `lang` and `data-no-i18n` on it), right before the bottom bar on every POLARIS page; re-exported
  from `web.app`. `tests/web/test_axis_titles.py` buckets `printguard.js` as EXEMPT (it draws nothing).
- **`tests/web/test_print_guard_non_chromium_browser.py`** (40 tests; CI's browser census). The other browser is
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

## How it was verified

- **Green:** the module 40 passed under the default fonts and 40 under CI's font set; ADR-0565's module whole, 30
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
- Statics, selections, wheel and installers: SESSION-LOG's ADR-0566 entry.

## Deliberately NOT done

- No print was run in Firefox, Safari, Edge or Chrome (none on this machine): their brand lists, their lack of
  `userAgentData` and the Chromium version that first painted margin boxes (131) are documentation — UNVERIFIED.
- A browser that spoofs a `Chromium` brand without painting margin boxes would lift the guard.
- Polaris²'s One-Pager slide sheets (#738) are not on `main`. The sysmon HUD still prints on Chromium sheets and the
  installer builder's linked-worktree blind spot stands (ADR-0565's separate tasks; built with `SF_MPXJ_REF=163d1942…`).
- `test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis]` fails on this tree AND on
  `59ca3053` (`[20, 19]`): pre-existing.

## Traps this work paid for

- **A playwright route handler with a defaulted second parameter is called with `(route, request)`** — the request
  overwrote the closure's `rewrite`; build handlers with a factory.
- **Two prints of one page differ** (the sysmon HUD), and `/` differs even between two prints of the same tree (an
  animated shape): compare against a baseline from the same page, or an independent run of the old tree side by side.
- **A notice that inherits its ink inherits the page's** (the boot screen's grey): give a print-only notice its own.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
