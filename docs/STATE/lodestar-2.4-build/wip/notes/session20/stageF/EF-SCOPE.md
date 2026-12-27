# EF-SCOPE — what stages E and F still owe before PR #738 (LODESTAR 2.5.0) may merge, and how big each piece is

Written by STAGE-EF-SCOPE (read-only), 2026-12-18. Tree: `/home/user/b738` @ `781091f` (lanes P, R1+R2 and DD carried; R3+R4
and the icon NOT carried). `origin/main` = `16368b22` (fetched; it is an ancestor of HEAD). Open PRs (REST API): #748 (ready),
#750, #751, #752, #753 (drafts), #738 (draft).

**How each status was checked.** "TREE" = grep or a small `python -c` on 781091f, and the result is quoted. "NOTES" = the id was
traced through `session16` … `session20` notes, rulings and RETURNs; no later passage closes it, but the tree was not probed.
"UNCHECKED" = not verified by this agent. Everything the stage-F drafter (`STAGE-E-BACKLOG.md`, `README-CHANGES.md`,
`VERSION-PLAN.md`) wrote is treated as testimony. Where I re-checked it, I say so.

---

## (a) What stages E and F are DEFINED to be

**Stage E**
- `CONTRACT.md:1039`: "| E | — this unit | whole-unit attack: parity, Law 1, the rendered studio, exports through LibreOffice /
  poppler / the released archives (2.2.x and 2.4.0) | every finding with a reproducer; fixes red first |"
- `docs/adr/0564-…measured.md:59-60` (the binding process rule): "Other TEETH and TEXT findings go to a costed backlog, fixed
  once per stage in stage E. A survivor is dismissed only when it is shown to be equivalent, or unreachable on real inputs."
  And `:57-58`: "A survivor of those guards [LAW 1, LAW 2, numbers] reopens the stage like a PRODUCT finding."
- `session15/LEAD-RULINGS-A181.md:314` (R-89): "… DD (R-88) after C' as well. The TEETH / TEXT backlog ONCE, last."
- `session15/LEAD-RULINGS-A181.md:349` (R-91): "STAGE E's RE-CHECK IS COMPLETE: 21 of 21 areas, 335 lines". The attack half of
  stage E is therefore DONE. Its nine PRODUCT findings went to lanes S, P, X, R and DD. What stage E still owes is the costed
  TEETH / TEXT backlog. R-91 :371-372 sent two TEETH "to the fix round" rather than to the backlog, and they are listed below.

**Stage F**
- `CONTRACT.md:1040`: "| F | lead — this unit | close-out, in the order of the list below: versions, archive, gate in chunks,
  README / USER-GUIDE / DESIGN-SYSTEM, the ADR, the state documents …, wheel + nine installers LAST, push, draft PR |"
- `CONTRACT.md:1042-1074`, "What stage F owes at close-out":
  1. the version, 2.5.0, with its pins moved by name;
  2. ADR-0554's sentence in LODESTAR's README;
  3. the README's other owed sentences: released 2.2.x / 2.4.0 on a 2.5 export, the 64 MB `.mpp` cap, the private folder, a
     stopped LODESTAR, a console closed outright, G38-G50; "The USER-GUIDE and DESIGN-SYSTEM follow";
  3a. the product's UTF-16 defect, reported in the ADR and the PR;
  4. the archive rebuilt and checked on Python 3.10, and the gate in chunks;
  5. "**The ADR** (the next free number) folds this file in — every flag, what fell on each attack, every UNVERIFIED — and the
     state documents move with it";
  6. the wheel and the nine installers LAST.
- `NEXT-SESSION.md:475-489` adds to that list: README :116 [now :139] Python-only is false for a `.mpp`; B7's console note;
  B5's released-reader table; the caps (64 MB, 200,000 tasks, 5,000,000 elements); the stale `LAYER_ORDER` comment;
  `VERSION`; the product version above `main`'s; the next free ADR; the wheel and installers last; and LESSONS candidates.
- `session19/NEXT-LEAD-PROMPT.md:53-54`: "Stage E backlog, stage F (ADRs: P, R, DD, RS, CONV, icon; README limits; LESSONS;
  VERSION 2.5.0)", then deliver.
- `CONTRACT.md:1` and `STAGE-RULES.md:1` are marked "WORKING FILE: … deleted at close-out"; `NEXT-SESSION.md:1` says the same.
- `docs/adr/0564:82` (decision 8): "One ADR per merged PR from now on."

---

## (b) Every open item, grouped

Legend: **where** = src / tests-only / text (docs or ADR) / build. **Size**: S < 30 lines, M < 200 lines, L ≥ 200 lines.
**Model** follows ADR-0564 (CLAUDE.md "Which model does which job"):
- builder = Opus high;
- text- or tests-only fix = Sonnet 5.5 under the anti-weakening check;
- re-verify = Opus if `src/` or a LAW guard is touched, otherwise Sonnet;
- first verifier = Fable;
- second verifier = Fable on a numbers / LAW 1 stage, otherwise Opus;
- chores = Sonnet;
- lead = Opus, or the strongest model where the session's own work is parity, testimony or CUI.

### GROUP A — MUST be done before the operator's test build is cut
These items change `src/` or what the program shows. Every file in `tools/lodestar/build_lodestar.py` `MODULES` (37, TREE)
and the server's static files are LODESTAR.pyz bytes. **Any archive-member byte changed after the cut means the merged
LODESTAR.pyz is not the one the operator tested**, and that includes a comment-only change.

