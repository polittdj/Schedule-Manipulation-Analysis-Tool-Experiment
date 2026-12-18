# E-08 — second verifier (v2) RETURN, head c664873d, 2026-12-10

Both findings rebuilt from the claim with my own rigs (`scratch/E-08/v2/`); v1's probes not run; worktree untouched.

**E-08-F1 — CONFIRMED (LAW 1).** The head's real archive, fresh HOME with a Desktop, a working folder holding `./gio`:
`V2-PLANTED-GIO RAN: ./gio set …/Desktop/LODESTAR.desktop metadata::trusted true | cwd=…/work` on PATH `.:…`, `:…`,
`/usr/local/bin:.`, under Python 3.10 and through `lodestar.sh`. Controls (no dot; `--no-shortcut`): no mark.
No ruling makes it intended; the bridge's own rule (`mpp_bridge.py` :909) forbids exactly this; R-82 rules the fix.
**New same-class site:** `__main__.py:161 webbrowser.open` ran a planted `./xdg-open` (DISPLAY set) — on every start.
Windows (`py`, `powershell`): read only, UNVERIFIED.
Fix: shortcut.py (and the browser opener) look tools up by the bridge's PATH rule.

**E-08-F2 — CONFIRMED as behaviour; no known real writer reaches it (LAW 2).** MPXJ's conversion of the committed
`Large_Test_File.mpp`, zero content edits, re-encoded by iconv to windows-1252: toast "Read …: 2,126 tasks", then
PPTX (K = 2) `supplier on PO � I believe`, PDF `PO ? I believe`, 8 U+FFFD on the page. Controls (the UTF-8 file; the
.mpp itself): `PO – I believe`. ISO-8859-1 and "declares UTF-8, ANSI bytes" read the same way. Oracles: libxml2 and
expat-on-bytes read the right text and refuse the third file. Census: 38 tracked XML files, none affected; MS Project
and MPXJ write UTF-8. Documented under G14; R-82 rules the fix.
Fix: the reader refuses by name a declared non-UTF-8 encoding and invalid UTF-8.

**For the lead:** (1) is `webbrowser.open` in F1's fix; (2) F2 — refuse by name, or read by the declaration (departs
from G14); is the ANSI-bytes file refused too; (3) F2's rank, given its reach.

**Not established:** Windows / macOS; a swimlane merge from garbled lane names; `reports/pdf.py:246` drawing `?`
outside windows-1252 (seen in passing).
