# ADR-0578 — LODESTAR 2.7.0, build 2 of 3: what pushed each slipped task, one Timeline from several schedules, added fields in Excel only, and two date debts

**Status:** Accepted — the operator reported **PASS on both test builds** (test 1 and test 2, 2026-12-20) and approved the
lead's item-2 rulings · **Date:** 2026-12-20 · **Sessions:** lead A188 (plan, stage 1, test 1; session
`…yyaiJPKsNJs893rJk6`) and lead A189 (item 9, the verifier loop, test 2, close-out; session `…yxzqqA4ZzhvMRc3PEb`) ·
**Branch:** `claude/lodestar-2-7-build2-1797735945`, PR #764 (base `main` abc21c37) · **Ships:** LODESTAR **2.7.0**
(`web/lodestar_shell.py` `VERSION = "2.7.0"`), package **1.0.323** · **Amends:** ADR-0577 §11 (block below) ·
**Extends:** ADR-0577 (LODESTAR 2.6.0), ADR-0575, ADR-0570 (early years stay legal), ADR-0564 (§2 records the deviations) ·
**Operator:** David Politte

> **Evidence.** Paths are repository-relative. Probes, builder notes, oracles and mutant batteries live in the leads'
> scratchpads and are not committed. Each figure below is the agent's or probe's as printed; the figures the lead re-ran
> are marked **(lead re-ran)**. Everything else is testimony carried (QC-2), recorded with its source. The running record
> of build 2 is `docs/STATE/lodestar-2.4-build/wip/notes/session21/` (PLAN-A188.md, B3-BRIEF.md, HANDOFF-A188.md,
> LEAD-A189-LOG.md, test-build/TEST-BUILD.md and TEST-BUILD-2.md).

## Amendment to ADR-0577 §11 (recorded here so PR #763's CI did not restart)

> **AMENDED 2026-12-20 by ADR-0578.** The operator reported **PASS** on `LODESTAR-2.6.0-test1.zip`, in their own words
> at the opening of the build-2 session. PR #762 was **squash-merged as `da131f94`** at 2026-12-20 01:46:46Z from head
> `5dabed1b` (read off the GitHub REST API). That PASS covers the tree at `c04c3a4e`, which is **before** F1's fix (a
> typed year before 1000) and the CI wiring. Build 2's test 1 carried F1's fix, and the operator's PASS on it (§11 below)
> is F1's first operator test.

## 1. Context

The operator's request of 2026-12-18 (`docs/STATE/lodestar-2.4-build/wip/notes/session20/NEXT-BUILD-REQUEST.md`) was
split into three builds. Build 2 carries:

- **item 2:** the Unique ID of the predecessor(s) that pushed each slipped task ("don't assume");
- **item 9:** a Timeline drawn from several schedules, with the file named in the export;
- **item 10:** added fields go to Excel only;
- **two debts:**
  - **A** (REVIEW-B N2): an in-progress bar with no Stop date was drawn unshaded, and the page said nothing;
  - **B** (2.5.0 known issue 2): a list year 0002–0099 was read as 20yy.

The operator answered the plan's questions on 2026-12-20:
- item 2 = "driving now AND moved";
- keep the cap of 6 added fields;
- debt A = a notice;
- the two-digit pivot = 1969–2068.

## 2. The recorded deviations from ADR-0564

1. **No Fable anywhere.** `get_session` showed no `rate_limit_info` in either session. The operator reported Fable 5.2 at
   **100 %** of its weekly limit (2026-12-20). The lead, builders, the one verifier and every re-verify ran on **Opus 5.5,
   effort high**. This is the same deviation ADR-0577 §2 recorded. The first-verifier rule (strongest model) was not met.
   ADR-0564's own A/B evidence (n = 1) says Opus found 0 of 2 PRODUCT defects that Fable found. This build's Opus
   verifier found 4 PRODUCT defects in item 2 (§10), so that evidence is still n = 1, not refuted.