| id | item | files | where | size | model | status / how checked |
|---|---|---|---|---|---|---|
| A-1 (R34-1, -2, -3) | Carry in R3 + R4 (Compare headings per file, `Duration (d = 8 h)`, drawn-date bounds 0002-01-01…9998-12-31) after its tests-only loop. The loop covers T1 (7 survivors answering HTTP 500), T2-T6, and X1 (a src comment). | `reports/onepager.py`, `onepager_risks.py`, `web/onepager_actions.py`, `reports/session_payload.py` + 4 more (patch: 8 files); new `tests/lodestar/test_lodestar_drawn_dates.py`, `…compare_headings.py` | src | L (carry; the build is done) | loop: R34-FIX1 Sonnet → R34-RV1 Opus → R34-V2 FABLE; carry = lead | OPEN. TREE: `FIRST_DRAWN` is absent from `reports/onepager.py`. Disk: `$B/notes/R34-FIX1-RETURN.md` exists and `R34-RV1.md` is in progress; there is no R34-V2 yet |
| A-2 (ICON-1, ICON-2) | Carry in the compass icon. Fix ICON-V's 2 TEXT findings at carry-in: the README states the icon-cache premise as fact; the test docstring says "by size" where it fails by PIXELS. **Gated on A-5.** | `desktop_icon.py`, `web/static/lodestar.ico`, `LODESTAR-compass.*`, `tests/desktop/test_desktop_icon.py`, `lodestar/README.md` :160-175 | src | M | lead carry; ICON-B / ICON-V Opus already ran (R-189) | OPEN. TREE: not carried (`session20/wip/ICON-build-on-8771201d.patch`) |
| A-3 (STAGEF-018/-023/-024/-031/-049/-054/-128/-133) | `VERSION` "2.4.0" → "2.5.0". Re-pin BY NAME with a RE-DERIVED comment: `test_lodestar_surface_uid.py:669, :671` (and docstring :17) and `test_lodestar_launch.py:98`. README :224 "Version 2.5.0." (lockstep test `test_lodestar_pyz.py:1246-1252`). | `web/lodestar_shell.py:34` + 2 tests + README :224 | src | S | lead (src + pins: Opus re-verify) | OPEN. TREE: `VERSION = "2.4.0"` (:34); the pins read 2.4.0 at the lines named. R-80 (iii) (A181:112): "NO archive goes to the operator before it says 2.5.0" |
| A-4 (STAGEF-022/-047/-058/-060…-116 "rebuild" lines, ~40 of them) | Rebuild LODESTAR.pyz once after A-1 … A-3 (and after any A-R item ruled IN). Then `--check`, the `py310` module, and the delivery check `py -3 LODESTAR.pyz --version` printing 2.5.0. | `lodestar/LODESTAR.pyz` | build | S | lead | OPEN (it follows A-1 … A-3). The many STAGEF "rebuild needed" lines collapse into this one item |
| A-5 | **Operator question 1**: icon A (upright needle, N on the bezel) or B (tilted, N inside); default A. The preview was sent at 23:33Z / 23:42Z (R-190). The order says: show the preview, record yes / no before shipping. | — | operator | — | — | OPEN. NOTES: no answer is recorded in R-191 … R-193 |
| A-6 | **Operator questions 2, 3 and DD-5, and the default words**: (2) leave the in-page "✦ LODESTAR" / "Take a star fix" (ICON-3, default leave); (3) the duration heading on the slide moves K 2→3 on 3 of 58 files (R34-7, default keep); DD-5, the F-1 words re-asked with a screenshot (R-178 / A185:48); the "default words, the operator's to change at close-out" (C' notice R-90 :340, E8 restore words R-189, the Unclassified sentence A182:81, `RESTORED_SHADING`). Any non-default answer is a src change: ask WITH the icon preview, before the cut. | `web/lodestar_launch.py`, `lodestar_shell.py`, `reports/onepager.py`, `session_payload.py`, `lodestar_studio.py` (only if an answer is not the default) | operator → src | S each if changed | lead | OPEN |

**A-R — src backlog the lead must rule on NOW: either IN (before the cut) or OUT (a follow-up PR after merge, disclosed in
the ADR).** Each item touches an archive member.

| id | item | files | size | model | ruled? / how checked |
|---|---|---|---|---|---|
| OLD-2 (R-110 P1) | A POST with neither fetch metadata nor Origin switches the marking (LAW 1 door; IE 11 / Firefox < 70 UNVERIFIED) | `lodestar/server.py` | S-M | Opus build + Fable verify (LAW 1) | A182:188-190 sends it to BACKLOG, "named in the ADR if not done" → deferrable by the lead's ruling; drafted as ADR-0570 limit 11 |
| OLD-1 (R-110 H2) | The render is quadratic in a register cell's length (32,767 chars: 71 s) | `reports/onepager_risks.py` | M | Opus | A182:188 BACKLOG "named in the ADR if not done" → deferrable (ruled) |
| OLD-3 (R-96) | A record window that cannot be read restores with no window, and the page says nothing | `reports/session_payload.py` `_window` | S | Opus (NUMBERS-adjacent words) | NEEDS THE LEAD'S RULING. NOTES only |
| OLD-4 (R-93 N4) | A record's data date that is a JSON number silently means the computer's date | `session_payload.py` :1356-1363 | S | Opus + Fable re-verify (NUMBERS: the data date) | NEEDS THE LEAD'S RULING. The drafter read it open at :1356-1363 (not re-probed here) |
| OLD-5 (R-93 N3) | Risks upload answers 500 on a 400-digit figure; status UNVERIFIED | `onepager_risks.py` | S | measure first (Sonnet), then Opus | NEEDS THE LEAD'S RULING. UNCHECKED |
| OLD-7 + E-16-T1 | "1 items" / "1 rows" / "1 swimlanes" grammar; an Excel list's bytes are pinned to 2.4.0's | `web/onepager.py`, `reports/onepager.py`, `web/onepager_actions.py` | S | Opus | NEEDS THE LEAD'S RULING. TREE: `reports/onepager.py:1949, :4793` keep "1 swimlanes" by an earlier ruling (F2) |
| R-7 | `session_payload` echoes 20 characters of a record KEY | `session_payload.py` ~:541 | S | Opus | R-189: DISCLOSED (ADR-0570 limit 3) → deferrable (ruled) |
| R-8 | A workbook row of 4,301+ digits or a non-ASCII digit → HTTP 500 at three doors (A0923-IMP-005 strict xfail) | `reports/xlsx_read.py` `_row_number`; `tests/audit/test_audit_20260923_imp.py` | S | Opus | R-189: DISCLOSED → deferrable (ruled) |
| R-9 | A Compare record's file order depends on the carrier | `session_payload.py` | M | Opus | R-189: DISCLOSED (N-5) → deferrable (ruled) |
| R-10 | A 3,000-deep alt text restores 3 of 4 items with no word | `reports/pptx_read.py` | S | Opus | A185:144 → stage E backlog (NEEDS RULING: in or deferred) |
| R34-4 | `web/lodestar_actions.today_or` (unbounded `date.fromisoformat`) is dead | `web/lodestar_actions.py:915` | S | Sonnet / Opus re-verify | NEEDS RULING. Drafter: no caller; not re-probed |
| STAGEF-082/-085/-089/-098/-121 | `left_off_block` is dead code (and `left_off_notice` is used only by it) | `web/onepager.py:608, :647` | S | Sonnet / Opus re-verify | TREE: `left_off_block` has no caller in src (grep: only its def). NEEDS RULING (delete or keep) |
| P-7 | A 138-character guard CSS comment line | `web/static/lodestar_studio.css` | S | Sonnet | cosmetic. Defer unless other CSS bytes move anyway |
| E-07-F3, E-08-T3, E-09-F1, E-12-F4, E-13-X1, E-14-F6, E-21-T1 (src half) | src docstrings / comments / sentences that stage E's verifiers found false (no-fetch-metadata wording; D-P1 refusal text; "nothing of a fraction is cut"; the K-slides sentence under a window; the workbook Notes "left off … this workbook"; restore_payload's "a refusal leaves it as it was"; the rail words) | `lodestar/server.py`, `mpp_bridge.py`, `reports/onepager.py`, `session_payload.py`, `web/onepager_actions.py`, `web/lodestar_studio.py` | S each | Sonnet (text) / Opus re-verify (src) | NOTES: no later lane names them. E-12-F4 and E-13-X1 are PAGE / WORKBOOK words (what the program SHOWS), so they are real Group A items if IN. E-14-F6 may be moot after lane S (UNCHECKED) |
| OLD-9 | One-slide list on screens wider than ~1436 px (an older defect) | `web/static/lodestar_studio.css` | S | measure (Sonnet) first | NEEDS A MEASUREMENT on the final tree |
| X-2 | A process with a moved clock sweeps other processes' in-flight conversion folders in a shared /tmp | `lodestar/mpp_bridge.py` | S-M | Opus | NEEDS RULING (src: use the folder's own age) or a README limit only (B-1) |

