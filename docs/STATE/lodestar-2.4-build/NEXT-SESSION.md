# LODESTAR 2.4 — where the build stands, for the session that picks it up (WORKING FILE: deleted at close-out)

Written by the lead of session 1 (2026-12-01 19:50Z → 2026-12-02), kept current as the session went. If the "state"
section below is older than the branch's last commit, the commits are the truth: read `git log` first.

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
- **Stage D1 (dates at the bar) — in the WORKTREE only** (`<scratchpad>/wt-dates`, branch `wip/dates-2-4`; the
  patch above is its copy in the branch). Layout + oracle + reconcile + both painter stages done and attacked.
  Stage D1c: BOTH FIXERS FINISHED by 06:35Z and their work is in the patch (refreshed then); its independent
  re-check (`D1c-verify.md`) was still running when session 1 handed off — read its notes if they landed in
  `wip/notes/`, otherwise RE-RUN that re-check before the merge. Stage D1c was launched (workflow `wf_0ab4f5c1-bfa`, notes `D1c-layout.md`, `D1c-paint.md`,
  `D1c-verify.md`): ruling 5's fallback (never inside a bar), names kept by their own item (the Arial census cases),
  G19 contrast ink, G20 switch = whole slide, four tests the attack found red.
- If the scratchpad is gone (new container), the worktree is gone too: recreate it from `main` @ `78685917` and
  `git apply docs/STATE/lodestar-2.4-build/wip/dates-layout.patch`.

## Next, in order

0. **FIRST: merge `origin/main` into the branch (a merge commit, never a rebase).** `main` moved to `7b05064a`
   (Law-1 transport census reads names, ADR-0547; LODESTAR's 3.10 floor on Linux, Windows and macOS, ADR-0548;
   the windowless guard reads names) — the PR is `dirty`, so GitHub creates NO CI run for any push until this is
   done (that, not only the skip marker, is why `b75e3803` and `5298a91a` got none). A dry merge names ONE conflict:
   `tests/ai/test_txlog_law1.py` — keep `main`'s name-reading census and register `lodestar/mpp_bridge.py` in its
   new form (the bridge spawns via `subprocess.run(` and `subprocess.Popen(`); `tests/lodestar/test_lodestar_pyz.py`
   auto-merges. Check `main`'s new 3.10-floor job against the three new archive members; rebuild
   `lodestar/LODESTAR.pyz` if `main` changed any member; ADR numbers up to at least 0548 are TAKEN — `git fetch`
   and list the open pull requests before numbering this unit's ADR. Then push without `[skip ci]` and read the run.
1. Read the two running workflows' results (their journals, or the notes files). Fix anything they left red.
2. **Merge** the dates work into the main tree BEFORE stage B (B edits `reports/onepager.py` too): apply the
   worktree's diff, rebuild `lodestar/LODESTAR.pyz` once, run the combined targeted tests (tests/reports,
   tests/lodestar, tests/web/test_onepager*, tests/guards, the census), whole-tree ruff + format, mypy, bandit.
   Push WITHOUT `[skip ci]`; read the run's own log lines.
3. Stages B (the document carries its schedule, record format 4, actions, the server's sniff and 64 MB cap, the
   tables' columns, harden `reports/xlsx_read.py` / `pptx_read.py` against the UTF-16 DOCTYPE bypass), C (the
   studio: load `.mpp` / `.xml`, field mapping, extras, the Compare driving-slack controls, disabled states for an
   Excel + `.mpp` mix; HTML-escape every BridgeError), D2 (progress shading, extras and slack on the slide, the
   five painters), E (whole-unit attack), F (close-out: version 2.4.0 / 1.0.302, README / USER-GUIDE §12c /
   DESIGN-SYSTEM §7c — three sentences still describe the dates as part of the label — the ADR, the state
   documents, wheel + nine installers LAST).
4. **Owed in the first state-document commit:** PR #737's merge (squash `78685917`, tree identical to its head
   `73e85d77`, merged 83 s after its checks went green), `main`'s run #2062 = success, and `main`'s run #2064
   (46720873372) for `78685917` = SUCCESS, all six jobs, completed 2026-12-01 20:24:52Z.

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