2. **Two leads at once.** Lead A188's session tripped its token guardian and handed off at ~06:20Z, but it stayed alive.
   Its own item-9 builder finished, and at 06:48Z it pushed two docs commits to the build branch. That push cancelled CI
   run 50589749676 mid-flight, browser job included. A189's builder had finished the same WIP in parallel.
   - **Ruling (A189):** take A189's line (`c3b6d23`, merged `7c5dab4`). It is a superset: A188's two commits move the same
     three pins.
   - A188's branch `claude/lodestar-2-7-b3-item9-a188-final` is not merged.
   - The operator was asked to close A188's session.
3. **Attribution slip.** The first item-9 builder prompt carried the previous session's `Claude-Session` link. The WIP
   commits `36f482f`…`061263c` keep it; later commits carry this session's link. History was not rewritten (build PRs take
   merge commits only).
4. **The verify loop ran three rounds, not one.** ADR-0564 says a mutant that survives a stage's LAW 1 / LAW 2 / numbers
   guards reopens the stage. Rounds 1 and 2 each left reachable survivors.
   - Before round 3 the lead set a **stopping rule** in writing (LEAD-A189-LOG.md): a later finding seen only on
     constructed inputs (0 tracked rows) is disclosed, not reopened.
   - Round 3's residue is all of that kind (§8).

## 3. Decision, item by item

### Item 2 — "Pushed by (Unique ID)" and "Why" on Compare (`reports/schedule_push.py`, new)

The rule, applied to each Compare row whose finish moved later:
1. **Links.** Take the task's immediate in-network predecessor links in CURRENT.
2. **Slack.** Measure each link's relationship slack with the replica's own arithmetic. `link_free` and `Rulers` were
   lifted out of `schedule_slack.py` with their output unchanged (premise P12: 2,637 file × target pairs identical). The
   successor's **leveling delay** is added in its own format: elapsed as clock time, working as half-up minutes (lead
   ruling F1).
3. **Driving.** The links at the minimum, if under one working day of the PROJECT calendar.
4. **Pushed.** A driving link whose controlling end moved later since PRIOR: finish for FS/FF, start for SS/SF. Every tie
   is listed. A link that is new since PRIOR is "logic added".
5. **Started tasks.** For a task started in BOTH files, FS/SS links are history (lead ruling A188 `bf26ebe`). A task that
   started between the files is judged on all its links.
6. **Otherwise, a named reason** (`REASONS`), never a guess:
   - own duration or progress;
   - a constraint that holds the start. SNET/MSO counts on the start, on the status date, or on any date with zero
     working time before the start, provided the start moved or the constraint is new or moved (rulings F3, N1, N8).
     FNET/MFO count on the finish (F4);
   - a leveling delay that grew, which outranks a moved driver;
   - out of sequence;
   - no predecessors;
   - inactive (F4);
   - an unmeasurable lag;
   - "window": a link end, a constraint date or a start between 00:00 and the project start's time on a one-block
     calendar (F2, N9);
   - logic via a summary.

Where it shows: the Compare DATA drawer, the Excel export and the change log carry UIDs only; a predecessor's name never
leaves. It is NOT on the slide or the PDF. The reader gains `LevelingDelay` as a dedicated `SchedTask` attribute, not a
picker field (premise P13 fell). A restored Compare says by name that the schedules are needed. Record format 4 is
unchanged.

### Item 9 — a Timeline from several schedules (LODESTAR only)

- **Parts and keys.**
  - `LodestarState.onepager_parts` holds per-file documents exactly as a one-file upload builds them, and
    `st.onepager = lodestar_schedule.merge(parts)`. One part returns its document unchanged.
  - Identity is (file name, ordinal). Part 1 keeps bare keys. A later part gets a stable `s{ordinal}.` prefix, assigned
    at add time and never renumbered.
  - A second same-named file shows as "X (2)".