### GROUP B — MUST be done before merge (documents true, ADRs, tests-only teeth, state docs, version pins)
None of these changes LODESTAR.pyz bytes. `lodestar/README.md` is not an archive member (TREE: it is absent from `MODULES`),
so it can follow the cut.

**B-DOC — user documents**

| id | item | files | where | size | model | status / how checked |
|---|---|---|---|---|---|---|
| STAGEF-026 | "**Python 3.10 or newer** — nothing else" is false for a `.mpp` (Java 17+, `mpxj/`) | `lodestar/README.md:139` | text | S | Opus writes (testimony), Sonnet allowed for pure text; verifier Opus | TREE: still at :139 |
| STAGEF-041 / -013 / E-03-F3 / E-07-F2 / -045 | "serves its pages only to this computer's own browser" is FALSE. Name the exposure in plain words; say what to turn off in Edge / Chrome | `lodestar/README.md:214`; `docs/USER-GUIDE.md` | text (LAW 1) | M | Opus + a verifier that reproduces each sentence | TREE: still at :214 |
| STAGEF-016 / E-08-T1 / CONTRACT D7 | "lists … live only in memory" — the bridge writes a temporary copy | `lodestar/README.md:216` | text (LAW 1) | S | Opus | TREE: still at :216 |
| STAGEF-002 / -009 / -027 / E-08-T2 / X-2 limit | The sweep removes only folders older than 300 s; SIGQUIT / SIGUSR1 act as hard kills; a console closed outright prints nothing; the moved-clock sweep | README | text | S | Opus | TREE: README has no "sweep", "300" or "console closed" (grep) |
| STAGEF-020 / -029 | The caps: 64 MB XML, 200,000 tasks, 5,000,000 elements | README | text | S | Opus; values re-read from src | TREE: no "64 MB" in README |
| STAGEF-006 / -019 | ADR-0554's verbatim sentence on two-decimal driving slack (CONTRACT :1050-1059; "never as −0.00" is G40's to make true) | README | text (NUMBERS) | S | Opus; the figures re-run or quoted as ADR-0554's | TREE: no "driving slack" in README |
| STAGEF-007 / -008 / -028 | What the released 2.2.1, 2.2.2 and 2.4.0 do with a 2.5 export of each kind. **Needs a RUN** of the three released archives on real exports from the final tree (B5's runs are testimony) | README | text + measurement | M | Sonnet runs the archives (a chore), Opus writes; VERSION-PLAN: never spell "2.2.0/2.2.1/2.2.2/2.1.0" (`test_lodestar_surface_uid.py:672`) | TREE: no "format 4" in README |
| STAGEF-R74 / -044 | Say that 2.5.0 ships WITHOUT ruling 16 (the delta basis), and ruling 18 (drag / hand-added items) is 2.6; list what was not built on purpose | README + umbrella ADR | text | S | Opus | TREE: no "delta" in README |
| STAGEF-001 + README-CHANGES §3 | A new "A schedule (.mpp or MS Project XML)" section: the converter pin and its limits, a restored slide's shading, UTF-8 only; the bridge's "Stated limitations" (`mpp_bridge.py:109`) | README | text | M | Opus | TREE: README has no ".mpp", "Java" or "mpxj" (grep empty) |
| README-CHANGES §5 | Lane R limits (headings per file, the d = 8 h heading, drawn-date bounds, record bounds). **Written after A-1 lands** | README | text | S | Opus | OPEN; depends on A-1 |
| STAGEF-055 | ZF-08: no focus ring on a date box's 4th Tab stop | README | text | S | Sonnet | UNCHECKED whether it still holds on the tree |
| STAGEF-087 / -123 / -134 | Stale shipped sentences: README :54 "but not the rows the slide left off", :105-106 "Print prints the slide alone"; USER-GUIDE :354 | README, `docs/USER-GUIDE.md` | text | S | Sonnet / Opus | TREE: the :54 and :105-106 text is still there (lines moved: "Print" text at :103-108) |
| CONV-3 | Root README :486: SF_MPXJ_HOME advice (LODESTAR refuses a non-identical folder) | `README.md:486` | text | S | Sonnet | NOTES (R-146); README-CHANGES §6 |
| B-UG | A USER-GUIDE paragraph for LODESTAR 2.5, plus POLARIS²'s user-visible changes carried by #738: the workbook / .docx header follows the marking (lane X), base.css print ink (JOIN), R4's shared-module refusals | `docs/USER-GUIDE.md` (~:354-370) | text | M | Opus | TREE: `git diff origin/main HEAD -- docs/USER-GUIDE.md` is EMPTY |
| B-DS | DESIGN-SYSTEM: check that 2.5's new tokens / marks are recorded (`lodestar_tokens.css` +37, `sf-themes.css` +12 vs main) | `docs/DESIGN-SYSTEM.md` | text | S | Sonnet | PARTLY DONE: DESIGN-SYSTEM is already +15 lines vs main; whether that is complete is UNCHECKED |

**B-ADR — decision records** (detail in (d))

| id | item | files | size | model |
|---|---|---|---|---|
| ADR-P (draft 0569) | Lane P + JOIN: fill `{{…}}` | `docs/adr/` | M (149-line draft) | lead Opus; verifier Fable spot-checks the LAW 1 figures |
| ADR-R (draft 0570) | Lane R R1-R4: fill `{{R34 …}}` after A-1 | `docs/adr/` | M-L (175) | same |
| ADR-DD (draft 0571) | Lane DD: fill the CI result | `docs/adr/` | M (130) | same (NUMBERS) |
| ADR-RS (draft 0572) | Lane RS | `docs/adr/` | S-M (64) | lead |
| ADR-CONV (draft 0573) | Lane CONV | `docs/adr/` | M (91) | lead |
| ADR-ICON (draft 0574) | The icon: fill after A-2 / A-5 | `docs/adr/` | M (89) | lead |
| ADR-UMB | **NOT DRAFTED.** The LODESTAR 2.5.0 unit ADR: folds CONTRACT.md in (CONTRACT :1071-1072) — stages A, B0-B11, C, D2, C', every G flag, what fell, every UNVERIFIED; G35's exception (STAGEF-005); ADR-0554's sentence; rulings 16 and 18; format 4; the UTF-16 defect (STAGEF-014/-021, 3a); the R-91 stage-E outcome | `docs/adr/` | **L** | lead Opus (testimony) + Opus verifier; Fable on the numbers it restates |
| ADR-S / ADR-X | **NOT DRAFTED.** Lane S (E-07-F1, E-07-T1, E-08-F1 PATH rule for gio / xdg-open, E-14-F1, E-14-F2: a restore lowering the marking) and lane X (`render_xlsx(marking=…)`: POLARIS's `web/app.py` workbook header / footer follow the session's marking, R-92). Either folded into ADR-UMB or written separately (X changes POLARIS behaviour: R-92 "the ADR says so") | `docs/adr/` | M each | lead Opus |
| ADR-AMD | Amendments named in the record: ADR-0545 "left off the slide, named below" ends with K slides (STAGEF-051); ADR-0554:67 "junction class" → Thanksgiving (E-11-F5); ADR-0556's LOCALAPPDATA paragraph stale (STAGEF-037). Recorded in ADR-UMB, or as an "Amended by" line on the merged ADR (lead's ruling) | `docs/adr/0545/0554/0556` | S each | lead |

