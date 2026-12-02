# Handoff — 2026-12-02 (c) (#741 brought up to `main` @ `92d64277`, and its converter guard made TRUE: four ways another account could change what the JVM loads — each proven with the kernel, each already refused by LODESTAR's bridge — closed; the Java runtime judged like LODESTAR's (C5); every link on the way judged (C6) · ADR-0550 amended · v1.0.304)

> **A merge-and-audit session on pull request #741, outside the AUDIT-2026-09-23 campaign.** The operator's ask:
> resolve #741's conflicts with `main` and "audit everything before continuing … assume nothing". Branch
> `claude/happy-dirac-ni70ma` (the pull request's own; the operator ruled "push to the PRs' branches"). The campaign's
> open disclosures are carried UNCHANGED in the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — **pull request #741** from `claude/happy-dirac-ni70ma` is open, marked ready by the operator (find
it by that branch name); the OPERATOR merges. Highest ADR on disk **ADR-0552** (#740's, merged); this pull request holds
**ADR-0550** (amended here) and **ADR-0551**. Version **1.0.304** (1.0.302 was this pull request's until #740 shipped
1.0.303 first); LODESTAR **2.2.2**, untouched (`build_lodestar.py --check`: current, 1,232,094 bytes). Whether any of
this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API, 2026-12-02 ~14:10Z):** #740 squash-merged by the operator at 13:01:42Z as
`92d64277` (parent `7b05064a`); its squash tree `c7e3afd7` is its head `c9163d3d`'s tree. `main`'s run for `7b05064a`
(#739), **CI #2074** (46821082542), concluded **success** at 07:14:19Z. For `92d64277`: installer-smoke **#866**
(46887140789) **success**; **CI #2077** (46887140610) **success**, all jobs, completed 14:31:11Z.

## What this session did

- **Merged `main` @ `92d64277`** (merge commit `f92adceb`). Conflicts: the four state documents, the nine installers and
  `pyproject.toml`'s version line. Resolution: `main`'s installers and version for the merge (rebuilt and moved
  last, ADR-0148); this branch's PEP 639 license kept; `main`'s handoff section current and this branch's own moved,
  demoted, to the top of the archive (now below #740's); both session-log and lessons entries kept; the kickoff
  prompt's two sections kept (this one renumbered "eleventh") and a stray DUPLICATE of its "eighth" section — left by
  this branch's previous merge, `469e0b95` — dropped.
- **Audited what the pull request claims** — and ADR-0550's POSIX clause ("a converter another user could change is
  refused by name") was FALSE in four configurations. Each was proven with the KERNEL first (a second uid, made with
  `setgid`/`setuid` in a forked child, really changed or replaced the file) and each is refused by the judgment
  LODESTAR's bridge (#738, `lodestar/mpp_bridge.py`) already makes. On `469e0b95` the product called all four available:

  | | configuration | `469e0b95` | now |
  | --- | --- | --- | --- |
  | C0 | control: group-writable by the operator's own private group, nobody else | trusted | trusted |
  | C1 | another account's PRIMARY group is that group — the open review finding (Codex P2) | **trusted** | refused |
  | C2 | a POSIX ACL `user:<uid>:rw` (the mode reads `rw-rw-r--`: the group bits ARE the mask) | **trusted** | refused |
  | C3 | the class is a symlink to a file the operator owns, in a folder another user owns | **trusted** | refused |
  | C4 | a world-writable `lib/evil.JAR` (Linux's `lib/*` takes `.JAR`; a FOLDER named `*.jar` too — both measured, JDK 21) | **trusted** | refused |

  The operator ruled **"close all four"** (commit `e6bf2078`): the bridge's judgment ported into
  `importers/mpp_mpxj.py` with the product's semantics kept — `_private_group` reads the password database whole
  (name kept: a test patches it with `raising=False`, and a rename would have made that patch silently inert); ACLs
  (a place's own and a folder's default) read through the mask; every target judged at its REAL path with every folder
  above it; everything `-cp classes:lib/*` may load (`_loaded_from`); an unlistable folder refused with its own reason.
  **C5, at the operator's second request ("judge the product's Java runtime like LODESTAR does", commit `4065c0ef`):**
  measured first — a `java` owned by another account, named by `SF_JAVA`, was used. Now the Java the lookup finds
  is judged exactly as the converter is (one loop, `_first_changeable`: its REAL path and every folder above it),
  refused by name, and on POSIX that real path is what runs (a link changed after the judgment changes nothing).
  On purpose: a refused Java is not passed over for the next candidate, and its version is not asked (the probe
  stays spawn-free). ADR-0550 carries all of it.
- **v1.0.304:** the wheel and the nine installers rebuilt from the final `src/` (`SF_MPXJ_REF=163d1942…`, see Traps).

## Measured (this session, on the final tree unless said)

- **The new tests, red first:** 22 cases in `tests/importers/test_import_path_hardening.py`; on `469e0b95` exactly the
  13 refusals failed and their 9 twins plus the 91 earlier cases passed (one case sets a REAL ACL with `setxattr`; it
  ran here, and skips only where a file system keeps no ACL — the fake-`getxattr` cases run everywhere). Green after.
- **Ten mutants** of the new judgment, the whole module each time: every one caught by a narrow, named set (1–6
  tests), never the whole module; the module restored byte-identical from a scratch copy.
- **The kernel-proven trees, judged afresh:** C0 trusted, C1–C4 refused — the bridge's verdicts, case for case.
- **Targeted:** every module that names `mpp_mpxj` + the Law-1 census + the windowless guard + the state-document and
  license tests — 269 passed (on the final `src/`); `tests/installer` — 75 passed (the embedded-wheel lockstep included).
- **Statics:** `ruff check .` and `ruff format --check .` clean under BOTH binaries on PATH (0.16.9 and 0.16.10; 1,463
  files formatted); `mypy src/` strict, 190 files, no issues; `bandit -q -r src` exit 0; `node --check`, 69 files.
- **C5, red first:** 5 more cases on `e6bf2078` (the program, its folder, a folder above, a link into a world-writable
  folder, and the operator's own link — the LINK was in the argv), green after; three mutants (the Java never judged;
  the found path run instead of the judged one; the program judged without its folders) caught by 4, 1 and 3 named
  cases; the kernel-proven tree (a `java` owned by uid 2001) refused. Every test that faked the lookup with the bare
  string `/usr/bin/java` now names a real stand-in file (a judged lookup that names nothing is refused — measured).
- **Whole suite:** 7,523 passed, 495 skipped, 104 xfailed, 2 failed in 31:54 on the C6 tree — both `tests/reports/test_pdf_export.py` pdfdetach tests, ENVIRONMENT: this image's `pdfdetach` refuses `-save`; the same two fail identically on pristine `main` @ `92d64277`, and `main`'s CI #2077 passed them.
- **CI's own Java (found on this PR's first C5 push, `f0d8a2bf`):** the Ubuntu image ships its JDKs world-writable
  (`temurin-25`'s `bin/java` `-rwxrwxrwx`); C5 refused it — installer-smoke `linux` red, `floor` 20 failed + 13 errors.
  Reproduced locally with a `0777` `JAVA_HOME`. Fixed: `sudo chmod -R go-w /usr/lib/jvm` in `test`, `floor` and the
  smoke's `linux` leg (the fix the refusal names), and the `PATH`-faking tests made hermetic (`_find_java` reads
  `JAVA_HOME` first): 14 failures + 3 errors → 31 passed, the 3 left being the real-Java fixture, correctly refused.

## QC-3 — what the plan assumed, and what fell

- "The review finding is the one defect in the guard" — FELL: comparing the guard with the bridge's found C2–C4 (and C5).
- "The bridge's `.JAR` and jar-folder claims are measurements" — HELD: re-measured on JDK 21, each with a control.
- "Renaming `_private_group` to the bridge's name costs nothing" — FELL on reading the tests (the inert-patch trap).
- "My C3 probe measures the guard" — FELL once: the kernel proof REPLACED the target before the guard read it, so the
  guard judged the attacker's file. Re-run with the guard on a pristine tree and the proof on a copy.
- "Taking one side of a state-document conflict is safe" — FELL for `LESSONS-LEARNED.md`: Part VIII is NEWEST-first,
  the session log oldest-first; the merge put #741's older entry above #740's. Corrected in this commit.

## For the operator

- **The review thread on `_private_group` is fixed by `e6bf2078`** (C1) and left OPEN for you to resolve.
- **The squash message:** this branch's three earlier commits carry `Co-Authored-By: Claude Opus 5.5` trailers — your
  standing rule is no model name in any commit. Trim them when you squash; history on the branch was not rewritten.
- **Still yours:** ADR-0545's F1–F6, the header price, R3, the D8 list; ADR-0546's "byte for byte" wording.

## For #738's session (LODESTAR 2.4), when this lands

- **Retire or re-pin #738's red control** `test_red_control_the_products_substring_test_lets_utf16_through` (both
  parameters, `tests/reports/test_schedule_read.py`): it pins the substring defect ADR-0550 fixed.
