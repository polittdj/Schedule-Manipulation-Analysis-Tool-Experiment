# Handoff — 2026-12-04 (c) (the upload page names the settings the Java lookup passed over: ADR-0556's naming whole, once per upload; every cut refusal marked `…` with its whole reason behind a closed "Show the full reason"; a long setting can no longer widen the page · ADR-0562 · v1.0.314 · #746 merged; brought up to `main` @ `34fdf5a4`)

> **A UI follow-up to ADR-0556 (pull request #746), beside the AUDIT-2026-09-23 campaign.** Branch
> `claude/upbeat-darwin-7d69b9`, from `main` @ `5b907599`, brought up to `main` @ `34fdf5a4` (#746 merged) by a merge
> commit; draft pull request #751 — **session A172 merges** (the operator, asked in this session on 2026-12-04: "YES",
> A172 is the one merge coordinator). **Numbers assigned by A172 so the queue stops colliding:** ADR-0562 and v1.0.314
> (#752 holds ADR-0562, #753 ADR-0561 / v1.0.315, #748 v1.0.314). With #746 on `main`, the seven tests that waited for
> its naming run green; when CI is green on this head, the description opens with `READY FOR A172 TO MERGE` and
> nothing more is pushed.

**Recorded first — pull requests #747 and #746 merged (observed through the API).** #747 (documents only, the record
of #744) was squash-merged as `a4ac3e56`; #746 (ADR-0556, v1.0.312) was squash-merged at 2026-12-04 17:38:05Z as
`34fdf5a4` (by the coordinator, under the operator's account). `main`'s CI #2136 (47389113724) and installer-smoke
#891 (47389112603) for `34fdf5a4`: IN PROGRESS at 17:46Z (not measured here; the next work commit owes their conclusions).

**Recorded first — pull request #749's merge (owed by this work commit, observed through the API).** #749 (ADR-0559,
v1.0.311) was squash-merged by the operator at 2026-12-04 12:47:31Z as `5b907599` (parent `676ee840`), 81 seconds after
its 11 checks went green (12:46:10Z); squash tree `755f9226` is identical to its head `68715973`'s; the squash message
carries no model name. `main`'s installer-smoke #883 (47337543715): success; `main`'s CI #2118 (47337543717):
success (completed 2026-12-04 14:13:22Z).

**What happened.** ADR-0556 decision 5 scoped this follow-up: the upload page kept the first 160 characters of a
refused file's reason, and the naming of the settings the Java lookup passed over starts at character 445. Re-measured
on a scratch merge of `main` + #746 (never pushed) with #746's own Java-less machine: a 686-character, one-line reason;
the row showed 187 characters ending `No admin rights? Extra`; no naming on the page. The plan's premise "add the naming
to the row" fell to the class beside the case — the capability is probed once per ingest (ADR-0293), so a folder of
N `.mpp` would repeat it N times — and a real-browser stress (a 240-character `JAVA_HOME`) found the naming could
widen the page to 2,327 px on a 1,280 px viewport.

**What landed (ADR-0562).** `web/app.py::_refusal_parts` splits a reason: the file's row is the first line up to the
naming, at most 160 characters (the same characters as before), `…` when cut — every cut refusal is now marked; the
naming (`Passed over: … Give the full path.`) is shown whole, escaped, in a `.notice.err` row of its own, once per
distinct naming per upload (`_Flash.passed_over`, `chrome._flash_html`); the reason's middle is not on the page as the
operator reads it — each row that shows less than its reason carries the whole of it (every line, escaped, ≤ 4,000
characters and the count of the rest) behind a closed "Show the full reason", the house `.explainer` (`_Flash.disclosed`);
`.notice` gained `overflow-wrap:break-word`. JSON answer, redirect, log line, importers and `engine/` unchanged.

**Verified.** Red first, each tree's `src` pinned and checked by `__file__`: `test_upload_passed_over.py` 15 failed / 1
passed on `main` + #746 and on `main`; after, 17 passed on `main` + #746 and 14 passed / 3 failed on `main` (the three
that need a naming). `test_upload_passed_over_browser.py` (real chromium, the upload through `#fileInput`, four themes):
4 failed before; 4 failed BY NAME with the fix and without the CSS line (ink 279–2128 px in a 264–1252 px box); 4
passed after; 4 failed on `main`. Mutants 12/12 killed. Scratch renders: one file / three files / the long word, four
themes, UI scale 90 / 100 / 125 % — the naming once, 0 clipped, no sideways scroll, `var(--bad)`, 0 page errors.
**The disclosure round** (after the operator's rulings; a fresh union with #746's head `d81a1732`, which now merges into
`main` cleanly): red first on this branch's committed code 25 failed / 2 passed → 27 passed; the oracle "closed means no
box" fell — chromium keeps a closed text's laid-out box (840 × 139 px) — so the measure is `checkVisibility()` and the
disclosure's own height (39 px closed, 191 px open); opened from the keyboard it is inside its row in all four themes;
22 of 22 mutants killed; on `main` alone the same 7 #746 tests are red and nothing else (443 passed across the touched
modules, the installer lockstep and LODESTAR; `pytest --collect-only` 9,091). The wheel and the nine installers were
rebuilt after the last `src/` edit (still v1.0.314: unreleased).
Full gate on the code-final tree (`c4bdefdd`): ruff (0.16.9 and 0.16.10), ruff format (1,478 files),
mypy --strict (190 source files), bandit and `node --check` exit 0. pytest, measured before the documents were
written: 8,943 passed, 20 skipped, 108 xfailed, 14 failed, exit 1 — the 7 that need #746 (by design), the 2
state-document guards this commit satisfies (`test_handoff_top_section_pins_the_current_pyproject_version`,
DOC-014), and 5 that fail identically on pristine `main` @ `5b907599` in this container (the `pdfdetach` pair — a
wrapper that quotes names and refuses `-saveall`; `test_onepager_caption_browser` [3]/[40] — a box 0.52 px over
its band; `test_r10_performance_contract` [jarvis] — 2 tiles for 1), the three browser ones green in CI's
`browser` job. Parity (`pytest -m parity`): 280 passed, exit 0. CI on `c4bdefdd`: `floor` and `test (3.13)` 5
failed / 8,236 passed (the 3 + the 2; coverage 96.06 %), `browser` 4 failed / 804 passed / 0 skipped (the 4),
`cui-guard`, `linux`, `windows` and LODESTAR on 3.10 ×3 green.

