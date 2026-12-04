# Handoff — 2026-12-03 (LODESTAR 2.4.0 — a bar's dates stand at the bar: the start date at its left end, the finish date at its right end, inside the bar where there is no room beside it, the name on its own; a text inside a bar takes the ink that contrasts best with it; the dates work split out of #738 at the operator's ruling 10 · ADR-0555 · v1.0.307)

> **A feature pull request beside the AUDIT-2026-09-23 campaign.** The operator's ask of 2026-12-01, item 1 — a task's
> start date left of its bar "or at the very worst inside the bar", in a colour that contrasts with the bar — was built
> on #738 in stages (D1, D1b, D1c), in other containers. On 2026-12-03 the operator ruled "Split dates out": this
> session cut `claude/zealous-hamilton-4ldkzt` from `main` @ `2fe49955` (#743), brought the 37 dates files over, proved
> the split, re-measured the stages' figures on this branch and closed the unit out as LODESTAR 2.4.0.
> The campaign's open disclosures are carried UNCHANGED in the archived 2026-10-01 handoff and
> `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — draft pull request #744 from `claude/zealous-hamilton-4ldkzt`; the
OPERATOR merges. Highest ADR on disk **ADR-0555**. Version **1.0.307**; LODESTAR **2.4.0** (no 2.3 was ever released).
Whether any of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API this session, 2026-12-03):** #743 (ADR-0554, the Path Analysis page's two
decimals, v1.0.306) squash-merged by the operator 2026-12-03 14:35:37Z as `2fe49955` (parent `7c8a5c77`), its tree
`ad2620e1` identical to its green head `1f40535c`'s (CI #2087, installer-smoke #872: success); `main`'s CI #2088 and
installer-smoke #873 for `2fe49955`: success. The operator's rulings 6–11 of 2026-12-03 are written on #738, in
`docs/STATE/lodestar-2.4-build/CONTRACT.md`: ruling 9, "Shelve it" — the 2.3 unit on
`claude/lodestar-app-updates-q4xos3` is shelved and **no LODESTAR 2.3 was ever released**; ruling 10, "Split dates
out" — the dates ship as this pull request, LODESTAR 2.4.0, and #738 continues as the native-`.mpp` unit, LODESTAR
**2.5.0**. Asked which model to use (ADR-0240), the operator answered: the strongest available one, for the lead and
every agent. Still open: #738 (`claude/nice-fermi-vwsjau`, a WIP draft; read again 2026-12-04 00:34Z: head `4838ff34`
of 00:09Z, documents only — its session-4 hand-off, corrected to say that this branch's third commit was an unfinished
snapshot; it has not merged `main` @ `2fe49955` (41 commits ahead, 1 behind) and adds no ADR or version of its own:
its tree holds ADR-0553 as its highest, v1.0.305 and LODESTAR 2.2.2).

**How the close-out ran.** The stop hook forced a snapshot commit, `b09bcf17` (2026-12-03 23:55Z), while the
close-out's first writer was at work; its CI run (#2091) could not be green, its nine installers still embedding the
1.0.306 wheel (`floor` and both `test` jobs: the four embedded-wheel checks, nothing else). A container restart at
about 2026-12-04 00:08Z then ended that writer (in its fourth task of six), the re-measurement (its notes complete,
never reported) and the compatibility probe (nothing left); the auditor and the gate had not started. The disk
survived, and the work was recovered from the running notes on it. A second snapshot, `0e2dd346` (2026-12-04 00:59Z),
carries the nine installers regenerated from the 1.0.307 wheel (the four checks: 4 failed → 4 passed here) and these
documents half-written. The work was finished in the order the orchestration script holds: a compatibility probe
beside a writer for the measured sections, a second writer for the cross-version sentences, two independent audits,
the lead's review, the last rebuild (archive, wheel, nine installers) and the full gate.

## What landed

* **The layout** (`reports/onepager.py`, `reports/onepager_compare.py`). A bar's start date, finish date and name are
  three texts (`place_runs`). Each date stands BESIDE the bar at its own end (`DATE_GAP`, 5 pt off), else INSIDE the
  bar at that end (`DATE_PAD`, 2 pt in; a solid bar only), and the name is then placed alone, by 2.2's order. Where a
  date has no place the item keeps 2.2's ONE label, `Name (start – finish)` — beside the bar (right, then left) or on
  a line of its own, **never inside the bar** (the operator's ruling 5). A milestone keeps `Name (m/d/yy)`. On Compare
  the dates are the CURRENT shape's; a REMOVED row shows its prior dates. The data-date line breaks at a date as at a
  label, and a logic link counts a date as a name.
* **The five painters** — the two POLARIS² pages, the LODESTAR studio, PowerPoint, PDF (`web/onepager*.py`, three
  scripts and four style sheets under `web/static/`, `reports/pptx.py`, `reports/pdf.py`). The new texts are
  `Start date: <name>` / `Finish date: <name>` in PowerPoint, `% Start date: …` / `% Finish date: …` in the PDF,
  `lss-start-date` / `lss-finish-date` in the studio and `op-start-date` / `op-finish-date` on the pages.
* **The ink.** A text inside a bar takes whichever of three inks — the view's label ink, white, a darkest ink —
  contrasts best with the bar's fill (`reports/pptx.py::contrast_ink`; tokens `--lane-N-ink`, `--viz-N-contrast`,
  `--ink-darkest`). `tests/web/test_onepager_bar_ink.py` recomputes every pair and names any under 4.5:1.
* **One switch.** `reports.onepager.DATE_RUNS = False` is 2.2's slide — layout, painters and colours.
* **The oracle** (`tests/reports/page_space_oracle.py`) judges the date runs: twelve new fault kinds (38 fault kinds
  and 11 advisory kinds in all). 23 test files moved with the work; three are new (`test_onepager_date_runs.py`,
  `test_onepager_date_run_rules.py`, `test_onepager_bar_ink.py`).
* **The number.** LODESTAR 2.4.0 (`web/lodestar_shell.py`, `lodestar/README.md`, two pins moved red first);
  `lodestar/LODESTAR.pyz` rebuilt (1,275,244 bytes, 54 members — `main`'s member list); v1.0.307, the wheel and the nine
  installers rebuilt last. The record format is untouched: `reports/session_payload.py` is `main`'s file, format 2.
* **Documents.** `lodestar/README.md`, `docs/USER-GUIDE.md` §12c and `docs/DESIGN-SYSTEM.md` §7c still described
  2.2's one label; each now says what 2.4 draws. The README and the guide's LODESTAR section (the one after 12c)
  also say what happens across versions, each sentence from a run of the real archives (Verified, "Across
  versions"): 2.2 and 2.4 restore each other's exports and each draws the slide its own way; 2.1 does with a 2.4
  export what it does with a 2.2 one; the Desktop shortcut is made once for each place the archive is kept. ADR-0555.

## Measured

Over the seeded population, 648 slides (324 Timeline + 324 Compare). Re-derived on this branch by two instruments —
**M**, an independent re-measurement on the frozen transfer commit `5038c56d`, and **W**, the close-out's own count on
the checkout — unless a line says *carried*: read in the stages' notes on #738, not re-derived. ADR-0555's table has
every row, the stages' value beside this branch's.

* **Rows drawn** 16,813 (`main`) → **16,637** (Timeline 7,649, Compare 8,988); **label size**, median / mean, 8.72 /
  9.03 → **9.14 / 9.22 pt**; slides with rows left off / rows left off 36 / 682 → **37 / 678**; slides at the 14-pt
  cap / below 5.0 pt / at the 3.4-pt emergency size 195 / 126 / 64 → **209 / 122 / 65** (W, M; counted again from the
  exported decks).
* **13,183 bars: 12,158 (92.2 %) draw three runs and 1,025 (7.8 %) keep 2.2's one label** — Timeline 363 = left 332 /
  right 26 / a line of its own 5; Compare 662 = 252 / 263 / 147; **none inside its bar** (W, M).
* **Start date beside / inside its bar 11,331 / 827; finish date 10,437 / 1,721** (W, M; decks and PDFs). The stages'
  notes say 11,332 / 826 and 10,436 / 1,722: D1's first build, which is on no commit (*carried*).
* **Oracle** over the 648 layouts: 0 faults, 719 advisories; `main` 0 / 708 (W, M).
* **`DATE_AIR` = 0.0**, set in memory: the oracle names 2 slides (a date nearer another item's shape than its own
  bar). With 2.0 it names none, at 15 more rows and one more row left off; no further slide falls to the emergency
  size — the stages' "one more emergency slide" was D1's build (*carried*). **The name's air** alone costs 23 rows on
  27 slides; the stages' "+25 rows on 28 slides" compared two builds (*carried*) (W).
* **The switch off is `main`:** 648 layouts equal once the eleven `ADDED_2_4` names are removed (M; and the
  repository's own two tests on the checkout, 2 passed); 3,240 exported files, five per slide, equal byte for byte (M
  on `5038c56d`; again at the close-out on the checkout's sources). The comparison can fail: the switch ON differs on
  613 slides and 3,065 files. *Carried:* the browser's DOM (432 slide-views, 200,440 elements, 0 differences), the
  Excel export and the windowed slides.
* **Ink inside a bar:** the exports' lowest ratio is 4.78 (white on `8C6D46`; 4,506 texts, none under 4.5) (M). Per
  view, from the token sheets: LODESTAR Bright and print 4.85, Dark 7.11, Contrast 8.37, Console 7.07; POLARIS²
  daylight 4.78, console 5.73, apollo 7.89, jarvis 5.17 (W). 2.2's white leaves 645 exported texts under 4.5.
* **Layout time: about +14 % against `main`** (first layout +14.4 %, re-layout +13.6 %; about 46 ms against 41 ms a
  slide here), approximate, within a few points (M). The stages' "+9.5 %, then +4 %" cannot be measured apart any
  more (*carried*).

## Verified

* **The split is exactly the dates work.** On #738, `git diff 639840f 3262dfc` is 37 files plus the archive (14 under
  `src/`, 23 under `tests/`); none of the 37 changed on #738 after `3262dfc` or on `main` since `78685917`; the patch
  hashes alike both ways (sha-256 `b8bef34e…1433b6`); no file of the 37 names anything of #738's stage A.
* **Red first.** The dates' non-browser test modules against `main`'s untouched `src`: 228 failed, 482 passed, 4
  errors. LODESTAR's two version pins failed on 2.2.2 before the number moved.
* **The stand-alone battery, on the frozen transfer commit `5038c56d`** (a detached worktree, while the checkout was
  being edited): `tests/reports` 1,677 passed, 2 failed; `tests/lodestar` 462 passed; `tests/web/test_onepager*.py`
  319 passed, 2 failed; `tests/guards` with the transaction-log and state-document guards 480 passed, 2 skipped —
  2,938 passed, 4 failed, 2 skipped. The four failures are this container's, red on `main`'s `src` here too:
  `test_pdf_export.py`'s two pdfdetach tests (this image's `pdfdetach` refuses `-saveall` and quotes names) and
  `test_onepager_caption_browser.py` `[3]` / `[40]` (the caption box 0.52 px over the last band). CI is not "green on
  all four": its browser job passes the caption pair (on `main` and on `a9ff8845`), and no CI job runs the pdfdetach
  pair — poppler is not installed there, and the `test` and `floor` jobs skip it.
* **CI on `a9ff8845`** (CI #2089, before the close-out's documents): `cui-guard`, the three Python 3.10 jobs and the
  browser job succeeded; `floor` and `test (3.13)` failed on the same four tests (4 failed, 7,726 passed, 605 skipped,
  104 xfailed) — DOC-014, the wheel's lockstep and the two state-document guards, all the close-out's own checks;
  `test (3.11)` was cancelled by the next push.
* **The clone's converter pin.** A depth-1 fetch of the pin `163d1942` into this clone made it a shallow boundary and
  turned `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` red here, three cases. Fixed
  2026-12-04 00:15Z by deepening the fetch to depth 2 (3 failed → 3 passed). CI's own clone was never affected.
* **Across versions** (2026-12-04). The archives of 2.1.0, of `main`'s 2.2.2 and of this branch's 2.4.0 were started
  as programs and driven over HTTP by two instruments: **P**, the compatibility probe, on two seven-row lists (read
  in its logs, not run again), and **X**, the second writer's own run, on a seeded list of 180 rows and one of 750.
  2.2.2 and 2.4.0 write a byte-identical record for the same slide (X: 8 decks, 8 PDFs) — format 1 or 2, no layout
  and no version in it. Each restored the other's twelve exports of each list (X: 48 restores; P: 12 of 12 each way,
  and with 2.2.0 and 2.2.1): every item, link and risk came back, the layout was the RESTORING program's own and its
  re-exports were its own bytes — 2.4.0 sets the dates at the bar on 2.2's slide, 2.2.2 one label on 2.4's. At 750
  rows the two leave different numbers of rows off the same list (Timeline 278 against 284; Compare 307 against 318,
  and 425 against 426 without Unique IDs), and the Excel export's Notes sheet, which names them, differs; its restore
  sheets do not. The 2.1.0 program gave one reply and one layout for a 2.2.2 file and its 2.4.0 twin, all twelve
  kinds (X, P). The comparison can fail: a deck with its title changed is told apart, by both programs. The Desktop
  shortcut, on Linux, is made once per archive PATH: 2.4.0 started from another folder made a deleted shortcut
  again, pointing at itself; put in the old file's place it wrote nothing (X, 25 checks; P). LibreOffice 26.2.7.3
  on this branch's decks is CI's reading (the browser job on `a9ff8845`: the interop module, 19 passed). The archive
  holds no README, so these sentences leave it current (`build_lodestar.py --check`).
@@GATE@@

## Deliberately NOT done, UNVERIFIED, next

* NOT done (ADR-0555): the oracle's reading of the completion check (G21; timeline-056, identical on `main`);
  compare-058's line of its own (2.2's semantics); the attack's scratch checkers as gates; any new control; anything
  of the native-`.mpp` unit or of the shelved 2.3 unit. Wording left as it is in `src/` — eleven places, each read
  again on 2026-12-04 and listed in ADR-0555's Consequences: two notes a reader sees on a windowed slide that still
  say "label" (`reports/onepager.py:3209`, `reports/onepager_compare.py:1536-1537`) and the docstrings above them
  (`:3102`, `:1394-1395`); six comments (`reports/onepager_links.py:267-268`, `web/static/onepager_links.js:5-6`,
  `reports/onepager.py:2140-2141` and `:7-8`, `web/static/lodestar_tokens.css:1`, `reports/pptx.py:193`); one test
  docstring (`tests/lodestar/test_lodestar_py310.py:7`). None changes what is drawn; an edit under `src/` makes the
  wheel and the installers stale, so they go with the next change that rebuilds them.
* UNVERIFIED: real PowerPoint, real Acrobat, real Calibri (every render here is LibreOffice 24.2, Chromium, and
  Carlito / IBM Plex / Helvetica metrics); Windows and macOS browsers; Python 3.10 on Windows and macOS (CI's
  `lodestar-py310` job; Linux only here); the two pdfdetach tests against a real poppler (no CI job installs it and
  this image's wrapper refuses to save — true of `main` too); the switch off in a browser, the Excel export and the
  windowed slides (the stages' findings, carried); the ink as a browser paints it (the per-view figures are computed
  from the token sheets); the stages' mutation battery (not run again here); every figure of D1's first build; the
  layout cost closer than "about +14 %".
* UNVERIFIED across versions, each with what would settle it (ADR-0555 has the detail; the README says nothing of
  the first two): **a 2.4.0 export re-saved by Microsoft PowerPoint, Excel or a PDF editor** — the operator's check
  of 2026-10-02 predates the date text boxes; save a 2.4.0 PowerPoint export in PowerPoint and drop it on **Restore
  a slide** in 2.4.0 and in 2.2. **A browser tab left open from 2.2 once 2.4.0 answers at its address** (both try
  port 47810 first) — the probe's replay drew 2.4's slide with no date at any bar; it was never run live: start 2.2,
  load a list, stop it, start 2.4.0, load the list again, click a page tab in the tab left open, then reload it.
  **The Desktop shortcut on Windows and macOS** — only Linux's writer was run; run the same sequence on each.
  Also not run: LibreOffice's interactive *Save As*; a real schedule's list; a POLARIS² One-Pager export restored in
  LODESTAR.
* Next: the operator merges #744 or not. Then #738 merges `main`, is retitled as the native-`.mpp` unit (LODESTAR
  2.5.0), drops every "format 3" reservation (ruling 9) and takes the bridge's R10 fix — its own hand-off is
  `docs/STATE/lodestar-2.4-build/NEXT-SESSION.md` on that branch, which at `4838ff34` still calls this close-out
  unfinished and still prescribes the depth-1 fetch of the pin (fetch it at depth 2, as was done here, or into a
  scratch repository, as the kickoff's twelfth section says). ADR-0554's README sentence about driving slack on the
  slide goes with 2.5.0. Then the campaign's queue, as the archived 2026-10-01 handoff and
  `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