- **Re-run the G14 refusal differential** against this `importers/mspdi.py`, and reconcile G15–G17: the product's POSIX
  judgment is now the bridge's, with differences on purpose — group write is trusted for the RUNNING user's
  private group (the bridge: the file OWNER's); a refused Java is named, not passed over for the next candidate;
  the product does not ask the Java's version (the bridge does).
- **C6 is closed in the bridge by #738 too** (session 2 put the same walk there); once both are on `main`, add a
  test that holds `_links_on_the_way` identical in the two modules.
- **Numbers taken:** ADR-0550–0552; versions through 1.0.304. `git fetch` and list the open pull requests first.

## Open · UNVERIFIED · deferred

- **C6, at the operator's third request — closed in the product** (commit `19710a4e`): a link resolved THROUGH another
  link kept in a folder another user can write was trusted (kernel-proven, product AND bridge). Now every link met
  while resolving a path is judged — its owner, and its folder with every folder above it — before the real path.
  4 tests red first (one root-only: it skips on a non-root runner), 4 mutants caught, the kernel tree refused.
  **The bridge's half rides #738** (the same walk; one design).
- **UNVERIFIED:** a directory service that does not enumerate its accounts (SSSD's default) hides a primary-group
  sharer; macOS and Windows ACLs are not read; on macOS `/usr/bin/java` is a stub that picks a JDK when it runs (the
  stub is judged, the JDK it picks is not); this pull request's CI on its new head (not run when this was written).
- **Carried from this branch's earlier handoff (now in the archive):** Windows kill-wait and the `C:\` premise
  UNVERIFIED; a UTF-16 MSPDI WITH a byte-order mark is refused as malformed (a reading change, not hardening).
- **Carried, not this unit's:** `fastapi` 0.142+ hard-requires `opentelemetry-api` (a fresh `pip install -e '.[dev]'`
  resolved fastapi 0.165.0 here) and `net_guard` checks declared dependencies only — bound fastapi first, then let the
  guard walk the resolved closure (its own pull request).

## Traps this session paid for, by name

- **CI's runner ships its JDKs world-writable.** A guard that judges the environment judges CI's too — read the
  runner before pushing such a guard; `sudo chmod -R go-w /usr/lib/jvm` is in `ci.yml` and installer-smoke now.
- **A faked `PATH` is bypassed by a real `JAVA_HOME`.** `_find_java` reads pins first; a test that fakes the lookup
  must also remove `SF_JAVA` / `JAVA_HOME`.
- **The clone is SHALLOW: the installer build refuses the graft boundary.** `git fetch --depth=1 origin 163d1942030851cae63bbf6cb50e8ed37795bb5a`,
  then `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a python tools/installer/build_installers.py dist/wheel/<wheel>`
  — the build verifies that commit's `tools/mpxj` tree is this tree's (`ce261eff`). `python -m build` needs `pip install build`.
- **Two `ruff` binaries on PATH** (0.16.9 shadows 0.16.10): run both, or `/usr/local/bin/ruff`.
- **A probe that writes where it measures** mutates the instrument (C3 above).
- **The harness refuses `rm -rf <relative-glob>`** after a `cd`: build scratch trees in fresh folders instead.
- **Commit identity:** the environment's `GIT_AUTHOR_*` / `GIT_COMMITTER_*` override git config; commit with
  `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git commit …`.

## Next

1. Steward #741 to green on its FINAL head — eleven checks: `test` ×2, `floor`, `browser`, `cui-guard`, `lodestar on
   Python 3.10` ×3, `check`, and installer-smoke `linux` + `windows`. The OPERATOR merges; then record its squash SHA,
   the tree comparison and `main`'s run for it in the next work commit.
2. LODESTAR 2.4 (#738) continues on its own branch (its working handoff: `docs/STATE/lodestar-2.4-build/NEXT-SESSION.md`).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
