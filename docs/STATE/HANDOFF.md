# Handoff — 2026-12-28 (Marco) (LODESTAR is Marco 3.0.0: the new name, the robot who taps his clipboard and then points at you, the new file names · ADR-0597 · v1.0.344)

> **Next-session card:** the pull requests of 2026-12-04 are all in. Marco 3.1.0 (a summary's bar is black up to the status date; branch `claude/lucid-ritchie-sht2g0`) lands next, then POLARIS as separate modules, then the One-Pager swap → model **Opus 5.6**, effort **extra high**,
> **START IN PLAN MODE** for the modules and the swap. Moving tasks by hand stays queued, as **Marco 3.2.0** (the kickoff that calls it LODESTAR 2.11.0: `docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside the One-Pager swap: both change Marco.
> The operator, 2026-12-28: this is "the last request for Lodstar for a bit".

> Written on `claude/peaceful-galileo-i5n434`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0597**. Version **1.0.344** (1.0.342 is #751's, on `main`). The standalone program is **Marco 3.0.0** (it was LODESTAR 2.10.1). `main` was `4c60e496` (#753) when this was written. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0597 is the record)

- **The name:** a person reads Marco everywhere: pages, messages, console, guides, exports, `Marco.pyz` / `Marco.bat` / `Marco.command` / `marco.sh`, the shortcut, the data folder. The kit's folder `lodestar/` is `marco/`. The code keeps `lodestar` in its modules, tests and tools, on purpose.
- **What stays LODESTAR inside an export, on purpose:** the marks a restore looks for (the sheet "LODESTAR", the alt text, the record's key). **Never rename them:** every exported file would stop opening.
- **Marco the robot is "robot B"**, the drawing the operator chose of two (`web/lodestar_marco.py`; hand-over #785, not merged). On the launch page, 495 px wide, he taps the plan on his clipboard, then points at the reader: 9 s, once; then he breathes and blinks. A click plays it again; a small **Pause** stops all of it; still under reduced motion and with scripting off. His head is the header's mark, the favicon and the Desktop icon (`tools/lodestar/build_icon.py` draws it).
- **The launch page:** "One list. One slide. One guide to lead the way.", the button **Show me the way**, no "How it works" panel; the handling notice's line no longer runs past a narrow window.
- **An older set-up keeps working:** the `LODESTAR_…` settings are still read, the old shortcut is named and left alone.

## How it was checked

- The released LODESTAR archives, read out of git, against the new one: 39 fresh exports and 117 restored ones equal 2.10.1's in every part but the name; 225 restores of files of 2.1.0 to 2.10.0 give back every task, date and % complete (ADR-0597 §3; the scripts: `docs/STATE/lodestar-2.4-build/wip/notes/session29-marco/proof/`).
- What he points at, that Pause stops every part, and that he covers neither the marking bars nor the opened notice (photographs with and without him, four views, 320 to 1920 px wide) are in `tests/lodestar/test_lodestar_marco_browser.py`; the icon in `tests/desktop/test_marco_icon_browser.py`; the name in `test_lodestar_name.py`.

## NOT done — and where each is recorded

- **For the operator, before the kit goes to others:** may the picture ship in a NASA tool, and is the name free to use? Nobody here can know (ADR-0597 §4).
- The operator tested the kit on Windows (2026-12-28): all four lines PASS. Not started on a real macOS (ADR-0597 §4).
- Small things the last reviewer measured and nobody changed: ADR-0597 §5 (the rotating headline, STAR FIX as a stage's name, the button's place in a narrow window, the tick box in forced colours).
- **Two small things of Marco's** that #748 and #753 wrote down: which UTF-16 MSPDI files it takes (ADR-0558, last section), and that `shortcut.py` hands `gio` and PowerShell the PATH as it is (ADR-0561, "At the landing").
- **The .exe** (Part F, `docs/STATE/lodestar-2.4-build/wip/notes/session22/NEXT-LEAD-PROMPT.md`) and the backlog of ADR-0583 §9 and ADR-0584.
- Everything in the archive's top sections still stands, except what this did.

---

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