- **Shared fields.**
  - One shared swimlane field and include flag; a file lacking either is refused by name.
  - Extras are keyed by field id; a column headed differently in two files is headed "A / B".
  - Same-named lanes share a band.
- **Data date and source.**
  - The data date is the latest status date of the parts. Any part unrecorded → the computer's date, said on the page.
    A restored record names the record, not the files, as lacking it (F9, N6).
  - The source line names every file. The Excel items sheet and the DATA drawer's Schedule column are per row.
- **Record.** Format 5 (one format-4-shaped list per part) is written only for 2+ parts. One part writes format 4 byte
  for byte.
- **Limits and history.**
  - `MAX_PARTS = 6`, and the 7th file is refused by name.
  - `MAX_HELD` 4 → 8. The bound walks into parts and never lets a live part go.
  - Undo/redo capture the parts.
  - `model/` and `engine/` are untouched; POLARIS² is inert to item 9.

### Item 10 — added fields to Excel only

`extras_text` no longer paints bar labels (slide, PDF, preview: one layout). The fields stay in the DATA drawer, the Excel
export and the record (format 4 unchanged; 2.5/2.6 exports restore). The UI words say "Add an Excel column". The LAW-1
"unselected field never leaks" guards moved to the Excel/DATA tables. Slide-paging witnesses were re-pointed, never
deleted.

### Debt A — notice, no number

`unshaded_why` gains "in progress, the file records no Stop date", and, after F6, a separate "the file's Stop date is not
after its Start". MS Project writes the latter (EVM1 UID 17; Hard_File_updated4 24 h UID 267, **lead re-ran** through the
test-2 pyz's own .mpp intake). Both are page-only, under "Bars drawn without shading".

### Debt B — the two-digit pivot 1969–2068 (operator)

- A century is added only to a token of exactly two digits.
- Every spelling uses 00–68 → 20xx and 69–99 → 19xx.
- `mdy` and `schedule_read._show_date` print two digits only for 2000–2068, and four otherwise. This is lead ruling F7 /
  round 2, so a label reads back as itself.
- A list row with a year before 1000 is kept legal (ADR-0570) and named on the page.

## 4. Rulings

- **Operator (2026-12-20):**
  - item 2 = driving AND moved;
  - the cap stays 6;
  - debt A = a notice;
  - pivot 1969–2068;
  - test 1 PASS;
  - approval of the lead's item-2 rulings ("Yes");
  - test 2 PASS.
- **Lead A188:**
  - MAX_HELD 8 and the 7th file refused;
  - started-in-both FS/SS rule (`bf26ebe`);
  - six-field wording.
- **Lead A189**, all recorded with reasons in LEAD-A189-LOG.md:
  - F1–F9 (round 1), N1 + grown-delay precedence + N2–N6 + `_show_date` (round 2), N7–N9 (round 3);
  - the one-file studio-state ruling: the "Add another schedule" control is the only difference, as design point 1
    requires;
  - the stopping rule;
  - the anti-weakening lead note on `test_a_constraint_on_the_status_date_is_a_constraint` (its old input moved from
    'constraint' to 'own', because the constraint lay 57 working days after the start).

## 5. QC-3 — premises attacked before the first edit (PLAN-A188.md)

- **Survived:**
  - P7 (a restored Compare holds no schedule);
  - P8 (.mpp vs .xml give identical links in 9 pairs; not independent of MPXJ);
  - P12;
  - P-C (one-part keys unchanged);
  - P-E2 (2.6.0 exports restore identically on 6 carriers);
  - P10;
  - P14.
- **Fell:**
  - P13: LevelingDelay became an attribute, not a picker field.
  - P-K: the bound looked one level deep; with parts it held 7. This was fixed and pinned by the G36 test, red first on
    the one-level walk.
- **New ruling:** key stability.

## 6. Evidence that only the intended bytes moved

