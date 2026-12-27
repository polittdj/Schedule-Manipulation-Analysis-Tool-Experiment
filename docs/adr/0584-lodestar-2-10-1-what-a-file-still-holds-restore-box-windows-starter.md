# ADR-0584 — LODESTAR 2.10.1: the page says what an exported file still holds, the Restore box promises only what comes back, and LODESTAR.bat starts only a Python that runs

**Status:** Accepted · **Date:** 2026-12-27 · **Session:** lead A197 (`…yupTRCc3PyjDPP69uX`) · **Branch:** `claude/upbeat-cori-q5zp6f`, PR #771 (base `main` d5f9e4a9) · **Ships:** LODESTAR **2.10.1**
(`web/lodestar_shell.py` `VERSION`), package **1.0.328** · **Extends:** ADR-0583 (2.10.0), ADR-0527 and ADR-0545 (the window's note), ADR-0544 (Restore) · **Operator:** David Politte

> **Evidence.** The running record is `docs/STATE/lodestar-2.4-build/wip/notes/session28/`. Every figure here was measured by the lead unless it names another.

## 1. Context

The manual's fact checkers (2026-12-26) found one untrue sentence in the program. The operator chose the same day to ship its correction as 2.10.1, before 2.11.0, "nothing more", and that no slide, date or number may change.

## 2. Decision

- **R-A197-1 (LAW 1) The date window's note.** It said that the tasks outside the window "are left off the slide, the PowerPoint, ▦ DATA and the Excel export". They are off the slide and off ▦ DATA. Every exported file holds them, names and dates.
  Now: "… are left off the slide and ▦ DATA. An exported file still holds them, with their names and dates:". On Compare "the compared rows (tasks) of ▦ DATA — the change log keeps every one that changed." stands between. Both programs, both pages, a list and a schedule, and a window that holds no task.
  "File", not a list of formats: Polaris² also writes Word, which holds them too, and nobody had said so.
- **R-A197-2 The Restore box.** It promised the marking AND the data date. Neither always comes back: an Unclassified file never lowers a CUI page (R-105), and an export of a list with no data date set is drawn at the computer's date of the day it is restored.
  Now: "… its lists, title, dates, the data date you set, logic links and risks … A file marked CUI marks both pages CUI; a file marked Unclassified leaves a page marked CUI as it is." The rule itself does not change.
- **R-A197-3 The Windows starter.** A program NAMED python is not enough. `py -3`, then `python`, is asked to end with code 10; only a Python that runs can. Where neither does, the window says what to do in three steps.
  `-E`: no `PYTHON…` setting of the computer changes the answer. The answer is a code of ours, not "0": a stand-in's own end code is not ours to trust. Each is asked through `cmd /d /c`, because pyenv's `python` is a `.bat` file, and a `.bat` started without that never comes back. What `py` prints stays in view (Python's install manager may be fetching a Python); what the stand-in prints does not.

- **R-A197-4 Not changed, on purpose:** the risk note ("N risk(s) dated outside the window are left off the slide:") is true, but it does not say that the file holds the risks, and it does. Outside "nothing more"; backlog.

## 3. QC-3 — premises attacked before the first edit

| Premise | Result |
|---|---|
| Every export holds the tasks outside the window | HELD, both programs, both pages, every format: PowerPoint, PDF and Excel (LODESTAR); PowerPoint, Excel and Word (Polaris²) |
| The note can name the formats | FELL: Polaris² has no PDF and has Word. "An exported file" is true of each |
| Only the marking is wrong in the Restore box | FELL: the data date too. Exported 2027-03-01 with none set, restored 2027-03-09: the red line stood at 2027-03-09, from all three formats |
| A test for "`python` ends with 0" is enough | FELL as a premise: nobody has shown what every stand-in returns. Asked for code 10 instead |
| `call python …` returns its end code | UNVERIFIED here (the container's old Wine returns 1); not used |
| A `.bat` shim keeps working | It would have been broken by a plain probe; `cmd /d /c` keeps it |
| The manual's advice (clear the include flag, load again, export) keeps a task out of the file | HELD: in none of six files |

## 4. How it was checked

- **Red first.** 22 tests red on 2.10.0's tree (`c6f62874`), each on the old words; the tests of what a file holds and of what a restore does green before and after. CI's Windows job ran the OLD `LODESTAR.bat` under the real `cmd.exe`: it handed itself to the stand-in, the machine's own Microsoft Store one included, and said nothing of what to do.
- **No slide, date or number changed.** The session27 instrument, `main`'s program against this one, with nothing allowed: 1,267 cases, 1,714 PowerPoint slides, 1,738 PDF pages, 177,693 painted elements, 113,365 layout keys. All that differs is the two reworded sentences; with 2.10.0's words put back every one of 69,450 cells and 31,558 page texts is EQUAL (`session28/prove/undo.py.txt`; four planted faults, four named).
  Through the real doors with the real version numbers: 43 of 43 exported files equal byte for byte.
- **The last verifier**, blind, on a frozen clone: Opus 5.6, effort high, in place of Fable 5.2, which the operator had asked for: Fable's weekly limit was spent within minutes of its start (ADR-0564's own rule for that case). **PASS.** Two small things, both mended after it: the manual's sentence on a schedule without a status date, and `-E` in the starter's question (a Python with `PYTHONINSPECT` set did not end with code 10). `session28/VERIFY-A197-opus.json`.

## 5. UNVERIFIED

- `LODESTAR.bat` with a double click on a person's own Windows, and with Python's install manager (`py` with no Python yet): read in its documentation only.
- macOS: `/usr/bin/python3` may be a stand-in of Apple's own. `LODESTAR.command` is unchanged and was not looked at.

## 6. Consequences

- `test_lodestar_true_sentences.py` and the end of `test_onepager_window_page.py` open the exported files: a sentence about a file and the file cannot part again without a red test. `test_lodestar_py310.py` runs the Windows starter on CI's Windows job.
- Old pins of the sentence are re-pinned by name, with a lead note in each place.
- The backlog of ADR-0583 §9 stands, all of it, and the risk note (R-A197-4) joins it.
