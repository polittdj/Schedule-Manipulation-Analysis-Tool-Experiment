# Handoff — 2026-12-02 (e) (the product's converter and Java judged and run as ONE path: the six holes #738's reconcile found — D3, D6–D9, D15 — closed as LODESTAR's bridge closes them, each measured end to end first; the regression the first fix brought in (R10) closed red-first; the Java's INSTALLATION judgment split out at the operator's ruling · ADR-0553 · **v1.0.305**)

> **A product-hardening session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/zen-sagan-tjgge3` from `main`
> @ `b5c6aae5` (#741). The operator asked for it in LODESTAR 2.4's session 3 (#738), whose read-only reconcile of the
> product's judgment against the bridge's found the holes. The campaign's open disclosures are carried UNCHANGED in
> the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — this unit's pull request comes from `claude/zen-sagan-tjgge3` (find it by that branch name); the
OPERATOR merges. Highest ADR on disk **ADR-0553** (this unit's). Version **1.0.305**. LODESTAR **2.2.2**, untouched
(`build_lodestar.py --check`: current, 1,232,094 bytes — `importers/mpp_mpxj.py` is no archive member). Whether any
of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API, 2026-12-02 ~23:30Z):** #741 squash-merged by the operator at 18:34:59Z as
`b5c6aae5` (parent `92d64277`); its squash tree `5f3543a6` is its green head `cdaa1842`'s tree. `main`'s runs for
`b5c6aae5`: installer-smoke **#869** (46942046500) **success**; **CI #2082** (46942046384) **success**, all nine
jobs, `check` green at 19:51:33Z. Open beside this one: **#738** (LODESTAR 2.4, draft, WIP, branch
`claude/nice-fermi-vwsjau`, head `4bef1082`); it holds no ADR of its own yet, so its close-out takes the next free
number after 0553 and a version above 1.0.305.

## What this session did

- **Measured the six holes END TO END on `b5c6aae5`** (the real JVM, the vendored converter, `Hard_File.mpp`; a
  wrapper recording what the judgment judged, the JVM's class-load log or a planted program recording what ran). Five
  ran or loaded code nobody judged — D6 a converter path holding `:` (a class planted in the unjudged prefix RAN), D7
  a `lib` link to a folder made after the probe (MPXJ loaded from it, 142 tasks), D8 `SF_MPXJ_HOME=<T>/t/l/../m`
  (judged through the link, run as written), D9 the same for `SF_JAVA` with the link repointed after the judgment
  (the repointed program RAN), D15 a relative pin resolved again after a change of working folder (a planted class
  RAN) — and D3 passed an `SF_JAVA` that is not a file over for `JAVA_HOME`'s Java without a word.
- **Closed them as the bridge closes them — one path each** (`importers/mpp_mpxj.py`): `_mpxj_home` makes a pin
  absolute ONCE, as written; `_holds_a_jar` (new) requires `lib` to hold a `.jar` file; the probe refuses a converter
  path holding `os.pathsep`, reads the Java once as written, refuses one that is not a file by name, and resolves its
  REAL path BEFORE the judgment; `_find_java` returns `SF_JAVA` whenever it is set; the argv builders take the
  capability's strings verbatim. `_java_changeable_by_others(named, real)` keeps C6 for the Java (the links on the way,
  then the real path) — the bridge judges the real path alone; porting it literally would have refused LESS.
- **R10 — the first fix's own regression, found by a regression attacker:** `os.path.abspath` calls `os.getcwd()`,
  so a RELATIVE pin under a deleted working folder raised `FileNotFoundError` out of the probe, `parse_mpp` and the
  upload route ("[Errno 2]", no path). Now refused by name; two tests red first.
- **R12 / R15:** two new docstring clauses were false when executed ("names no program" — the check is "not a
  file"; "nothing is resolved again" — false for the converter's class path, whose links the kernel follows, each
  judged). Reworded. ADR-0550's "the lookup is unchanged" corrected in place.
- **SEC-F1 / R11 (pre-existing) — split out at the operator's ruling:** a JDK whose `lib` is writable by another uid
  passes the probe once `bin/java`, `bin` and the JDK folder are fixed (`libjli.so`, `libjvm.so` and `modules` load
  from there); the fix was built and attacked, and goes as its own pull request and ADR (its patch is kept outside the
  repository).
- **v1.0.305:** the wheel and the nine installers rebuilt from the final `src/` (see Traps for the shallow clone).

## Measured (this session, on the final tree unless said)

- **Red first:** the 20 new cases (section 2e of `tests/importers/test_import_path_hardening.py`) against
  `b5c6aae5`'s importer: **17 failed, 3 passed** — the 3 the C6-for-the-Java pin, green on `main` by design. On this
  tree: 20 passed; `tests/importers` + the windowless guard + the Law-1 census: **605 passed, 0 skipped**.
- **End to end:** the seven configurations (D3 twice) OPEN on `b5c6aae5`, CLOSED here (D15: the pin resolved once,
  the file converted, nothing in the second folder ran).
- **Mutants:** eleven single edits, the five importer test files whole each time (control 207 passed): ten killed by
  narrow named sets (1–6 cases); M9 (`_classpath` resolving again) survives — EQUIVALENT, its guard is M3.
- **Law 2:** all 29 tracked `.mpp`, `b5c6aae5`'s importer vs this one, batch and one-shot: 17,397 tasks each run,
  whole-`Schedule` dump hashes equal four ways for 29 of 29 (26 distinct); both argv builders byte-identical.
- **Deployed:** `tools/installer/check_deployed_mpp.py` with this module in an installer layout: exit 0 (found beside
  the venv, 142 tasks with Java 21, the refused copy gone).
- **`_links_on_the_way`:** byte-identical in this tree, `main` and #738's bridge at `4bef1082`; `_MAX_LINKS` 40.
- **The probe's cost, like for like** (`tools/mpxj` through a link): `main` 6.1–7.1 ms, this tree 6.3–6.5 ms; on the
  checkout itself 3.4–4.5 ms. "Microseconds (measured)" in `mpp_capability`'s docstring was false on `main` too.
- **Shipped:** the wheel `schedule_forensics-1.0.305-py3-none-any.whl` (2,160,922 bytes; its 282 package files equal
  `src/`); the nine installers (`.ps1` 2,893 KB, `.sh` / `.command` 2,906 KB), the MPXJ pin unchanged
  (`163d1942…`, still the commits API's last touch of `tools/mpxj`); `tests/installer` 75 passed with the pin's
  objects reachable, so its tree-equality leg ran instead of skipping.
- **The gate (the final tree, these documents included):** `ruff check .` exit 0 under ruff 0.16.9 and 0.16.10;
  `ruff format --check .` exit 0 (1,464 files); `mypy src/` (strict) exit 0, 190 files; `bandit -q -r src` exit 0,
  no issue (nosec warnings only); `node --check` 69 of 69. **The whole suite was NOT completed locally:** it was
  launched twice and killed both times by a container restart (the second launch, at 23:44:48Z, had reached 9% when
  the container restarted at 23:46:51Z). CI's run for the pushed head is the whole-suite measurement. The targeted
  battery, one pytest process, nothing deselected — `tests/importers`, `tests/installer`, `tests/guards`,
  `tests/audit`, `test_state_docs`, `test_standing_rules`, the windowless guard, the Law-1 census,
  `test_packaging_license`, `test_dependency_bounds` and every test that checks the version string (`test_smoke`,
  `test_version_chip` and its browser twin, `test_gateway_settings`, `test_settings_receipt_browser`; none
  hard-codes it): **1,186 passed, 5 skipped, 106 xfailed, 0 failed** (1,297 collected). The skips: the MPXJ pin's
  tree-equality leg ×3 (the pin is not in this shallow clone) and two `test_loopback_allowlist` cases skipped by
  design (a host `urlparse` does not read back); the 106 xfails are all the audit campaign's (`tests/audit`). With
  the pin reachable (the scratch blobless fetch as an alternate), `tests/installer` alone: 75 passed, 0 skipped — the
  wheel lockstep test among them, and red by name in a sandbox copy when one byte of a packaged `src` file changes.

## QC-3 — what the plan assumed, and what fell

- "The six holes are real" (#738's testimony) — HELD, each end to end. "The bridge reads `<link>/..` as written" —
  HELD for both pins.
- "Resolving the Java's real path first closes D9" — FELL: read through the link, the link before `..` is consulted
  unjudged. The path is read as written too.
- "Port the bridge's Java judgment literally" — FELL: it would drop C6 for the Java. Kept, pinned by a test green on
  `main` that only mutant M8 turns red.
- "Read `JAVA_HOME` as written inside `_find_java`" — FELL: the product never tries the next candidate, so it would
  fall through to `PATH` in silence. The probe reads what was found, once.
- "The fix brings in no regression" — FELL (R10). "The new docstrings are true" — FELL twice (R12, R15).

## For the operator

- **Yours to rule:** an `SF_JAVA` naming a Java FOLDER (`bin/java` inside) — the bridge uses it, the product refuses it
  by name (it never used one); not pinned by a test. And, carried: ADR-0545's F1–F6, the header price, R3, the D8
  list; ADR-0546's "byte for byte" wording.
- **SEC-F1 / R11** waits for its own pull request and ADR, per your ruling.

## For #738's session (LODESTAR 2.4), when this lands

- **The bridge has R10 too** (measured on a copy by this unit's regression attacker): `capability()` raises
  `FileNotFoundError` with a relative `SF_MPXJ_HOME` and a deleted working folder, though documented "Never raises".
  The product's `_relative_pin_reason` and its two `try`/`except OSError` are the model.
- **Two more product/bridge differences, on purpose:** the product judges the links on the way to the Java as well
  as its real path; it refuses an `SF_JAVA` that names a folder. Re-run the G15–G17 reconcile on this module. What
  #738's `test_lodestar_mpp_bridge.py` reads of the product (`_links_on_the_way`, the install-root tuples,
  `_java_version_key`, `_find_java` with a pinned FILE) is not moved by this change — read at `4bef1082`, not run.
- **Numbers taken:** ADR-0547–0553; versions through 1.0.305. `git fetch` and list the open pull requests first.

## Open · UNVERIFIED · deferred

- **Carried, measured, not fixed:** R13 — a `JAVA_HOME` of the form `<link>/..` whose written reading holds a `java`
  and whose reading through the link does not is passed over for `PATH`'s Java in silence (`main` and this tree
  alike); R12 — an `SF_JAVA` that is a file but no program passes the probe and fails to start at conversion;
  `test_every_path_the_jvm_is_given_is_absolute`'s docstring cites four `abspath` calls (two are gone), and the
  hardening module's docstring says "four defects" above five points.
- **Filed as a separate task, not touched here:** the Path page shows `int()` of driving slack
  (`web/driving.py:291`; #738's G23: a sub-day NEGATIVE slack shows as 0 there).
- **UNVERIFIED:** Windows (`;` as the path separator, the D3 / D7 / D15 rules, the capability's `abspath` Java — and
  on Windows no test covers the probe's Java `abspath`), macOS, an MSPDI written by MS Project itself, Java builds
  other than this host's (OpenJDK 21.0.13.1, Ubuntu 24.04's package); D9's race is proven with a deterministic hook,
  not two accounts racing.
- **Carried from the previous handoff (now in the archive):** a directory service that does not enumerate its
  accounts; macOS ACLs and its `/usr/bin/java` stub; Windows kill-wait and the `C:\` premise; a UTF-16 MSPDI WITH a
  byte-order mark refused as malformed; `fastapi` 0.142+ hard-requires `opentelemetry-api` while `net_guard` checks
  declared dependencies only (its own pull request).

## Traps this session paid for, by name

- **The clone is shallow and the MPXJ pin is not in it.** Do NOT `git fetch --depth=1` the pin into the clone: it
  becomes a graft boundary and `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` fails (the
  2026-12-02 (c) session measured it). Fetch its commit and trees into a SCRATCH bare repository
  (`--depth=1 --filter=blob:none`, with `remote.origin.promisor` and `extensions.partialClone` set: 228 KB), then
  `GIT_ALTERNATE_OBJECT_DIRECTORIES=<scratch>/objects SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a python
  tools/installer/build_installers.py dist/wheel/<wheel>` — the build verifies the pin's `tools/mpxj` tree is this
  tree's (`ce261eff`).
- **`python -m build` is not installed:** a scratch venv with `build` leaves the system untouched. The build writes
  `build/` and `src/schedule_forensics.egg-info/` into the tree, and an egg-info under `src/` changes what
  `importlib.metadata` answers whenever `src` is on `PYTHONPATH` — remove both after the build.
- **Normalizing a path is I/O.** `os.path.abspath` of a relative path calls `os.getcwd()`, which raises when the
  working folder is gone (R10).
- **`abspath` and `realpath` are two readings of one path**, and they disagree on `<link>/..`: choose one reading per
  path and judge THAT string; a second reading anywhere later is a second, unjudged path.
- **Two `ruff` binaries on PATH** (0.16.9 shadows 0.16.10): run both, or `/usr/local/bin/ruff`.
- **Commit identity:** the environment's `GIT_AUTHOR_*` / `GIT_COMMITTER_*` override git config; commit with
  `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git commit …`.

## Next

1. Steward this pull request to green on its FINAL head — eleven checks (it changes `installer/**`): `test` ×2,
   `floor`, `browser`, `cui-guard`, `lodestar on Python 3.10` ×3, `check`, installer-smoke `linux` + `windows`. The
   OPERATOR merges; then record its squash SHA, the tree comparison and `main`'s runs in the next work commit.
2. SEC-F1 / R11 as its own pull request and ADR, on `main` after this lands (the operator's ruling).
3. LODESTAR 2.4 (#738) continues on its own branch (`docs/STATE/lodestar-2.4-build/NEXT-SESSION.md`).
4. The audit campaign is where the kickoff prompt's resume line says.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