- **One-file Timeline vs `ffdc0a2`:**
  - 40 digests (pptx, pdf, xlsx, record, studio state) over TP1–TP5, Hard_File, EVM1 and Project5 match (builder).
  - The verifier added Large_Test_File/2 with their real custom fields, Project2, Hard_File_updated, TP3, and TP4 v2–v5:
    all identical.
  - The raw studio state of a mapped file differs only by the "Add another schedule" control.
- **Item 2** moved no PPTX/PDF pin. Its population pins were re-pinned once per ruling, before → after:
  - LTF→LTF2: pushed 619 → 618, leveling 0 → 1;
  - Hard_File→_updated: pushed 9 → 11, leveling 4 → 2 (178 and 179 now pushed by 147);
  - _updated→_updated2: unchanged (83 / constraint 1 / leveling 1 / sequence 1 / own 2);
  - new pins:
    - _updated2→_updated3: constraint 8, leveling 2 (267 and 403);
    - Project2→5: pushed 91, leveling 6;
    - LTF→LTF_Leveled: pushed 372, constraint 0, own 113, leveling 7.
- **Independent oracle.** The verifier's own MSPDI parser and calendar integration, extended by each re-verifier
  without the module's helpers, agree with the module per task (reason AND phrase) on 12 pairs with **0 differences**.
  The red check: the unextended oracle disagrees.
- **F7** moved four studio-state digests (sample lists with 2069–2099 labels). Each was proven the only cause: with the
  old window patched back, each reproduces its old digest.

## 7. POLARIS² behaviour changes that ride this build

- **Debt B's pivot** is in the shared `parse_date`: a two-digit 69–99 year in any spelling is now 19xx. `'3/1/75'` →
  1975 (was 2075). The typed data date follows.
- **`mdy` / `_show_date`:** two-digit labels only for 2000–2068, and four digits otherwise (1969–1999 included).
- **The shared studio files:**
  - `onepager_common` / `onepager_actions` carry item 9's data-date wording, which is inert for one file.
  - `tests/web/test_onepager*.py`: 584 passed, with the 2 known font-metric failures (fixer).

## 8. DISCLOSED LIMITS (known issues)

1. **Item 2's RULE has no external oracle.** Its per-link arithmetic matches SSI (99/99 links on the Hard_File goldens;
   LTF 782/782), and the independent oracle agrees. The operator's MS Project Task Path check on UIDs 178, 179, 157, 94, 95,
   147, 184 and 189 was requested and not received.
2. **The engine's one-block calendar ruler** misreads 00:00 to the project start's time of day. Item 2 refuses those
   cases ("window"). The engine is NOT changed, because it would move engine numbers and SSI pins. Backlog.
3. **Round-3 residue**, constructed inputs only, 0 tracked rows:
   - N10: a one-block calendar whose block does not start at the project start's time can give a false 'constraint' or
     a false 'undriven'.
   - N11: two non-equivalent surviving mutants of the N9 refusal (a moved-only gate; order against 'inactive').
   - The N9 over-refusal: an in-window constraint days before the start reads 'window'.
4. **Equivalent or unreachable survivors.**
   - guard9999 is unreachable: MS Project dates end in 2149.
   - n1_le and n8_le are equivalent by argument plus a 152,000-pair monotonicity fuzz.
   - r3_signed_ge is equivalent by construction.
5. **Whose working day.** The one-working-day threshold uses the PROJECT calendar's day (engine/SSI convention). The
   operator's words do not say whose day.
6. **Restore.** A restored Compare cannot show what pushed a task.
7. **2.6 compatibility.** 2.6.0 refuses a format-5 record (pinned in CI with FORMATS monkeypatched to (1,2,4); the
   released pyz, sha256 4a663e9a…, was checked by hand by the builder and the verifier).
8. **Limits on several schedules.** At most 6 schedules; Compare stays one prior against one current.
9. **Not tried** on Windows Edge or Chrome, or in real PowerPoint (headless Chromium and LibreOffice only).
10. **CI hang.** On run 50594650471 (`2c8b219`), `test shard (3.13, 1/6)` hung for over 4 h in its test step, while
    3.11's 1/6 passed in normal time. It was cancelled by the next push and is watched on later runs.

