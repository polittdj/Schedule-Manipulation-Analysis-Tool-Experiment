# Lead A197 log (LODESTAR 2.10.1), started 2026-12-27 00:28Z
- The app titles this chat A198; the operator names the lead A197. Meter 20.3 % at the start; `get_session`: 1,000,000 tokens, effort extra high. Branch `claude/upbeat-cori-q5zp6f` from `main` d5f9e4a9.
- `main`'s own run on d5f9e4a9 (52024031671): 25 of 25 jobs green, first attempt.
- The operator's words: ship it as 2.10.1 before 2.11.0; "Scope, nothing more"; "No slide, date or number may change: prove it."; "Use Fable 5.2, effort high, for one short last check."; "close out and merge it yourself". Fable's weekly meter came blank ("___ %").
- Rulings R-A197-1 to 3, the premises that fell and the figures: ADR-0584.
- `facts.py.txt`: what each export holds, and the restore matrix. `advice.py.txt`: the manual's advice, run.

## Tools that worked, and what bit
- **A Windows shell here:** `apt-get install wine64 wine gcc-mingw-w64-x86-64`, then ALWAYS `env -i HOME=… PATH=/usr/bin:/bin WINEPREFIX=… /usr/lib/wine/wine64 cmd /d /c …`; with this container's own environment Wine dies with "free(): invalid pointer". `bat/try.sh.txt` runs a starter against eight kinds of computer.
- **This Wine (9.0) is not Windows:** `where` always says yes (a real one is planted in its system32), `a && b` always runs b, `call prog` returns 1. So it can judge the new file, not the old one. CI's windows-latest job is the judge: it has the REAL Microsoft Store stand-in in `%LOCALAPPDATA%\Microsoft\WindowsApps`.
- **The proof's second half** (`prove/undo.py.txt`): when a page's words were meant to change, do not allow the cell, put the old words back and compare all. An allowed cell hides whatever else moved in it.
- The OLD side of the instrument, 1,267 cases: 287 s in three processes; the NEW side with the comparison 282 s.