**B-STATE — state docs, version, build**

| id | item | files | size | model | status |
|---|---|---|---|---|---|
| B-ST1 | HANDOFF: move the current section to the top of HANDOFF-ARCHIVE, write the new one (STATE-DOCS-DRAFT §1); highest ADR; version; ≤64 KB; one `# (prior)` | `docs/STATE/HANDOFF*.md` | M | lead writes; Sonnet chore for the move | OPEN. TREE: HANDOFF is 3,578 B, Highest ADR 0568 |
| B-ST2 | SESSION-LOG entry naming the highest ADR | `docs/STATE/SESSION-LOG.md` | S-M | lead | OPEN |
| B-ST3 | LESSONS-LEARNED Part VIII: the owed lessons (STAGEF-033/-036 asdict + Decimal; -046 docs-only correction; A182:395 one-container green; A183:155 Codex wait; A183:169 trial merge runs both sides; A184:148 quoted heredocs; R-190 read the predecessor's status first; R-193 "applies -3" false for the builder) | `docs/STATE/LESSONS-LEARNED.md` | M | lead | OPEN |
| B-ST4 | `NEXT-SESSION-PROMPT.md` closing line "Highest ADR N. Version V." (DOC-014 test) | `docs/STATE/NEXT-SESSION-PROMPT.md:870-871` | S | lead | OPEN. TREE: reads "Highest ADR 0568" |
| B-ST5 | pyproject 1.0.320 → the version above `main`'s on the day (1.0.321 if `main` has not moved; re-read at merge) | `pyproject.toml:23` | S | lead | OPEN. TREE: 1.0.320 on both |
| B-ST6 | Working files: fold CONTRACT.md into ADR-UMB and delete it; delete STAGE-RULES.md (STAGEF-003/-015), NEXT-SESSION.md, NEW-SESSION-PROMPT.md. The `wip/notes` tree (1,335 files) — keep, delete or move is a **lead ruling**. Keep `session19/CP-AUDIT/PLAN-APPROVED.md` reachable (the POLARIS GO session needs it). `pyproject.toml:326` names `…/session19/CP-AUDIT/**/*.md` in the format exclude and moves with any rename | `docs/STATE/lodestar-2.4-build/**`, `pyproject.toml:326` | S edits, needs a ruling | lead | OPEN. TREE: all four files exist; no test reads the folder (grep: only pyproject) |
| B-BLD | Wheel + nine installers LAST, from a clean tree, `SF_MPXJ_REF=163d1942…` (`git fetch --depth 2`, R-191); then the full gate in chunks; CI 12/12 on the head; wait for the Codex review before squash-merge (OLD-10, A183:155) | `installer/*` (9), wheel | build | S (mechanical, ~3 h CI) | lead |

**B-TEETH-LAW — tests-only teeth on LAW 1 / NUMBERS guards.** ADR-0564 :57-58 says a survivor of these guards reopens the
stage. **Run these BEFORE the cut**: a new witness can expose a PRODUCT defect, and that would force a re-cut.

| id | item | files | size | model | status / how checked |
|---|---|---|---|---|---|
| E-13-T1 | No test holds the done MARK on PDF pages 2..K of a Timeline deck | `tests/reports/test_onepager_deck_exports.py` / `test_lodestar_deck_page.py` | S | Sonnet fixer → Opus RV → Fable 2nd | NOTES: R-91 (A181:371) sent it "to the fix round, not the backlog"; no lane note in session16-20 takes it; tests have no "E-13" |
| E-15-T1 | No test pins the exporters' finished tone / done-mark ink to the lane's COLOUR (196 of 280 spans wrong under the mutant) | `tests/reports/test_onepager_deck_render.py`, `test_lodestar_deck_page.py` | S-M | same | NOTES: same as E-13-T1 (A181:372) |
| E-01-F1 | printguard's NUMERIC version compare unpinned (a string compare lifts the guard for Chromium 90-99) | `tests/web/test_print_guard_non_chromium_browser.py` | S | same | **TREE: OPEN.** The parametrize ids are edge-158, chrome-131, chromium-130, no-chromium-brand, no-brands (:395-403); no 9x case |
| E-01-F2 | "An exception keeps the guard" (fail-open catch) unpinned | same | S | same | NOTES |
| E-10-F1 | L-16 "half up" is a float product: a tie decided a day low | `tests/reports/test_onepager_progress_layout.py` | S | same (NUMBERS) | NOTES |
| E-10-F2 | A Compare slide shading from the PRIOR start (m7) passes everything | same + `page_space_population.py` | S-M | same | NOTES |
| E-10-F3 | The legend words "Shaded: work done through the Stop date" are pinned by no test | a test asserting `PROGRESS_LEGEND` | S | same | **TREE: OPEN.** `onepager.py:3297` holds the words; `grep -rln "work done through the Stop date" tests` is empty |
| E-11-F4 | `slack_cell`'s zero clause (Excel never −0.0) unpinned (m8 survives 1,069 tests) | `tests/reports/test_onepager_schedule_tables.py` | S | same (NUMBERS) | NOTES |
| E-12-F1 / F2 | Headline milestone / activity counts unpinned under a date window (POLARIS² Timeline; the LODESTAR HUD only at K = 1) | `tests/web/test_onepager_window_page.py`, `tests/lodestar/test_lodestar_deck_studio.py` | S each | same | NOTES |
| E-12-F3 | No test asserts the LODESTAR sheets are landscape (the tests pass `landscape=True` themselves) | `tests/lodestar/test_lodestar_deck_browser.py` / `print_sheets_browser.py` | S | same (LAW 1 print) | NOTES. TREE: `test_lodestar_progress_page.py:1122` passes `landscape=True` itself |
| E-07-T2 | Quit's stopped page framed Unclassified whatever the session's marking (LAW 1) | `tests/lodestar/test_lodestar_server.py` / `frame_browser.py` | S | same | NOTES |
| E-08-K1 | M44 (the hard timeout never fires) is caught only as an endless loop | `tests/lodestar/test_lodestar_mpp_bridge.py` | S | Sonnet → Opus | NOTES |
| JOIN-1 | No positive test reads the bars' print ink as black on white (pre-existing, also on `main`) | `tests/web/test_cui_marking_every_sheet_browser.py` | S | Sonnet → Opus → Fable | NOTES (R-152) |
| P-1 | W13's third check (the first link a pointer at the centre reaches) has no mutation twin | `tests/lodestar/test_lodestar_print_guard_browser.py` | S | Sonnet → Opus | NOTES (R-189) |
| P-6 | The `ps.printed()` harness ends with `emulate_media(media=None)`, which leaves print media | `test_lodestar_print_sheets_browser.py:206`, `test_lodestar_deck_browser.py:460` | S | Sonnet (measure first) → Opus | NOTES |

**B-TEETH-OTHER — tests-only TEETH / TEXT (ADR-0564 :59: "fixed once per stage in stage E").** These can follow the cut.
Deferring any of them needs the lead's ruling and an ADR line.

| id | item | files | size | model |
|---|---|---|---|---|
| P-2 | The "both" test name / docstring for four modules | `tests/guards/test_print_marking_ci_wiring.py:135-138` | S | Sonnet |
| P-3 | The wiring regex accepts a `::`-narrowed node id | same | S | Sonnet → Opus (LAW guard) |
| P-4 | "printguard FIRST" in the launch head is unpinned (**same file as A-3**: after A-3) | `tests/lodestar/test_lodestar_launch.py` | S | Sonnet |
| P-5 | Redundant / cosmetic guard declarations: witness each, or record it as equivalent | `test_lodestar_print_guard_browser.py` | M | Sonnet → Opus |
| R-1 | Nothing holds the REST pattern's chunk size `{1,256}` | `tests/reports/test_session_payload_bounds.py` | S | Sonnet |
| R-2 | The reader's `_MAX_PADDED_CELLS` edge is unpinned (20,000,001 vs 20,000,000) | `tests/reports/…` | S | Sonnet |
| R-3 | W15m docstring cites the scratch probe `probes/door_mem.py` | `test_session_payload_bounds.py:187` | S | Sonnet |
| R-5 | A15 is caught only as a hang (no per-test timeout). Measure first; may be deferred | `pyproject.toml` / tests | S | Sonnet |
| R-6 | Witnesses only in `test_lodestar_py310.py`: add in-process twins | `test_session_payload_bounds.py` | M | Sonnet |
| RS-1 / RS-2 | The settings-test docstring; the title case has no witness | `tests/lodestar/test_lodestar_restored_shading.py` | S | Sonnet |
| E-03-F1 | The re-fit observer is removable on this machine | `tests/web/test_onepager_deck_browser.py` | S | Sonnet → Opus |
| E-04-T1 / E-21-T1 (test half) / E-04-T2 / E-06-F2 | Test names / docstrings that are false | `test_lodestar_schedule_words.py`, `test_onepager_deck_browser.py` | S | Sonnet |
| E-17-F1 / E-18-F1 | The pristine-checkout comparisons cannot run any more | `tests/reports/test_onepager_date_runs.py`, `page_space_population.py` | M | Sonnet → Opus |
| E-18-F2 | No test reads a painted SHAPE on slide 2+ of a POLARIS² Compare deck | `tests/web/test_onepager_compare_browser.py` | S-M | Sonnet → Opus |
| E-18-F3 | Re-pin comment "no text under 5.0 pt" is false | `tests/web/test_onepager_page_space_browser.py` | S | Sonnet |
| E-19-T1 / E-19-X1 | The deck guard still ALLOWS the stage-Pa skip line; docstring | `tests/reports/test_onepager_deck.py` | S | Sonnet → Opus (census guard) |
| E-20-F2 / E-20-F3 | The swap bound times only the redirect; WEIGHT_BYTES comment | `tests/lodestar/test_lodestar_schedule_page.py`, `test_onepager_deck_layout.py` | S | Sonnet |
| E-09-F2 | The done_part "half-even tie" sentence (a test ledger + an audit doc) | `tests/guards/test_round_site_ledger.py` | S | Sonnet |
| STAGEF-030 | The stale `LAYER_ORDER` comment ("the undo log, which import[s] no web module") | `tests/web/test_monolith_split_contract.py:~136` | S | Sonnet | 
| WL-1 / WL-2 / WL-3 | The worklist's costed BACKLOG (`STAGE-E-WORKLIST.md:4856-4866`): locator noise in the non-Chromium guard test (30 min); empty-window hostile class test (10 min); 3 TEXT docstrings (5 min) | `tests/web/test_print_guard_non_chromium_browser.py` + G6 tests | S each | Sonnet |

STAGEF-030 was confirmed on the TREE: `web/lodestar_history.py:32` imports `schedule_forensics.web.lodestar_schedule`. The
L10 item of WL ("LODESTAR printed strips legible") is E-02-F1, which lane P took (session18 P-A2), so it is probably closed
(NOTES).

### GROUP C — MAY be deferred, with the reason and who ruled

| id | item | reason | ruled by |
|---|---|---|---|
| P-8 | POLARIS's print guard has no position force | POLARIS item after 2.5.0 | R-142 (lead) |
| P-9 | Other (0,0,1) `!important` properties blank the guard sheet | DISCLOSED as ADR-0569 limit 5 | **needs the lead's ruling** ("build only if the lead rules the family in") |
| CONV-1 / CONV-2 | `setup.sh` without `--release 17`; POLARIS runs the July converter | ONE POLARIS item from `main` after 2.5.0 | R-139, R-142, R-156, R-157 |
| CONV-4 | Measure an old-format .mpp's TimephasedData | no build | R-142 (2) |
| OLD-8 (worklist C2) | POLARIS² every-text contrast sweep (60 min) | POLARIS item | A179 R-67 / R-68 (**re-confirm**: the worklist lists it as BACKLOG) |
| E-03-F2 | Spanish banner "Clasificada" (`web/i18n.py:1008`, TREE: still there) | its own POLARIS PR after 2.5.0 | **the operator**, R-77 Q5 (A181:47) |
| R-4 | 3.1-3.6× per-byte scan cost outside strings | DISCLOSED (ADR-0570 limit 5) | R-192 |
| R-11 (Q7) / R-12 (Q14) | Dense restore sheet; the PDF / PPTX constant factor | BACKLOG | R-177 / R-185 (A185:34) |
| R-13 / R-14 | Design-doc arithmetic; the unreachable `pragma: no cover` | none (recorded) | R-189 / FIX4 |
| R34-5 | `test_onepager_caption_browser[3]/[40]` red locally | environment-only (Inter vs Liberation) per STAGE-RULES.md:24-26 | STAGE-RULES (CI's browser job is the judge) |
| R34-6 | The ruled over-refusals (year-1 / 9999 edges) | DISCLOSED (ADR-0570 limit 9) | R-180 Q9 / Q10 |
| DD-1 / DD-2 / DD-3 | K moves with the data date; a restore clears a typed date; the legend names an undrawn status date | DISCLOSED (ADR-0571) | R-192 (DD-V2). DD-3's "drop the legend entry" is a NUMBERS design question: **lead** |
| DD-4 | A mutant copy needs `tools/` and `.githooks` | process (brief template) | — |
| RS-3 / RS-4 | Notice below the first screen; the notice stays under a window | the operator's call, DISCLOSED | R-162 |
| OLD-6 | macOS 3.10 runs `osascript` by bare name | UNVERIFIED, no macOS host; README limit | **needs the lead's ruling** |
| X-1 | The .mpp "LODESTAR is stopping" flake (local only; CI's full suite did not show it) | hypothesis UNVERIFIED | R-192 says "Stage E: find the leaking test or disprove". **Deferring it needs the lead's ruling** |
| STAGEF-104 / -106 | Archive the logs by month; installers as release assets | "after 2.5 ships" | ADR-0564 decisions 8 and 10 |
| STAGEF-124 / -125 / -127 / -135 | Standing records (a dark-view sheet prints dark; textLength stretch on CI Chrome) | record in the ADR, cosmetic, UNVERIFIED on Edge | R-60 (2) |
| ruling 16 / ruling 18 | Delta basis; drag / hand-added items | not in 2.5.0 / "LODESTAR 2.6" | **the operator** (R-74; NEXT-SESSION.md:496) |
| worklist UNVER 282 / ATTACK 306 / RECORD 134 open lines | Never re-checked one by one; the check areas were (R-91) | must be CARRIED into the umbrella ADR's UNVERIFIED section (CONTRACT :1071), as an appendix or a summary | **needs the lead's ruling** on the form. UNCHECKED here |

Closed on the tree (QC-2 refutations of the "open" notes):
- STAGEF-102 / -105: no `*.orig` / `*.rej` is tracked, and `tests/guards/test_no_merge_leftovers.py` exists (TREE).
- STAGEF-010: `main` is merged; `origin/main` is an ancestor of HEAD (TREE).
- STAGEF-035: "no status column" words exist at `lodestar_studio.py:1543, :1844` (TREE). Whether they are exactly B11's owed
  words is UNCHECKED.
- STAGEF-014 / -021 (UTF-16): `importers/mspdi.py:292-298` (ADR-0550) handles expat's UTF-16 sniff for the DTD guard. Whether
  "Café" still garbles is UNCHECKED. It is a report-only item: put it in ADR-UMB with the re-run of `probe_s19.py`.

---

## (c) Counts

| group | items |
|---|---|
| A — before the test build (A-1 … A-6) | **6** |
| A-R — src backlog needing an IN / OUT ruling before the cut | **16 rows** (22 ids) |
| B-DOC | **15** |
| B-ADR | **10** (6 drafts + umbrella + S/X + amendments) |
| B-STATE (incl. build / CI) | **7** |
| B-TEETH-LAW | **16** |
| B-TEETH-OTHER | **20 rows** (~30 ids) |
| C — deferrable | **21 rows** (8 of them need a lead or operator ruling) |
| **Total** | **111 rows** |

**SRC-CHANGE items, first.** Each would invalidate a test build cut before it.
1. A-1, the R3+R4 carry (L; its loop is still running).
2. A-2, the icon carry (M; gated on operator Q1).
3. A-3, VERSION 2.5.0 (S).
4. A-4, the pyz rebuild.
5. A-6, any non-default operator answer.
6. Every A-R item ruled IN: OLD-1, OLD-2, OLD-3, OLD-4, OLD-5, OLD-7/E-16-T1, R-7, R-8, R-9, R-10, R34-4, the `left_off_block`
   deletion, P-7, the src TEXT set (E-07-F3, E-08-T3, E-09-F1, E-12-F4, E-13-X1, E-14-F6, E-21-T1), OLD-9, and X-2.

Only items 1-4 are certain. The rest depend on the lead's ruling.

---

## (d) ADRs owed for #738

TREE: `git diff --name-status origin/main HEAD -- docs/adr` is EMPTY. The highest ADR on disk is 0568. 0558, 0560, 0561 and
0562 are claimed by open PRs #748, #752, #753 and #751; the PR titles confirm 0560, 0561 and 0562. The next free number is
0569.

| ADR | must cover | evidence lives in |
|---|---|---|
| **UMB — LODESTAR 2.5.0, the native-.mpp unit** (NOT DRAFTED, L) | CONTRACT.md folded in: D2-D7, the G flags (G1-G51), rulings 1-18 verbatim, the 11 QC-3 assumptions (CONTRACT :1076-1090) and what fell, the UNVERIFIED list (:1092-1123). Stages A, B0-B11, C, D2. C' (shading vs work stoppage, R-80 / R-86 / R-90, the default notice words). G35's rounding exception (STAGEF-005). ADR-0554's slack sentence. Format 4 and the released readers' behaviour. Rulings 16 / 18 not in 2.5.0. The UTF-16 report. The R-91 stage-E count (306 HOLD / 11 FAIL / 9 PRODUCT) and the worklist's UNVER / ATTACK / RECORD carry. STAGEF-051's ADR-0545 amendment. The POLARIS² release consequences (STAGEF-057). | `CONTRACT.md`, `NEXT-SESSION.md`, `session5`-`session14` notes, `session15/LEAD-RULINGS-A181.md` (R-74 … R-91), `session15/worklist/STAGE-E-WORKLIST.md` + `worklist.json`, `session15/verify/E-*-RETURN.md` |
| **S — server / start-up / restore** (NOT DRAFTED, M; may fold into UMB) | E-07-F1 (WebSocket / foreign page), E-07-T1 (the listening address pinned), E-08-F1 (gio / xdg-open by the bridge's PATH rule; the `test_txlog_law1` census moved by name), E-14-F1 (the date read before the session), E-14-F2 (the restore sentence on the landed page; whether a file may LOWER the marking), E-06-F1, W1 (BROWSER no longer read; Upgrade → 403), OLD-6 | `session16/lanes/LS.md`, `session16/verify/LS-*.md`, A181 R-93, A182 |
| **X — exports follow the session's marking** (NOT DRAFTED, M) | `render_xlsx(marking=None)` keeps today's bytes; an UNCLASSIFIED session's POLARIS and LODESTAR workbook / .docx header and footer change; ADR-0113's words stand; R-82 / A182:133 over-marking recorded | `session16/lanes/LX.md`, A181 R-92 |
| 0569-draft (P + JOIN) | as drafted, plus the JOIN base.css split (R-151 / R-152; draft :131-134) | the draft; session18 / 20 lane P notes |
| 0570-draft (R1-R4) | fill `{{R34}}` from A-1's loop; X2: the four shared POLARIS modules | the draft; `$B/notes/R34-*.md` |
| 0571-draft (DD) | fill CI; amends ADR-0541 §1 | the draft |
| 0572-draft (RS), 0573-draft (CONV) | as drafted (the lead may swap their order) | the drafts |
| 0574-draft (icon) | fill after A-2 / A-5; amends ADR-0541 §6-7 | the draft |
| amendments | ADR-0545 (STAGEF-051), ADR-0554:67 (E-11-F5), ADR-0556 LOCALAPPDATA paragraph (STAGEF-037) | worklist lines 5942, 5989; `E-11-v1.json` |

**Required, or only intended?**
- **The tests require none.** `tests/test_state_docs.py` checks only:
  - ADR numbers are unique (:43);
  - the HIGHEST ADR on disk appears in HANDOFF (:77) and SESSION-LOG (:93);
  - the version is pinned in HANDOFF (:110);
  - HANDOFF stays small (:141).
  - DOC-014 (`tests/audit/test_audit_20260923_doc.py:990`) pins "Highest ADR N. Version V." in NEXT-SESSION-PROMPT.
  - With zero new ADRs all of these stay green on 0568. Adding ADRs only obliges the three docs to name the new highest.
- **The rules require at least one.**
  - `docs/adr/0564:82` (operator-approved): "One ADR per merged PR from now on."
  - CLAUDE.md:396: "one ADR per significant decision".
  - CONTRACT.md:1071-1072 (the plan): "The ADR … folds this file in". Since CONTRACT.md:1 says it is "folded into the ADR and
    deleted at close-out", deleting it without ADR-UMB would lose the record.
  - R-74 (A181:13, :19) obliges "stage F's ADR … say[s] in words" that ruling 16 is not in 2.5.0.
  - R-92 (A181:394) obliges "the ADR says so" for X.
  - A182:188 obliges H2 / P1 to be "named in the ADR if not done".
  - So ONE ADR is rule-required. The per-lane split (6 drafts + UMB + S + X) is the record's intent: NEXT-LEAD-PROMPT :53
    names the six. The lead may legally merge the six lanes into fewer ADRs; covering the content is required.

---

## (e) Work packages (at most 6; two at a time, disjoint files)

| WP | contents | files owned | verifier | runs with |
|---|---|---|---|---|
| **WP-1 SRC FREEZE** (lead, serial) | A-1 (finish the R34 loop → carry), A-2 (after A-5), A-3, the A-R items ruled IN, A-4. Local statics + touched tests. CI 12/12. **Then cut the test build** (zip LODESTAR.pyz + mpxj/ + SHA256, PowerShell steps, `py -3 LODESTAR.pyz --shortcut`) | `src/**`, R34 / icon / version tests, `lodestar/README.md` :160-175 and :224 only, `lodestar/LODESTAR.pyz` | R34-V2 FABLE (in loop); the lead's carry-in gate; CI | WP-2 |
| **WP-2 LAW / NUMBERS TEETH** (B-TEETH-LAW, 16) | witnesses for E-13-T1, E-15-T1, E-01-F1/F2, E-10-F1-F3, E-11-F4, E-12-F1-F3, E-07-T2, E-08-K1, JOIN-1, P-1, P-6. Must finish before the cut: a PRODUCT finding here reopens WP-1 | `tests/web/test_print_guard_non_chromium_browser.py`, `tests/reports/test_onepager_{deck_exports,deck_render,progress_layout,schedule_tables}.py`, `tests/web/test_onepager_window_page.py`, `tests/lodestar/test_lodestar_{deck_studio,deck_browser,print_sheets_browser,print_guard_browser,server,mpp_bridge}.py`, `tests/web/test_cui_marking_every_sheet_browser.py` — **not** any R34 test file | Sonnet fixer (anti-weakening) → Opus re-verify → **Fable second verifier** (LAW 1 / numbers) | WP-1 |
| **WP-3 OTHER TEETH / TEXT** (B-TEETH-OTHER, 20 rows) | after the cut. P-4 waits for A-3 (same file) | `tests/guards/test_print_marking_ci_wiring.py`, `test_session_payload_bounds.py`, `test_lodestar_restored_shading.py`, `test_lodestar_launch.py`, `test_onepager_deck_browser.py`, `test_onepager_date_runs.py`, `page_space_population.py`, `test_onepager_compare_browser.py`, `test_onepager_page_space_browser.py`, `test_onepager_deck.py`, `test_lodestar_schedule_page.py`, `test_onepager_deck_layout.py`, `test_round_site_ledger.py`, `test_monolith_split_contract.py`, `test_lodestar_schedule_words.py` | Sonnet fixer → Sonnet re-verify (Opus for P-3, P-5, E-17/18, E-19: guards) | WP-4 |
| **WP-4 USER DOCS** (B-DOC, 15) | `lodestar/README.md` (except WP-1's lines), root `README.md:486`, `docs/USER-GUIDE.md`, `docs/DESIGN-SYSTEM.md`; includes the RUN of released 2.2.1 / 2.2.2 / 2.4.0 on final 2.5 exports | the four docs | Opus writer; an Opus verifier re-derives every sentence from the tree (renders or runs; QC-1) | WP-3 or WP-5 |
| **WP-5 ADRs** (B-ADR, 10) | finalize 0569-0574; write UMB (+ S, X, or folded); amendments; fold CONTRACT.md | `docs/adr/**` | lead Opus writes; an Opus verifier; Fable spot-checks the numbers / LAW 1 claims | WP-4 (they cite each other: one consistency read at the end) |
| **WP-6 CLOSE** (lead, serial, last) | B-ST1 … B-ST6 (state docs, LESSONS, NEXT-SESSION-PROMPT, pyproject version, working files), B-BLD (wheel + nine installers LAST, the gate in chunks, CI 12/12, the Codex wait). Merge only after the operator's test passes | `docs/STATE/**`, `pyproject.toml`, `installer/*`, the build folder | lead; Sonnet chores; the full gate + CI | alone |

Order: **WP-1 ∥ WP-2 → cut + deliver → (operator tests) ∥ (WP-3 ∥ WP-4) → WP-5 (∥ the tail of WP-3) → WP-6 → merge.**
If the operator's test or a WP-2 witness forces a src change, return to WP-1 and re-cut.