**After merging `main` @ `34fdf5a4` (ADR-0562 / v1.0.314, as assigned):** this PR's two modules 27 passed (the seven that waited for #746 now green); with #746's Java-search, probe, installer-lockstep, LODESTAR, import-feedback, state-document, standing-rule, audit and guard suites: 711 passed + the CUI census, which read the in-flight merge's 3-stage index (28 = 14 files x 2) and passed 179/179 once staged; ruff, format (1,481 files), mypy --strict, bandit, `node --check` exit 0; the wheel and the nine installers rebuilt at v1.0.314 last.

**The operator ruled, in this session:** (1) A172 is the one merge coordinator — "YES"; (2) the reason's middle — "do
what you recommend and follow best practices": the closed disclosure above; (3) grouping identical refusals — their
machine has Java, so it never arises for them: nothing changed. **Still open:** the fixed CPU/RAM HUD overlaps page
content at the viewport's corner (every page, before this).

**Traps this session paid for, by name.**
* **The editable install imports the CHECKOUT's `src`.** A scratch worktree is measured only with
  `PYTHONPATH=<tree>/src`, confirmed by `__file__` — the first red-first run "on the union" measured `main` twice.
* **A brief's premise about `main` is testimony:** ADR-0556 was on a conflicted draft, not `main`. The dependency is
  carried by red tests that name #746, not by a title (a "do not merge" title has not held here).
* **The installers in a shallow clone:** the MPXJ pin fetched into a scratch bare repository (blob-less, promisor) and
  `GIT_ALTERNATE_OBJECT_DIRECTORIES` + `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a` — never into the clone.
* **A mutant equivalent through the route is still a trap in the unit** (M10: the renderer's guard) — test the unit.

**Next.** CI green on this head → the description's first line becomes `READY FOR A172 TO MERGE`, nothing more is
pushed, and A172 merges it in its turn. Nothing is asked of the operator. POLARIS work then winds down until LODESTAR
2.5.0 ships (the operator's ruling, relayed by A172 at ~17:00Z).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
