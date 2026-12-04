# Handoff — 2026-12-04 (c) (every program the tool's own code runs by name is taken only from a folder named by an absolute path, and what it starts inherits a PATH of absolute folders only: a `.`, an empty entry or a relative folder of PATH — and PATH="" for the bare-name spawns — no longer hands ollama, nvidia-smi, pkill, sysctl, vm_stat, taskkill, powershell, py, pwsh or gio a program planted in the working folder; one helper, the ADR-0556 way · ADR-0561 · v1.0.315)

> **A Law-1 hardening beside the AUDIT-2026-09-23 campaign**, at the operator's brief of 2026-12-04 (re-verify a claim
> ADR-0556's adversarial review reported and no lead re-ran). Branch `claude/admiring-mccarthy-xbh7pz`, from `main` @
> `5b907599`, `main` @ `a4ac3e56` and `34fdf5a4` merged in; draft pull request #753 — merged by session A172 (the LODESTAR lead), the
> single merge coordinator since the operator's word of 2026-12-04 ~15:15Z: marked `READY FOR A172 TO MERGE` once CI
> is green on a head with the latest `main`, and then nothing more is pushed to it. **ADR-0561 and v1.0.315 — assigned by the
> coordinator** (A172, 17:38Z: #748 v1.0.313, #751 v1.0.314 with ADR-0562, #752 keeps ADR-0560, #753 v1.0.315 with
> ADR-0561), after this ADR had been renumbered 0560 → 0561 and its version 1.0.313 → 1.0.314 as other sessions' numbers
> appeared mid-session (#746 held v1.0.312).

**Recorded first — pull request #749's merge (owed by this work commit, observed through the API).** #749 (ADR-0559,
v1.0.311) was squash-merged by the operator at 2026-12-04 12:47:31Z as `5b907599` (parent `676ee840`), about 81 s after
its 11 checks went green (last completed 12:46:10Z); squash tree `755f9226` is identical to its head `68715973`'s.
`main`'s installer-smoke #883 (47337543715) for `5b907599`: success. `main`'s CI #2118 (47337543717) for `5b907599`: success (completed 14:13:22Z, every job green). **And #747** (documents
only — the record of #744) was squash-merged at 15:43:32Z as `a4ac3e56` (parent `5b907599`), about 39 s after its 9
checks went green (15:42:53Z); squash tree `730340b6` identical to its head `fd5d0882`; `main`'s CI #2131 (47367985243)
for it was IN PROGRESS when read (~16:20Z). This branch merged `a4ac3e56` (a merge, not a rebase): the lessons log and
the session log conflicted where both added an entry — both kept, each in its log's order. **And #746** (ADR-0556, v1.0.312 — the Java lookup) was squash-merged at 17:38:05Z as `34fdf5a4` (parent `a4ac3e56`),
about 45 s after its 11 checks went green (17:37:20Z); squash tree `3ecd3b9c` identical to its head `748d5cbd`; `main`'s
CI #2136 (47389113724) and installer-smoke #891 (47389112603) for it were IN PROGRESS when read (~17:45Z); `main`'s CI
#2131 (47367985243) for `a4ac3e56` (#747): success. This branch merged `34fdf5a4` as well: the version, the nine
installers and four state documents conflicted — the version set to the coordinator's 1.0.315, the wheel and the
installers rebuilt, #746's handoff section moved to the top of the archive (demoted), both lessons and both session-log
entries kept.

**The claim, re-verified by execution: CONFIRMED, and the class is wider.** Stand-ins that record when they RUN, planted
in a fresh working folder and in a relative folder under it; the product's own code called from there (Python 3.13.18).
With `.`, a leading / middle / trailing empty entry or a relative folder in `PATH`, `find_ollama_executable()` returned
`./ollama` / `ollama` / `rel/ollama` and `_find_nvidia_smi()` the same; enabling and quitting the Ollama backend RAN the
planted `ollama serve` and `pkill -x ollama`; the HUD's GPU probe RAN the planted `nvidia-smi` and reported its GPU name
(`PLANTED-GPU`); `_mac_memory()` RAN `sysctl` and `vm_stat`; LODESTAR's desktop shortcut RAN `gio`. `PATH=""` is a sixth
door: `shutil.which` reads it as no folder, `subprocess` reads it as the working folder (it RAN `pkill`, `sysctl`,
`vm_stat`). A relative `LOCALAPPDATA` handed Ollama's install-folder scan a planted `ollama.exe`. And (the review's
finding 1, re-run by the lead) a real program that is a `#!/usr/bin/env sh` wrapper ran a `sh` planted in the working
folder through the `PATH` the tool handed it.

