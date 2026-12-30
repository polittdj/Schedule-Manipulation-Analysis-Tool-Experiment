# Plan: clean PATH at startup (Job 1), POLARIS as separate modules (Job 2)

Measured on `main` @ `d20db743` (v1.0.345): 27 checks green, no pull request open. Nothing has been changed.
This is the plan **after** the attack. What fell is at the end.

## Your four calls
Your OK means **yes to all four**, unless you name a number and say no.

1. **Windows needs more than option (a).** Windows looks in the working folder *before* PATH, so a clean PATH alone does not close the door there. I add the rule Marco already has: POLARIS opens the page with Windows' own opener only, never a browser by bare name. You lose the fallback to Firefox or Edge; if opening fails, a message box shows the address. **Default: yes.**
2. **A wider door, same goal.** The start scripts we install run `python -c`, which loads a planted `webbrowser.py` from the working folder before our code starts. The fix is the flag `-P` in the start lines (Python 3.11+, which POLARIS already needs). The nine installers are rebuilt in this pull request anyway. **Default: yes, same pull request.**
3. **"Separate front ends."** Moving the routes gives clean files behind **one** front end. It does not turn, say, SRA into a program of its own like Marco. I read you as: POLARIS and Marco are the two front ends, and no further program now. **Default: yes, that is what you meant.**
4. **One clean-up pull request at the end.** After the split, more than half of `app.py` is an import list kept only for old tests. The clean-up points the tests at the real modules and deletes it. It also stops `engine/` importing `importers/` (3 date and number readers move to a small file of their own). **Default: yes.**

## Job 1 — one pull request, v1.0.346 and Marco 3.1.1
**POLARIS**
- `program_lookup.py`: `clean_own_path()` keeps PATH's absolute folders, in order. It never writes an empty PATH (measured: `PATH=''` runs a program from the working folder). With none left it writes the system default; on Windows System32 and the Windows folder, not `C:\bin`.
- `path_as_written()` gives the PATH as you had it, but only while PATH still equals the cleaned one. Cleaning twice does not lose the memory.
- `launcher.py` `main()`: called right after `_ensure_streams()`, before any thread. New default opener `_open_page()` (not `open_browser`: `main()` already has a parameter of that name, and the page would never have opened).
- `importers/mpp_mpxj.py` `_passed_over()` reads `path_as_written()`, so the upload page still names the folders it passed over (ADR-0562).
- `tools/installer/template.{ps1,sh,command}` and `packaging/`: `-P` (call 2).

**Marco** (its archive does not carry `program_lookup.py`)
- The same two functions in `lodestar/mpp_bridge.py`; its own `_passed_over()` reads the memory too. Called in `lodestar/__main__.py` `main()` right after `parse_args`. This also closes the open corner of `shortcut.py`.
- 3.1.1: `web/lodestar_shell.py`, `marco/README.md`, `INSTALL.md`, `MANUAL.md`, `DAYS` in `tools/lodestar/build_kit.py`, the pins in `test_lodestar_launch.py` and `test_lodestar_surface_uid.py`, `Marco.pyz` rebuilt. No new pictures and no kit zip unless you ask.

**Tests**
- `tests/conftest.py` and `tests/lodestar/conftest.py` put PATH and the memory back after each test. The transport pin in `tests/ai/test_txlog_law1.py` gains `os.startfile` for `launcher.py`.
- Red on `main` first, with real planted programs: `xdg-open`, `xdg-settings`, `gio`, `firefox` on Linux; `osascript` on macOS; `firefox.exe` on Windows with the opener made to fail. Each also proves that the *right* program still runs.
- They run as a new step of the CI job `lodestar-py310` (all three systems, already required). Any skip fails the step. Every part of the fix is broken once and must go red by name.

