# LODESTAR 2.4 — where the build stands, for the session that picks it up (WORKING FILE: deleted at close-out)

Written by the lead of session 1 (2026-12-01 19:50Z → 2026-12-02), kept current as the session went. If the "state"
section below is older than the branch's last commit, the commits are the truth: read `git log` first.

## Session 2 (2026-12-02, from 13:25Z) — what it did; where it differs from session 1's lists below, THIS wins

Session 2 (on Opus 5.5, the operator's ruling) audited this hand-off against the live tree before touching it.

- **`main` moved again:** #740 squash-merged at 13:01:42Z as `92d64277` (ADR-0552, v1.0.303, LODESTAR 2.2.2; tree
  `c7e3afd7` = its head `c9163d3d`); `main`'s CI #2077 for it: success. **Step 0 below is DONE:** this branch merged
  `main` @ `92d64277` (one merge, as step 0 asked). Its two conflicts: `tests/ai/test_txlog_law1.py` (main's
  name-reading census; the bridge pinned as `{subprocess.Popen, subprocess.run}` — exactly what the walk derives;
  shown to bite both ways) and `lodestar/LODESTAR.pyz` (rebuilt, never a side: 1,391,619 bytes, 57 members).
  Local checks on the merged tree (merge commit `810cbabe`): `tests/lodestar`, the reader and slack suites, the census,
  the windowless guard, `tests/guards`, the state documents and `tests/installer` — 1,476 passed and ONE red, the
  installer lockstep (expected until close-out: the three new `src/` files are not in the installers' wheel). A
  blocklist red in the same run was MY artefact (the resolved files not yet `git add`ed: `git ls-files` listed both
  unmerged paths three times) — staged, `tests/guards/test_precommit_blocklist.py` 98 passed. CI on the push: not
  read when this was written — read the run for the head that carries this line.
- **CI on `7a3cc6b4` (run #2079):** three reds on `test` ×2 and `floor` — the installer lockstep (expected until
  close-out) and two bridge real-JVM tests (`test_a_real_mpp_converts_…`, `test_a_real_refusal_leaves_no_copy_…`):
  G16 refused the runner's own Java, because GitHub's Ubuntu image ships every JDK under `/usr/lib/jvm` world-writable
  (`temurin-25`'s `bin/java` `-rwxrwxrwx`). Reproduced here by making this container's only JDK world-writable (the
  same `BridgeError`; restored, green). Fixed as #741 fixed it — `sudo chmod -R go-w /usr/lib/jvm` before the suite
  in `ci.yml`'s `test` and `floor`, the SAME step text (so the two merge cleanly); #741's run proved it on the image.
  (Session 2 had first assumed these tests skip on CI; they do not — `Project5_TAMPERED.mpp` is committed.)
- **The dates patch still applies cleanly** on `main` @ `92d64277` (`git apply --check`; none of its 37 files moved).
- **N2 is ruled — G21** in `CONTRACT.md` (the check belongs to its ITEM, per ADR-0526). **N1 is still owed** at the
  dates merge (step 2): the glow test's precondition pools start and finish runs, so no slide guarantees an INSIDE
  FINISH run; make the precondition per kind (`start`/`finish` × inside/outside), add a bar that ends at the slide's
  right edge, and show a finish-inside-glows mutant red BY NAME (`pptx.py`'s one line `glow=not inside` decides both).
- **#741 (the product's import path) was updated by session 2 and waits on the operator:** it merged `main`, closed
  four holes in its POSIX converter guard (another account's primary group — the review finding; POSIX ACLs; a
  link's real target; `.JAR` / jar-named folders) by porting THIS branch's bridge judgment, and now judges the
  product's Java runtime like the bridge (C5); v1.0.304. **When #741 lands, this branch must:** merge `main` again;
  **retire or re-pin its red control** `test_red_control_the_products_substring_test_lets_utf16_through` (both
  parameters, `tests/reports/test_schedule_read.py` — it pins the substring defect ADR-0550 fixed); re-run the G14
  refusal differential against the new `importers/mspdi.py`; reconcile G15–G17 — the product's judgment is now the
  bridge's, with three differences on purpose (group write trusted for the RUNNING user's private group, the bridge:
  the OWNER's; a refused Java named, not passed over; no `java -version` in the product's probe).
- **Stage B's "harden xlsx_read/pptx_read" item is DROPPED:** #740 did it (ADR-0552), and it is on `main` now.
- **Numbers taken:** ADR-0547–0552 (0550–0551 in #741); versions through **1.0.304** (#741). Next free: ADR **0553**,
  version **1.0.305** — re-check open pull requests first. The LODESTAR 2.3 unit (`claude/lodestar-app-updates-q4xos3`,
  no pull request, last commit 2026-12-02 02:36Z) holds no ADR yet; CONTRACT.md's sequencing note covers it.
- **C6, at the operator's request ("judge every link on the converter's path") — DONE in the bridge here and in the
  product in #741, ONE design** (`_links_on_the_way`, the same text in both modules): a jar that is a link through
  ANOTHER link kept in a folder another user can write (`lib/a.jar -> /srv/l/a.jar`, `/srv` world-writable, `l` a
  link to this user's folder) resolved to a safe real path and was TRUSTED by both — another uid really swapped `l`
  (kernel proof, on a copy). Now every link met while resolving is judged (its owner, then its folder with every
  folder above it) before the real path. Bridge: 3 tests red on `810cbabe` (one root-only, it skips where the suite
  is not root), their twins green, 219 passed after; four mutants caught by 2/1/1/1 named tests; the kernel tree
  refused; `LODESTAR.pyz` rebuilt (1,394,079 bytes). Ruling G22 records it. **AV2-01** (a link inside the
  converter's tree swapped between the judgment and the JVM's start) is very likely closed by it — UNVERIFIED:
  re-run AV2-01's own reproduction (`wip/notes/A-verify2.md`) before calling it closed. **When #741 and this branch
  are both on `main`:** add a test holding `_links_on_the_way` identical in the two modules.

## Read, in this order

1. `docs/STATE/lodestar-2.4-build/CONTRACT.md` — the operator's ask (verbatim), the operator's FIVE rulings
   (verbatim), flags G1–G20 (G12–G20 are lead rulings of 2026-12-02, each reversible by the operator), the design
   D1–D7, the stage plan and the re-planned order.
2. `docs/STATE/lodestar-2.4-build/STAGE-RULES.md` — how every stage works (ownership, no git writes by stages,
   `PYTHONPATH` in a worktree, one heavy process at a time, notes as you go, what to do after a restart).
3. `docs/STATE/lodestar-2.4-build/wip/notes/*.md` — every stage's notes (testimony, not findings).
4. `docs/STATE/lodestar-2.4-build/wip/dates-layout.patch` — the WHOLE dates-at-the-bar work (layout, oracle, five
   painters, pins), kept OUT of the tree until the merge; `git apply` restores it on `main`'s files.

## State (session 1's last update — check it against the branch)

- Branch `claude/nice-fermi-vwsjau`, draft PR #738 (titled WIP — do not merge). Every head since `ff85d5f1` is a
  `[skip ci]` checkpoint except where a commit says otherwise; the last CI run (on `44c63ed1`) was red on exactly
  two tests, both since addressed in the tree: the Law-1 census (the bridge is now registered) and the installers'
  embedded-wheel lockstep (rebuilt LAST, at close-out). One PR comment says so.
- **Stage A (schedule core) — built, attacked three times, fixed twice; pushed for CI at the commit that adds
  this line.** `reports/schedule_read.py` (std-lib MSPDI reader; refuses every file the product refuses — G14),
  `reports/schedule_slack.py` (driving slack, a replica of `engine/driving_slack.py`: 0 mismatches over 75,338
  values on the 29 tracked fixtures), `lodestar/mpp_bridge.py` (Java 17+ and the vendored MPXJ converter in a
  private temp folder; G15–G17; its docstring's "Stated limitations" section is for the ADR and README), all in
  `lodestar/LODESTAR.pyz` (1,387,157 bytes, rebuilt by the third re-check) and in the Law-1 transport census.
  OPEN from the third re-check (`wip/notes/A-verify2.md`): **AV2-01 should-fix** — a link inside the converter's
  tree swapped between the safety judgment and the JVM's start ran another user's class (time-of-check /
  time-of-use; consider running a private COPY of what was judged, or judging that no other user can change any
  link or its folder). AV2-02 (the round-2 fixer overwrote one test) is FIXED by the lead: the test restored
  unchanged, red under a mutant that stops judging who can change a Java, green on the code. Notes for the README
  / G17 wording: the sweep removes only folders older than 300 s (a restart within 5 minutes keeps it); SIGQUIT
  and SIGUSR1 act as hard kills; after `kill -9` of the converter the message blames the file; the
  `java -version` probe child can outlive LODESTAR (no schedule data). The lead's own run on this tree: the bridge,
  census, windowless and archive tests — 258 passed; whole-tree ruff and format clean.
- **Stage D1 (dates at the bar) — DONE and independently re-checked, in the WORKTREE only** (`<scratchpad>/wt-dates`,
  branch `wip/dates-2-4`; the patch above is its copy in the branch). Layout + oracle + reconcile + both painter
  stages done and attacked; stage D1c (workflow `wf_0ab4f5c1-bfa`, notes `D1c-layout.md`, `D1c-paint.md`,
  `D1c-verify.md`) fixed what the attack found: ruling 5's fallback (never inside a bar), names kept by their own item
  (the Arial census cases), G19 contrast ink, G20 switch = whole slide, the four tests the attack found red.
  **D1c's independent re-check finished 2026-12-02 08:07Z and refuted none of it; it changed no file.** The lead then
  proved the saved patch current: on a fresh checkout of `78685917`, all 37 files differ from the worktree before
  `git apply` and 0 differ after. The re-check left four NOTES, none a product fault (`wip/notes/D1c-verify.md`):
  **N1** — the glow test (`tests/reports/test_onepager_links.py::test_labels_outside_their_bars_and_type_tags_glow_and_nothing_else_does`)
  never sees a FINISH date inside its bar, so a mutant that glows one passes it (a coverage gap; the product is right:
  one line, `pptx.py` `glow=not inside`, decides both dates); **N2** — timeline-056's milestone label stands nearer
  DESIGN's diamond than its own only if the label's check counts as part of the label (identical on `main`; the
  oracle and the PDF census read the check's role differently — this needs a ruling); **N3** — compare-058 takes a
  line of its own with ~470 pt free on its left, because 2.2's rule takes a side only where the row ends with the
  current bar (1 of 147; 2.2's rule, which D1c did not touch); **N4** — the attack's own pdfcheck/pptxcheck report
  false failures (checker artefacts, each opened; fix them before they ever become gates).
- If the scratchpad is gone (new container), the worktree is gone too: recreate it from `main` @ `78685917` and
  `git apply docs/STATE/lodestar-2.4-build/wip/dates-layout.patch`.

## Next, in order (session 1's list — step 0 is DONE and N2 is ruled; session 2's section above wins where they differ)

0. **FIRST: merge `origin/main` into the branch (a merge commit, never a rebase).** `main` moved to `7b05064a`
   (Law-1 transport census reads names, ADR-0547; LODESTAR's 3.10 floor on Linux, Windows and macOS, ADR-0548;
   the windowless guard reads names, ADR-0549) — the PR is `dirty`, so GitHub creates NO CI run for any push until this is
   done (that, not only the skip marker, is why `b75e3803` and `5298a91a` got none). A dry merge names ONE conflict:
   `tests/ai/test_txlog_law1.py` — keep `main`'s name-reading census and register `lodestar/mpp_bridge.py` in its
   new form (the bridge spawns via `subprocess.run(` and `subprocess.Popen(`); `tests/lodestar/test_lodestar_pyz.py`
   auto-merges. Check `main`'s new 3.10-floor job against the three new archive members; rebuild
   `lodestar/LODESTAR.pyz` if `main` changed any member; ADR numbers up to at least 0552 are TAKEN (see "Other
   sessions in flight" below) — `git fetch` and list the open pull requests before numbering this unit's ADR. If #740
   or #741 has merged by the time you start, merge THAT `main` (one merge, not two). Then push without `[skip ci]`
   and read the run.
1. Stage D1c is finished and re-checked (above): nothing is left red. At the merge (step 2), close N1: give the glow
   test a slide with a finish date inside its bar and show it red under the re-check's `finish-inside-glows` mutant
   (`D1c-verify.md` names the mutant and its pytest plugin). Rule N2 as lead and record it as a flag in `CONTRACT.md`
   (reversible by the operator, like G12–G20). N3 and N4 need nothing now.
2. **Merge** the dates work into the main tree BEFORE stage B (B edits `reports/onepager.py` too): apply the
   worktree's diff, rebuild `lodestar/LODESTAR.pyz` once, run the combined targeted tests (tests/reports,
   tests/lodestar, tests/web/test_onepager*, tests/guards, the census), whole-tree ruff + format, mypy, bandit.
   Push WITHOUT `[skip ci]`; read the run's own log lines.
3. Stages B (the document carries its schedule, record format 4, actions, the server's sniff and 64 MB cap, the
   tables' columns, harden `reports/xlsx_read.py` / `pptx_read.py` against the UTF-16 DOCTYPE bypass — BUT PR #740
   does exactly that: if it has merged, take its guard and drop this item; if it is still open, do not duplicate it),
   C (the
   studio: load `.mpp` / `.xml`, field mapping, extras, the Compare driving-slack controls, disabled states for an
   Excel + `.mpp` mix; HTML-escape every BridgeError), D2 (progress shading, extras and slack on the slide, the
   five painters), E (whole-unit attack), F (close-out: LODESTAR 2.4.0 and the NEXT FREE product version — 1.0.302 and
   1.0.303 are TAKEN by #741 / #740, so re-derive it then, README / USER-GUIDE §12c /
   DESIGN-SYSTEM §7c — three sentences still describe the dates as part of the label — the ADR, the state
   documents, wheel + nine installers LAST).
4. **Owed in the first state-document commit:** PR #737's merge (squash `78685917`, tree identical to its head
   `73e85d77`, merged 83 s after its checks went green), `main`'s run #2062 = success, and `main`'s run #2064
   (46720873372) for `78685917` = SUCCESS, all six jobs, completed 2026-12-01 20:24:52Z.

## Other sessions in flight (seen 2026-12-02 ~08:20Z — re-list the open pull requests, this goes stale)

Both PRs were `clean` (mergeable) then, and both had merged `main` @ `7b05064a`. Whichever of them lands, THIS branch
lands after it: re-merge `main`, then rebuild `lodestar/LODESTAR.pyz` with `tools/lodestar/build_lodestar.py` (never
pick a side of a binary conflict) and, at close-out, the wheel and nine installers.

- **#741** `claude/happy-dirac-ni70ma` — ADR-0550 (the schedule import path hardened: a parser-level DTD guard,
  documented converter layouts, a private JVM folder) and ADR-0551 (PEP 639 licence metadata); v1.0.302. Changes
  `importers/mspdi.py` and `importers/mpp_mpxj.py` (this looks like session 1's spawned product task for the G14
  findings). After it merges: **re-run the G14 refusal differential** (`reports/schedule_read.py` must refuse every
  file `importers/mspdi.py` refuses, and the product may now refuse more), and reconcile `lodestar/mpp_bridge.py`'s
  converter layouts (G16) and private folder (G15/G17) with the product's now-documented ones.
- **#740** `claude/laughing-galileo-l1qboq` — ADR-0552 (the workbook and deck readers' DTD guard is the parser's,
  not a byte test); v1.0.303 and **LODESTAR 2.2.2**. Changes `reports/xlsx_read.py`, `reports/pptx_read.py` (stage
  B's hardening item), `lodestar/LODESTAR.pyz`, `lodestar/README.md`, `web/lodestar_shell.py`,
  `tests/lodestar/test_lodestar_launch.py` and `tests/lodestar/test_lodestar_surface_uid.py`. Expect conflicts with
  stage C (the studio) and stage F (the README).

## Still the operator's

- ADR-0545's F1–F6, the header price, R3, the D8 list; ADR-0546's "byte for byte" wording (the record vs the part).
- G7 (how ruling 3 on extra fields was read) has never been confirmed or corrected.
- Every lead flag G12–G20 is the operator's to reverse.

## Traps paid for in session 1

- Commit identity: the environment's `GIT_AUTHOR_*` / `GIT_COMMITTER_*` override git config; commit with
  `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git commit ...` so the
  commit is `Claude <noreply@anthropic.com>` and signed (the stop hook checks both). No model name in any commit.
- The container restarted at 00:10Z and 01:24Z (cause not known; the kernel build changed across one). Keep every
  stage's notes current and the worktree's patch in the branch.
- Never commit scratch scripts into the tree: CI's whole-tree `ruff check .` failed on them once (368 errors).
- A mid-stage checkpoint the stop hook forces carries `[skip ci]`; a finished stage runs CI.
- **A `[skip ci]` push right after a CI push can swallow the CI run.** b75e3803 (stage A, pushed FOR CI) got no
  run at all: the docs-only `[skip ci]` commit pushed a minute later became the PR's head before GitHub processed
  the event, and the skip marker was read off THAT head. After a push meant for CI, push nothing until
  `gh api repos/<repo>/actions/runs?head_sha=<sha>` shows the run. Never an empty commit to kick CI.
- The previous model hit its usage limit mid-stage (it resets 2026-12-03 05:00Z); the operator ruled "continue
  using Opus 5.5". ADR-0240 asks for the strongest available model on parity / engine work: ask the operator which
  model to use if that question is open again.