**What landed (ADR-0561).** `src/schedule_forensics/program_lookup.py`: `absolute_here`; `find_program` (POSIX: walk
`PATH`, ask only absolute folders, in order; unset → `CS_PATH`, then `os.defpath`; Windows: the standard library's
answer, refused unless absolute, then `%SystemRoot%\System32` for Windows' own `taskkill` / `powershell`);
`require_program` (raises the `FileNotFoundError` `subprocess` raised, so every caller's handling of a missing program is
unchanged); `absolute_path_env` (what a started program inherits: `PATH` of absolute folders only, never empty). Every
call site in `ai/ollama_process.py`, `web/system.py` and `lodestar/shortcut.py` goes through it, and every spawn passes
`env=absolute_path_env(…)`; the Ollama and Windows NVIDIA install-folder scans pass a relative root over. LODESTAR carries
the helper (55 members, oracle re-pinned on purpose; Python 3.10 checked). An AST census keeps the class closed
(`importers/mpp_mpxj.py` exempt: #746's). Three stop-server tests made hermetic.

**Verified.** Red first, measured by the lead on `main`'s untouched `5b907599` (a separate worktree, only the new test file added): `tests/test_program_lookup.py` 46 failed / 25 passed — the 25 are five `PATH=""` cases the standard library's own lookup also misses, the PATH-order control, and nineteen tests of the census's own teeth — and 71 passed on the fix. Mutants 35/35 killed by name (27 in the product, 8 in the census; one equivalent census mutant retired, explained in the ADR). LODESTAR: `test_lodestar_pyz.py` + `test_lodestar_py310.py` (Python 3.10.20) 46 passed on the final archive. Full gate: ruff, ruff format (1,479 files), mypy --strict (191 source files), bandit and `node --check` exit 0; pytest on the code-final tree as it stood before #746 merged in (v1.0.314; the wheel, the nine installers and `LODESTAR.pyz` rebuilt), measured before the documents were written: 8,376 passed, 520 skipped, 106 xfailed, 4 failed — the two state-document guards (`test_handoff_top_section_pins_the_current_pyproject_version` and DOC-014), red until this commit wrote the documents, and `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically on `main`'s untouched `5b907599` in this container (2 failed, measured by the lead) and skipped by CI. Parity (`pytest -m parity`): 280 passed, 34 skipped. After the documents: `tests/test_state_docs.py`, `tests/test_standing_rules.py`, `tests/audit` and `tests/guards` 527 passed, 4 skipped, 104 xfailed, 0 failed (DOC-014 went green once the kickoff's closing line named ADR 0561 / 1.0.314); `tests/installer`, `tests/lodestar/test_lodestar_pyz.py` and `tests/test_program_lookup.py` passed in the same tree. After merging #746 (v1.0.315, the wheel and the nine installers rebuilt; `LODESTAR.pyz` unchanged and current): statics exit 0 (mypy 191 source files), 9,011 tests collected; `tests/test_program_lookup.py`, `tests/ai`, `tests/importers`, `tests/installer`, `tests/lodestar` (Python 3.10.20 included) and the state-document, standing-rule, audit and guard suites 2,377 passed, 152 skipped, 106 xfailed, 0 failed; the whole suite on the final head is CI's.

**Open for the OPERATOR — rulings, nothing changed for them:**
(1) **The standard library's `webbrowser`** — measured: `webbrowser.open` (the launcher and LODESTAR, at EVERY start)
RAN a planted `xdg-open` with `PATH=.:/usr/bin:/bin` and `DISPLAY` set. It looks its browsers up itself, so no call
site can pass it a program. Options: (a) rewrite the tool's own `PATH` once at the two entry points with
`absolute_path_env()`'s rule (it would cover every library the tool calls); (b) the tool opens the page itself via
`find_program`; (c) leave it. The most exposed member of the class left standing.
(2) **#746 merged (17:38Z)**: folding its `_java_on_path` onto `find_program("java")` and handing the JVM
`absolute_path_env()` is left undone — the coordinator wound POLARIS work down until LODESTAR 2.5.0 ships (17:00Z), so this
pull request finishes only what it already was; `importers/mpp_mpxj.py` stays exempt from the census.
**UNVERIFIED:** Windows by execution (simulated by tests — including the System32 fallback), macOS (`_mac_memory`
executed on Linux).

**Traps this session paid for, by name.**
* **Numbers are claimed by the first PUSH, not the first edit** — two sessions pushed ADR-0560 and v1.0.313 while this
  one held both locally; re-scan every remote branch and open pull request (`git fetch` all, `docs/adr/`, `pyproject.toml`,
  commit subjects) immediately before the commit, not only at the start.
* **`shutil.which` and `subprocess` disagree about `PATH=""`** — the stdlib lookup finds nothing, the spawn of a bare
  name runs the working folder's program. A check written against `which` alone misses every bare-name spawn.
* **A census of the tool's code cannot see the standard library's own lookups** — `webbrowser` runs a planted
  `xdg-open`; measure the libraries a call path enters, not only the lines that name a program.
* **A negative-only test passes a fix that does nothing** — "never runs the planted `gio`" stayed green when `gio`
  never ran at all; pair every "never the planted one" with "the real one ran".
* **A regex census sees only the spellings its author thought of** — it missed `main`'s own variable-argv `pkill`
  sweep; parse the source (AST) and prove the census on each evasion form.
* **The container had no project dependencies** (`fastapi` missing) and was a 50-commit shallow clone (the installer
  builder refuses a graft boundary): `pip install -e ".[dev]"` and `git fetch --unshallow origin` first.
* **A docstring edit stales `lodestar/LODESTAR.pyz`** — rebuild after the LAST edit to any carried module.

**Next.** A172 merges this when its description reads `READY FOR A172 TO MERGE`; the operator rules on (1). Then the campaign's queue, as the archived 2026-10-01
handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
