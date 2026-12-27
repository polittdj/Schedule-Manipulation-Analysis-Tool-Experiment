LODESTAR build 3 mapping: the process and pins (ADRs 0577 and 0578, the test-build recipe, the UI skills, and every LODESTAR pin test)

Read-only throughout: nothing in the tree was edited, built or committed. Paths are repository-relative to /home/user/Schedule-Manipulation-Analysis-Tool-Experiment; HEAD is 290c518f. "READ" means I saw it in a file or a command's output. "INFERRED" means my own deduction. "W/" stands for docs/STATE/lodestar-2.4-build/wip/notes/.

## 1. Stage structure used by builds 1 and 2

### Build 1 (ADR-0577, LODESTAR 2.6.0, PR #762, squash da131f94)

- **Plan.** It was written by lead A187 in plan mode and kept outside the repo, in a plans file (ADR-0577:29). It had four defaults for the operator to confirm (ADR-0577:29-32). The CI split came first, as its own PR (#761 / ADR-0576; ADR-0577:32-33). READ.
- **Recorded deviation from ADR-0564.** Fable was at 91 %, so everything ran on Opus 5.5 high, the verifier included. The justification: no engine number changed, and the one LAW 1 item was covered by a mutation test (ADR-0577:37-42). READ.
- **QC-3.** Six probes were run on the unchanged tree before any edit (ADR-0577:173-189).
  - Probe 3 fell: the 9-pt marking needed no layout shift.
  - Item 7's remedy was changed by its probe.
  - Also fallen: builder A's docstring claim.
  - READ.
- **Builders.** Three ran in parallel on disjoint source files (READ: ADR-0577:143-171; LESSONS-LEARNED.md:490-516):
  - A: change text and columns (items 1 and 13);
  - B: marking size (item 3);
  - C: web (items 4, 5 and 6).
- **Integrator.**
  - Merged the builders and took A's side of the conflicting pins.
  - Re-pinned every byte pin once, on the merged tree, using B's recording plugin. That plugin was first shown to reproduce the old values on eefc4d65 (ADR-0577:161-164).
  - Proved the change by class: a classified diff of 2,963 pairs with 0 unclassified, against a checker with 8 planted tampers (ADR-0577:191-208).
  - Ran the gates (ADR-0577:209-219).
  - Set VERSION to 2.6.0 and rebuilt the pyz, but did not bump pyproject (ADR-0577:171).
  - READ.
- **Test build.** LODESTAR-2.6.0-test1.zip, made from the tree at c04c3a4e, which is before the F1 fix (ADR-0577:305-313). The operator's PASS was recorded afterwards by ADR-0578 (ADR-0578:17-23). READ.
- **Verifier.** One Opus verifier, blind to the builders' notes, on the frozen cb740af3, with a known-issues list and a stopping rule written beforehand (attacks A-G, about 2.5 h) (ADR-0577:268-272).
  - Found F1 (PRODUCT) and F2 (TEETH).
  - Both were fixed red-first and re-verified by Opus on ee9cec03.
  - CI then found two more issues, fixed in a7655247 and 477bd5a4 (ADR-0577:274-301).
  - READ.
- **Close-out.** Covered in §3. The README, USER-GUIDE and DESIGN-SYSTEM were updated, and ADR-0571 and ADR-0541 got amendment blocks (ADR-0577:315-322). READ.

### Build 2 (ADR-0578, LODESTAR 2.7.0, PR #764, squash 027bfdc4)

- **Plan.** W/session21/PLAN-A188.md:126-151 covers:
  - Step 0: merge the previous record PR, then branch one long-running build PR that takes merge commits only.
  - Run the QC-3 premises first.
  - Stage 1: builders B1 (item 2) and B2 (item 10 plus the two debts), Opus high, at most 2 at a time, each in its own worktree.
  - One integrator re-pins once on the merged tree, using the build-1 classified-diff method.
  - Test build 1, then stage 2 (builder B3, item 9), then the integrator, then test build 2.
  - One verifier on the frozen stage-2 tree.
  - Then CI, the operator's PASS on test 2, the ADR and state docs, and the lead's squash-merge.
  - READ.
- **The plan attacked.** PLAN-A188.md:153-183 lists 10 failure modes. Two matter most for build 3 (READ):
  - "pins re-recorded ONCE … 0 unclassified" (:166-168);
  - "each test build records its exact tree sha" (:179-181).
- **QC-3 premise results** (PLAN-A188.md:218-239; ADR-0578:167-181). READ.
  - Survived: P7, P8, P12, P-C, P-E2, P10 and P14.
  - Fell: P13 and P-K.
  - New ruling: key stability.
  - Auto mode's classifier blocked the builder Workflow until the operator approved it (:237-239).
- **Recorded deviations** (ADR-0578:43-64). READ.
  1. No Fable anywhere.
  2. Two leads at once: A188 stayed alive after its hand-off, pushed, and cancelled a CI run.
  3. Wrong Claude-Session attribution on the WIP commits. History was not rewritten.
  4. Three verify rounds instead of one.
- **Verifier and stopping rule.** One Opus verifier on 2c8b219 found 4 PRODUCT, 1 TEETH and 4 TEXT findings (ADR-0578:249-271).
  - Three fix and re-verify rounds followed.
  - Before round 3 the lead wrote down a stopping rule: a later finding seen only on constructed inputs (0 tracked rows) is disclosed, not reopened (ADR-0578:60-64; W/session21/LEAD-A189-LOG.md:79-81).
  - Round 3 ran 68 mutants: 62 went red by name and 6 survivors were classed (LEAD-A189-LOG.md:83-85).
  - READ.
- **Test builds** (ADR-0578:273-286). READ.
  - test1 = ffdc0a2's tree.
  - test2 = edec395's tree with only the VERSION line changed, diffed member by member. The lead smoke-tested it on Python 3.10.20 from a clean unzip. Its checklist is W/session21/test-build/TEST-BUILD-2.md:24-58.
  - The operator's PASS on test2 was the merge gate (TEST-BUILD-2.md:3).
- **Close-out order** (W/session21/HANDOFF-A188.md:70-78). READ.
  1. The ADR, with ADR-0577's amendment block and a "POLARIS² behaviour changes" section.
  2. The version bump.
  3. Rebuild the wheel and installers LAST.
  4. session-close: HANDOFF rotation, SESSION-LOG, LESSONS, README "What changed".
  5. CI green.
  6. The lead squash-merges.
  - SESSION-LOG.md:21737-21738 confirms this was done.

### Where ADR-0564 fixes the stage rules

- Model per role: CLAUDE.md "Which model does which job".
- One verify loop, STOP vs RECORD, and the `lead_ruling_needed` field: CLAUDE.md "One verify loop".
- Calls capped at about 4.5 min.
- Build 3 is named a UI stage under docs/DESIGN-SYSTEM.md (ADR-0577:321-322; ADR-0578:296-297).
- Per the HANDOFF card, build 3 runs on Opus 5.5 high, starts in plan mode, and uses Ultracode for the build stage (docs/STATE/HANDOFF.md:3-8).
- READ.

## 2. How version numbers are bumped

- **LODESTAR version constant:** `VERSION = "2.7.0"` at src/schedule_forensics/web/lodestar_shell.py:34. It appears in:
  - `--version` and the banner: lodestar/__main__.py:47, :122, :132;
  - the launch page: web/lodestar_launch.py:190;
  - the footer and credit: lodestar_shell.py:256 and :397.
  - READ.
- **Exports do not carry the version.** LODESTAR passes `NAME` ("LODESTAR") as the generator: lodestar/server.py:990-1019, which feeds web/onepager_actions.py:1033 `build_payload(..., program=generator)`. READ.
  - INFERRED: a VERSION bump moves no export or record byte. This agrees with test 2's pyz differing only in the VERSION line (ADR-0578:277-278).
- **Package version:** pyproject.toml:23 `version = "1.0.323"`. READ.
  - Build 1 → 1.0.322 and build 2 → 1.0.323, both set at close-out (ADR-0577:7-8, :171; ADR-0578:7, :291).
- **pyz rebuild:**
  - Build: `python tools/lodestar/build_lodestar.py`; check: `--check` (tools/lodestar/build_lodestar.py:5-7, :38, :142-150).
  - The archive is deterministic and stored (build_lodestar.py:16-20).
  - It must be rebuilt after any change to a member file (CLAUDE.md Commands).
  - READ.
- **Wheel and nine installers.**
  - Recipe: `python -m build --wheel --outdir dist/wheel`, then `python tools/installer/build_installers.py dist/wheel/schedule_forensics-*.whl` (tools/installer/build_installers.py:1-11).
  - With the MPXJ pin: `git fetch origin <MPXJ commit>`, then `SF_MPXJ_REF=<sha> python tools/installer/build_installers.py ...`. Per W/session12/NEXT-LEAD-PROMPT.md:74-77, any change under src/ needs this. READ.
  - What `SF_MPXJ_REF` must be: a full 40-hex sha, whose tools/mpxj tree must be byte-identical to HEAD's or the tool refuses (build_installers.py:86-105).
  - Without the override, the tool refuses a shallow-graft boundary (build_installers.py:122-139). READ.
  - **Measured in this clone (READ):**
    - .git/shallow holds d942832d;
    - `git log -1 -- tools/mpxj` resolves to d942832d, i.e. the graft boundary, which the tool would refuse;
    - the installers pin 163d1942030851cae63bbf6cb50e8ed37795bb5a (twice in installer/install-tier1.sh);
    - that commit is NOT present locally (`cat-file` fails).
    - So build 3's close-out must `git fetch origin 163d1942…` and then set `SF_MPXJ_REF=163d1942…` (unless tools/mpxj changes).
  - Version text inside the installers: installer/install-tier1.sh:57-58 (banner and "installs exactly v1.0.323"), :103, :109, :421 (the wheel name). READ.
- **Places that hard-code the LODESTAR version** (all must move together). READ.
  - lodestar/README.md:500 "Version 2.7.0."
  - tests/lodestar/test_lodestar_surface_uid.py:729 (`VERSION == "2.7.0"`) and :734 (`"Version 2.7.0." in readme`), with a "was:" comment history at :720-733.
  - tests/lodestar/test_lodestar_launch.py:100 (`"LODESTAR 2.7.0" in page`), with "RE-DERIVED" comments at :88-99.
  - These derive the version rather than hard-code it: test_lodestar_pyz.py:1253-1259 and test_lodestar_py310.py:215-230.
- **Label on a test build:** the VERSION line in a scratch copy is set to the label (mk_test_build.sh:10-18; §5). READ.

## 3. Every file the close-out had to touch

Excluding W/ notes. READ from `git show --stat`.

### Build 1 (da131f94)

- **Process and docs:**
  - .github/workflows/ci.yml
  - docs/DESIGN-SYSTEM.md
  - docs/USER-GUIDE.md
  - docs/STATE/HANDOFF.md, HANDOFF-ARCHIVE.md, LESSONS-LEARNED.md, NEXT-SESSION-PROMPT.md, SESSION-LOG.md
  - docs/adr/0541 and 0571 (amendment blocks); docs/adr/0577
- **Release artifacts:**
  - installer/install-tier{1,2,3}.{command,ps1,sh}
  - lodestar/LODESTAR.pyz
  - lodestar/README.md
  - pyproject.toml
- **Source and tests:** 18 src files and 35 test files.

### Build 2 (027bfdc4)

- **Docs:**
  - docs/STATE/HANDOFF.md, HANDOFF-ARCHIVE.md, LESSONS-LEARNED.md, NEXT-SESSION-PROMPT.md, SESSION-LOG.md
  - docs/adr/0577 (the §11 amendment) and docs/adr/0578
- **Release artifacts:** the nine installer/* files, lodestar/LODESTAR.pyz, lodestar/README.md, pyproject.toml, tools/lodestar/build_lodestar.py.
- **Committed notes:** the test-build zips plus SHA256 files under W/session21/test-build/.
- **Source and tests:** 16 src files and many test files.

### Follow-ups

- abc21c37 touched HANDOFF, LESSONS and SESSION-LOG.
- 290c518f (ADR-0579) touched the state docs, ADR-0554 and ADR-0578 amendments, a fixture and a test.

### README sections the close-out writes

- "What changed in 2.7.0" (lodestar/README.md:191).
- "Limits of 2.7" (:433).
- The "Not in 2.7: finish-variance" line (:491).
- ADR-0577:317-319 and ADR-0578:290.
- READ.
- Note: the coordinator background says the operator moved finish variance to its own build after 12-24, but HANDOFF.md:4 and :65 and ADR-0578:296-297 still list it under build 3. That is a doc conflict for the lead to settle (INFERRED).

## 4. CI check count

READ from .github/workflows/ci.yml, with jobs counted by script.

- **ci.yml = 25 checks:**

| Job | Checks |
| --- | --- |
| test-shard (3.11 and 3.13 × 6 shards) | 12 |
| test (×2) | 2 |
| browser | 1 |
| print-marking | 1 |
| floor-shard (×3) | 3 |
| floor | 1 |
| cui-guard | 1 |
| lodestar-py310 (ubuntu, windows, macos) | 3 |
| check | 1 |
| **Total** | **25** |

  - `check` needs `[test, test-shard, floor, floor-shard, cui-guard, lodestar-py310, print-marking]` (ci.yml:683).
  - Source lines: ci.yml:45-52, :156-163, :418-424, :605-611.
- **Recorded:** "25 / 25 checks green" on #761 (SESSION-LOG.md:21694) and "CI is already 25/25" (PLAN-A188.md:127).
- **installer-smoke.yml** adds windows and linux only when installer/** or tools/installer/** changes (.github/workflows/installer-smoke.yml:16-34). A close-out that rebuilds the installers therefore shows 27. INFERRED; I found no recorded "27" for #762 or #764.

## 5. The test-build script and the steps that bind a UI build

### mk_test_build.sh

From W/session15/briefs/mk_test_build.sh.txt. READ.

- **Usage:** `<tree> <label> <outdir>` (:3).
- **Copy:** copies `git ls-files` of `src tools/lodestar lodestar pyproject.toml` into `$OUT/copy` and never builds in the tree itself (:2, :7). It then overlays modified and untracked files (:9).
- **Label:** rewrites exactly one `^VERSION = "…"$` line in the copy's lodestar_shell.py to the label, asserting the count is 1 (:10-18).
- **Build:** runs the copy's build_lodestar.py with `PYTHONPATH=copy/src` (:19).
- **Output:** copies the pyz out and prints its size, sha256 and member count (:20-22).
- **Zipping is not in the script.** Builds 1 and 2 zipped the pyz, LODESTAR.bat and the 28 tracked tools/mpxj files by hand (W/session21/HANDOFF-A188.md:70-72; the test2 zip holds 30 entries; `git ls-files tools/mpxj` = 28). READ.
- **Label format:** "2.7.0 TEST2 2026-12-20 edec395" (TEST-BUILD-2.md:6, :26). READ.
- **INFERRED weaknesses:**
  - `set -u` without `-e` or pipefail, so a tar failure at :7 is only checked by `|| exit 1` on the last command of the pipe;
  - :19 calls `python` where the rest of the script uses `python3`;
  - the overlay at :9 swallows its errors (`2>/dev/null`).

### Test-build hand-over practice

- Smoke-test from a clean unzip on Python 3.10.
- Run every checklist line on the pyz you hand over.
- Record the exact tree sha that a PASS covers.
- Sources: TEST-BUILD-2.md:14-17; LESSONS-LEARNED.md:476-478, :482-488. READ.

### .claude/skills/ui-change/SKILL.md (READ)

- Binding rulebook: docs/DESIGN-SYSTEM.md (:8).
- Tokens only: no hex in markup (:13-15).
- Every visual is an instrument (:16-17).
- Never touch engine/ (:19-22).
- The Definition of Done checklist (:24-37).
- One mechanism per job (:39-50).
- Traps (:66-83), notably: `node --check` per file, not by glob (:70), and check for JS digest and line pins before editing a static file (:77-78).
- Sequence (:85-92):
  1. Read DESIGN-SYSTEM.md and the page shell.
  2. Change one page shell or panel family per PR; never big-bang.
  3. `for f in …static/*.js; do node --check "$f"`.
  4. render-verify against pristine in all four themes.
  5. Use prove-able-to-fail for any new assertion.
  6. Run the full-gate.
- **LODESTAR mismatch.** The skill's four themes (console / daylight / apollo / jarvis) are POLARIS's. LODESTAR's four views are `dark`, `bright` (default since 2.6), `contrast` and `console`:
  - src/schedule_forensics/web/static/lodestar_view.js:18 and :35;
  - docs/DESIGN-SYSTEM.md:346.
  - LODESTAR has its own design system (DESIGN-SYSTEM.md:335-390, §7c :189).
  - READ.

### .claude/skills/render-verify/SKILL.md (READ)

- Render the page; don't read the source (:6-10).
- Tier 1: server HTML through a TestClient with nonces normalised, diffed before vs after (:16-76).
- Tier 2: real Chromium measuring `getBoundingClientRect` on both sides of a real click (:78-104).
- A SKIP is a FAILURE (:106-107).
- Verify all four themes (:132-133).
- The Tier 1 script targets POLARIS `create_app`. INFERRED: for LODESTAR, use the studio_state / lodestar_probe pattern that the LODESTAR tests already use.

### Further binding steps from builds 1 and 2

- **Statics on every commit:** ruff, ruff format, mypy, bandit, `node --check`, `build_lodestar.py --check`. Each stage join runs the whole suite in the background (PLAN-A188.md:204-205; CLAUDE.md).
- **Run render-verify in all four views** (PLAN-A188.md:206).
- **CI's browser job** is the witness; skip counts as failure (ADR-0577:291-294).
- READ.

## 6. Traps recorded

READ unless marked otherwise.

1. **Parallel builders collide in byte pins.** Re-pin once on the merged tree and prove by class diff; a pin you re-record proves nothing (LESSONS-LEARNED.md:499-506; ADR-0577:161-164).
2. **A builder's "all modules pass" covers a snapshot.** Re-run the full chunk after late commits (LESSONS-LEARNED.md:507-512).
3. **CI has no Pillow.** Browser tests must not need it; use tests/lodestar/png_pixels.py (ADR-0577:291-294).
4. **The poppler wiring guard.** The print-marking job installs poppler-utils (ADR-0577:284-297).
5. **A handed-off session is not a stopped session.** Read the branch's remote head before integrating; close old leads (LESSONS-LEARNED.md:452-456; ADR-0578:50-57).
6. **A population pin proves stability, not correctness.** Use an independent oracle (LESSONS-LEARNED.md:457-462).
7. **Set the stopping rule before the round it governs** (LESSONS-LEARNED.md:463-465).
8. **The `lead_ruling_needed` guard tripped on "None needed".** The field needs an explicit empty-or-sentinel contract (LESSONS-LEARNED.md:466-468; LEAD-A189-LOG.md:86-87).
9. **Any src/web edit must run tests/web/test_monolith_split_contract.py.** A docstring quoting `<a>` tripped its census (LESSONS-LEARNED.md:469-473).
10. **NEXT-SESSION-PROMPT carries a version line deep in its body.** It is at :870-871 ("Highest ADR 0579. Version 1.0.323."). Run tests/audit/test_audit_20260923_doc.py together with tests/test_state_docs.py before pushing (LESSONS-LEARNED.md:474-476).
11. **A checklist line is a claim.** Run it on the handed-over pyz (LESSONS-LEARNED.md:477-479).
12. **Attach the repo by PR number.** polittdj/LodeStar is a different repo (LESSONS-LEARNED.md:481-486).
13. **A PASS covers the tested tree, not the merged one** (LESSONS-LEARNED.md:487-489; PLAN-A188.md:179-181).
14. **Rewording one UI sentence moves censuses.** It moved the deck-studio digests and the sheet-word table; grep the census modules for any reworded constant (HANDOFF-A188.md:85-86).
15. **The wheel lockstep is red by design** on every build head until the close-out rebuilds it (LEAD-A189-LOG.md:7-8, :64).
16. **Known environment reds** in the container (HANDOFF-A188.md:79-83; ADR-0577:213-216):
    - `pdfdetach` ×2;
    - test_onepager_caption_browser[3, 40];
    - test_mutation_schedule_forms_left_to_navigate_are_counted (hangs or times out).
17. **CI hang watch:** test shard (3.13, 1/6) hung for over 4 h (ADR-0578:236-237; HANDOFF.md:58).
18. **Shallow clone MPXJ trap:** measured live here; see §2.

## 7. Tests that pin LODESTAR bytes, versions or record formats

READ unless marked otherwise.

### pyz lockstep and contents: tests/lodestar/test_lodestar_pyz.py

- :357-363: the committed pyz is byte-identical to a fresh `build()`, and the rebuild command is `python tools/lodestar/build_lodestar.py`.
- :459-491: the member names equal `members()`, each member is its source verbatim (CRLF read as LF), and headers are fixed (stored, 1980, 0o644).
- :517-582 and :600-625: an independent `MEMBERS` oracle of exactly 61 names; `BINARY_MEMBERS = 12` (:584); exactly one POLARIS static file, printguard.js.
  - A new module or static file means editing MEMBERS, the 61, and the renamed test.
- :705-717: the static members equal the server's `STATIC_ASSETS` (server.py:213).
- :658-703: a CRLF checkout builds the same archive.
- :720 onward: every import resolves inside the archive.
- :772: no blocked member names.
- :791-818: the README and launchers credit the author.
- :867-1250: isolated-Python runs and the end-to-end check.
- :1253-1259: README contains `Version {VERSION}.`.

### Python 3.10 runs: tests/lodestar/test_lodestar_py310.py

- :215-230: on Python 3.10, `--version` prints `LODESTAR {VERSION}`.
- CI turns a skip of this module into a failure (CLAUDE.md).

### Version strings

- tests/lodestar/test_lodestar_surface_uid.py:706-745:
  - `VERSION == "2.7.0"`;
  - "Version 2.7.0." in the README;
  - no 2.1/2.2 strings;
  - README sentences about 2.1/2.2 records;
  - the six-row A-F column table.
- tests/lodestar/test_lodestar_launch.py:100: `"LODESTAR 2.7.0"` on /launch.

### README sentences

- test_lodestar_surface_uid.py:747-766: the README's format-1 sentence, plus `sp.FORMATS == (1, 2, 4, 5)` at :766.
- tests/reports/test_workbook_marking.py:286-330: an exact marking sentence in lodestar/README.md.
- test_lodestar_surface_uid.py:528-540 and tests/lodestar/test_lodestar_frame_browser.py:610-630: corpus checks of what the README may or may not say.
- No test pins the "What changed" or "Limits" headings. The "What changed" hits in tests/web are POLARIS's, not the LODESTAR README.

### Record formats

- tests/reports/test_session_payload_uid.py:
  - :140, a record is format 2 only when a list carries the Unique ID column;
  - :170-179, formats 1, 2 and 4 are read;
  - :187, 3, 0, "2", None, True, 2.5 and 6 are refused;
  - :411-436, `RECORD_2_1` byte for byte and `RESTORED_2_1`, derived on 2.1.0.
- tests/reports/test_session_payload_schedule.py: format-4 round trips and refusals (:380, :462, :549, :799, :972, :1307 and others).
- tests/reports/test_record_2_2.py:
  - :482-530 holds `SHEETS_DIGEST`, `RESTORED_2_2` and `EXPORTS_2_4_0` (six whole exports as sha256 plus length, re-pinned by 2.6);
  - tests :541, :552, :574, plus mutants :634-675.
- tests/lodestar/test_lodestar_several_schedules.py:
  - :645, format 5 round-trips on pptx, pdf and xlsx;
  - :678, one file writes format 4 byte for byte;
  - :707-739, 2.6.0 refuses format 5 by name (FORMATS monkeypatched to (1, 2, 4));
  - :742-773, malformed format-5 records are refused;
  - :971-1113, `BASE_ONE_FILE`: 8 schedules × {pptx, pdf, xlsx, record, state} as 16-hex digests against ffdc0a2.
  - **This includes the studio-state digest, so a menu or layout change to the studio rail or regions will move it.** INFERRED for build 3, but direct.
- tests/lodestar/test_lodestar_restore_api.py:283: a record with the wrong format is refused.

### Export, layout and studio digests

These are the ones a UI build is most likely to move.

- tests/lodestar/test_lodestar_deck_studio.py:
  - :60-188, `H_DIGESTS` for about 100 studio_state cases;
  - :192-198, `H_DIGESTS_NO_LAYOUT`;
  - :211, `NOTED_H_DIGEST`.
- tests/reports/test_onepager_deck_exports.py:377, `F3_DIGESTS` (pptx, pdf, xlsx).
- tests/reports/test_onepager_window.py:229-271: the pristine, current and 2.4 whole-slide digests.
- tests/reports/test_onepager_date_runs.py:1744-1750: `SWITCH_OFF_POPULATION_SHA256` and `SWITCH_OFF_NO_SUMMARIES_SHA256`.
- tests/reports/test_onepager_progress_layout.py:273, `Z_DIGESTS`.
- tests/reports/test_onepager_deck.py:784, `FIRST_648_DIGEST` (population inputs; append-only).
- tests/reports/test_onepager_matching_2_2.py:464, `PRISTINE_LEGACY_DIGEST`.
- tests/reports/test_workbook_marking.py:65, `_TODAY_SHA`.
- tests/reports/test_onepager_layout_detect.py:886, `PINNED`.
- Converter pins:
  - tests/lodestar/test_lodestar_converter_pin.py:187, the pin equals the tracked converter file for file;
  - mpp_bridge `_PIN` at src/schedule_forensics/lodestar/mpp_bridge.py:262.

### Installers: tests/installer/test_installers.py

- :75-90: the embedded wheel decodes and names pyproject's version.
- :93: all three families embed the same wheel.
- :127-169: the embedded wheel is byte-identical to src/schedule_forensics/**, so any src change goes red until the close-out rebuild.
- :461-477: the MPXJ URL is pinned to a 40-hex commit.
- :481-538: the pin is not a shallow-graft boundary, and its tree equals HEAD's when present (skips otherwise).
- :734-756: the banner and "installs exactly" carry the wheel's version.

### tests/audit/test_audit_20260923_doc.py:990-1035 (DOC-014)

- Every "Highest ADR N. Version V." in docs/STATE/NEXT-SESSION-PROMPT.md must equal the highest ADR on disk and pyproject's version.
- The current line is :870-871.

### tests/test_state_docs.py

- :43: ADR numbers are unique.
- :77-90: HANDOFF.md mentions `ADR-<latest>`.
- :93-107: SESSION-LOG.md mentions `ADR-<latest>`.
- :110-138: HANDOFF's section above `# (prior)` contains pyproject's version, boundary-anchored.
- :141-164: HANDOFF.md is at most 64 KB with exactly one `# (prior)` heading.

## 8. What I could not determine (UNVERIFIED)

- CI's exact check count on #762 and #764. I computed 25 plus 2 installer-smoke; nothing recorded it.
- Whether VERSION reaches studio_state (the H_DIGESTS and BASE_ONE_FILE "state" digests). INFERRED not, because neither was re-pinned at 2.6 → 2.7 for the version alone.
- I did not run any test. Every assertion above is read from the source.
- The full stage-1 builder briefs for build 1. They are in the lead's uncommitted scratchpad (ADR-0577:13-16).

## 9. From memory

These are from the repo's memory notes, not the tree.

- **Close-out timing** (project_first_push_state_docs_stand_alone.md): the operator has merged within seconds of `check` going green. The first push's state docs must therefore be true on their own, and adversarial review must finish before any push can go green.
- **Merge ownership** (feedback_lead_owns_pr_merges.md): the lead squash-merges only when all gates hold (CI green on an up-to-date head, not WIP, its session finished, docs true, an independent review). The operator should be given a test build early in each stage.

Nothing new to save to memory.