**Documents**
- ADR-0561: your decision, calls 1 and 2, and the changed answer when PATH is empty (the system's own Java is now found).
- ADR-0561 also states the limits: a `BROWSER` setting that names a relative program still runs it on Linux and macOS; `Marco.bat` starts `py` by bare name.
- ADR-0598: Status **Accepted**. The comments this makes false are corrected.

## Job 2 — eleven pull requests, one after another
**Shape.** One flat file per family, `web/routes_<family>.py`, with one function `register_<family>(app, kit)`. The routes move into it word for word, and `create_app()` calls the nine functions.
- A helper used by one family moves with it. The 18 shared ones go to `web/routekit.py`, except four SRA-input helpers that go to `web/ssi.py`.
- Helpers that live inside `create_app()` today are handed over through `kit` under their old names. Module-level names are imported at the top of the file, so a test can still patch them.
- Not FastAPI's `APIRouter`: from FastAPI 0.137 it hides the routes in one object (we pin 0.141.1), and 14 tests and tools that list routes would go blind. Not a `web/routes/` folder: five guards read only `web/*.py`.

| # | Pull request | Routes | Lines, helpers included | Watch |
|---|---|---|---|---|
| 0 | Instruments only, nothing moves | 0 | 0 | see below |
| 1 | kit + trends (trend, CEI, S-curve, curves, forecast, volatility) | 18 | 432 | pilot: no POST, no patches, best covered |
| 2 | One-Pager | 20 | 161 | the 2 route pairs whose order matters; 6 test patches |
| 3 | quality (ribbon, workbench, scorecards, drill, performance) | 15 | 668 | |
| 4 | changes (compare, integrity, evolution, driving path, path, what-if) | 14 | 833 | 2 rounding-ledger rows |
| 5 | schedule (analysis, card, WBS, standards, portfolio, mission, risks, groups) | 18 | 1,137 | 1 row; the old "groups stays" note ends |
| 6 | margin, EVM, resources | 12 | 651 | 6 rows |
| 7 | SRA and JCL | 26 | 1,759 | 43 rows; 5 patches |
| 8 | AI, settings, briefing | 15 | 1,145 | 31 patches; Law 1 pins |
| 9 | session (home, upload, example, target, role, language, wipe) | 16 | 847 | 2 rows; 11 patches |
| 10 | clean-up (call 4) | 0 | about 900 out | own parity run |

154 routes move. Six stay in `app.py` with the server: closing, heartbeat, whoami, system, shutdown, healthz.

**Pull request 0** (tests, tools, documents; no installer rebuild)
- A committed list of all 160 routes and their family, checked by a test.
- `tools/route_move_proof.py`, base tree against new tree, one process per tree:
  - every moved function *and constant* is equal by syntax tree;
  - every name still comes from the same definition (moved names only through a written list);
  - every helper in `kit` is the one its name says;
  - the route table is equal as a set, and overlapping routes keep their order.
- `tests/web/oracle_corpus.py`: today it never sends 47 of the 50 POST routes. Each family gets its own sequence in a fresh session. It also compares headers, and refuses to compare a tree with itself. The 1,199 existing pages stay as they are.
- A guard for test patches that would quietly hit nothing. Two are serious: the Law 1 wipe test, and the gateway tests, which would build the **real** gateway client.
- CLAUDE.md says `app.py` has 8,037 lines (it has 9,553): rewritten without a number, and the strict xfail A0923-DOC-001 retired with it.

**Every family pull request**
1. Move. Moved names leave `web.app`, so a stale patch fails loudly. Re-aim patches per call site; move ledger rows; update the layer, markup and line-length lists; repoint source-reading guards, never lower a count.
2. Pull request 1 also makes `web/__init__.py` lazy, so importing one web module no longer loads the whole app.
3. Proof and page comparison on the final head, at FastAPI 0.110.2 and at 0.141.1. CI cannot do this, so both commit ids and the result go into the pull request text.
4. One reviewer who did not write it, with breakages of their own; two for margin, SRA and AI.
5. Version, wheel, nine installers (this clone needs `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a`), one short ADR (0599 onward), HANDOFF, SESSION-LOG, LESSONS-LEARNED, the kickoff's closing line.
6. Squash-merge when all checks are green: 29 for Job 1, 25 for pull request 0, 27 for the rest.

**What it does not give you**
- Files get clean; functions do not get short. `register_sra` will still be about 1,250 lines. Moving word for word is what lets me prove nothing changed.
- `app.py` goes from 9,553 to roughly 1,500 lines, and to roughly 700 after the clean-up (both estimates).
- `/openapi.json`, a technical list no page links to, keeps its content but not its order.

## Before the first edit
Set up both FastAPI versions, then test what could only be read so far. **If one fails, I stop and tell you.**
1. Planted programs really run on `main`.
2. Two page comparisons of `main` with itself are equal, and how long one takes.
3. One family moved in a scratch copy gives an equal route table at both versions, and mypy accepts it.

## Cost
- CI takes 63 to 109 minutes per pull request (last three merged), and `main` takes them one at a time. Twelve pull requests are roughly 15 to 25 hours of waiting, so several days and sessions.
- Each installer rebuild leaves about 8 MB in the repository for good, about 90 MB in all.
- `main` works after every merge, so we can stop at any point.

## Job 3, later, its own plan
Pull request 2 leaves it one file to replace, `web/routes_onepager.py`. Both programs must then share one CUI marking (Law 1).

## Found, not in this plan
- ADR-0564 decision 10 (installers as release assets instead of in git) is overdue. I leave it until after the split.
- `Marco.bat` and `packaging/*.bat` start Python by bare name.

## What the attack changed
Ten independent readers, then my own re-runs.
- **Fell:**
  - PATH alone on Windows.
  - Both "passed over" notices going silent.
  - A name clash that would have stopped the page from opening.
  - About 2,100 lines of helpers the first draft never mentioned.
  - "Same object as before" as a proof (impossible between two trees).
  - The One-Pager as pilot (the comparison proves it least).
  - One shared ADR (your rule is one per pull request).
- **Held:** 160 routes, 154 + 6; only two pairs depend on order; all 160 keep their syntax tree and captured names inside `register_`.
- **Still unproven:** everything on real Windows and macOS (CI settles it), and anything that needs FastAPI running (the step before the first edit settles it).