## 9. UNVERIFIED

> **AMENDED 2026-12-20 by ADR-0579.** F1's mechanism (the successor's leveling delay counted on a link into it) is now
> checked against SSI's all-predecessors export for UID 152 on Large_Test_File: the link 5271 → 5272 matches only with
> F1, by exactly 5.0 working days. Item 2's link slack reproduces SSI on 780 of 782 links; the 2 left over are SSI's own
> convention for a leveled task's own slack, by exactly its delay. "Moved since PRIOR" stays UNVERIFIED.

- **Item 2's rule against MS Project's Task Path** (limit 1).
- **The delay–lag order.** Elapsed delay plus a non-zero lag is applied in an order no tracked link exercises.

## 10. Verifier

One Opus verifier attacked the frozen tree `2c8b219` (item 2 first). It found:
- **4 PRODUCT defects, all in item 2:**
  - F1: leveling delay ignored;
  - F2: the 24 h window;
  - F3: an unchanged start constraint given as the reason;
  - F4: finish constraints and inactive tasks;
- **1 TEETH gap** (F5: SF and in-network cases);
- **4 TEXT findings** (F6–F9).

What survived:
- every pinned population, reproduced by an independent parser with 0 per-task differences on 10 pairs;
- LAW 1;
- item 9's bytes on the unprobed schedules;
- format 5 on the real 2.6.0 pyz;
- item 10;
- debt B's parse table.

Three fix and re-verify rounds followed (Opus each):
- **Round 1** fixed F1–F9. It left N1 (PRODUCT) and N2–N6.
- **Round 2** fixed those and `_show_date`. It left N7–N9 on constructed inputs.
- **Round 3** fixed N7–N9. Its battery: 68 mutants, 62 red by name, 6 survivors classed in §8.

## 11. Operator's tests

- **Test 1:** `LODESTAR-2.7.0-test1.zip`, pyz = `ffdc0a2`'s tree, labelled "2.7.0 TEST1 2026-12-20 ffdc0a2". It carried
  items 2 and 10, debts A and B, and ADR-0577's F1 fix. **PASS** (operator, 2026-12-20).
- **Test 2:** `LODESTAR-2.7.0-test2.zip` (sha256 `7609add2…`; pyz `23ba0d71…` = `edec395`'s tree with only the VERSION
  line changed, diffed member by member, **lead re-ran**). The lead's smoke test on Python 3.10.20 from a clean unzip:
  - the label;
  - its own `mpxj` found;
  - Hard_File → _updated through its own .mpp intake gives the amended 16 rows;
  - UID 267's Stop wording;
  - the GitHub download hash matches.

  **PASS** (operator, 2026-12-20). The merged tree differs from test 2's by the version bump, this ADR, the state docs and
  the rebuilt wheel and installers.

## 12. Consequences

- `lodestar/README.md` gains "What changed in 2.7.0" and "Limits of 2.7", and its 2.6 limit on early years is replaced.
- The package is 1.0.323. The wheel and the nine installers were rebuilt from the final tree.
- **Backlog:**
  - the engine's one-block ruler (limits 2–3), fixed engine-wide with SSI pins re-derived;
  - N11's hand cases;
  - the operator's Task Path check.
- **Build 3** (requests 8, 11 and 12: manual tasks and milestones, swimlane colours, title-bar menus; plus the
  finish-variance column the README lists as not in 2.7) is a UI stage under `docs/DESIGN-SYSTEM.md`.

> **AMENDED 2026-12-21 by ADR-0580.** Finish variance is NOT one of the requests of 2026-12-18 and was not in build 3. It is the operator's
> ruling 16 of 2026-12-04, which they deferred on 2026-12-05 (`docs/STATE/lodestar-2.4-build/wip/notes/session7/S7-lead.md:133`). It gets a
> numbers build of its own.
