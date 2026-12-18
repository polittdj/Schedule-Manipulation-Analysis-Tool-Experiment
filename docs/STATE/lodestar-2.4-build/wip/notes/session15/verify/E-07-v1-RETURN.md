# E-07-v1 RETURN — the server's doors (head c664873, 2026-12-10 15:40-16:25Z)

Oracle: the BUILT `LODESTAR.pyz` under python3.10 -I, raw HTTP; a real Chromium 158 on a foreign page; CPython audit events.
Probes: `scratch/E-07/p1 … p12`. Detail: `E-07-v1.json`.

**Counts.** 11 entries: 8 HOLDS, 2 FAILS, 0 MOOT, 1 UNVERIFIED. Findings: 1 PRODUCT, 2 TEETH, 2 TEXT, 3 NOTE. Mutants: 19 run, 2 survived.

**PRODUCT — E-07-F1 (LAW 1, R-L1 (4) / L19).** A page of another origin still gets a 200 for the state, a page and an export, and
takes the one-shot sentence, through a WebSocket handshake: Chromium sends no `Sec-Fetch-*` on it (only `Origin` + `Upgrade`) and
`_may_get` reads no Origin. `p7_ws.py`: img page, refusal still shown True; ws page, False.
The page READS nothing (its script sees "error"); it can time the answer. The fix round chooses: refuse, or name it.

**TEETH.** T1: nothing pins the listening address — bound to 0.0.0.0, 385 tests pass and the state with task names is served on the machine's network address (`m11_deep.sh`, `p10.txt`).
T2: Quit's stopped page always framed Unclassified survives (the test checks only the flip).

**TEXT.** F2: README:192 still says "serves its pages only to this computer's own browser"; the exposure is named nowhere; CONTRACT's stage F list does not carry it.
F3: the no-fetch-metadata limit is described as "an old browser, a program" — false for F1.

**NOTE.** N1 the multipart door keeps the LAST of a repeated field. N2 POLARIS² pages still send no Cache-Control; nobody owes the operator that report. N3 two unreachable leniencies.

**HELD.** The foreign GET rule (676 forged requests; real navigations); no-store at K=1 / 3 / 4, window on and off; POST, Host and repeated-field gates; one bind, no connect; console clean.

**UNVERIFIED.** Windows second bind (LAW1-054); localhost to ::1; Edge, Firefox, Safari; a page from the real internet; released 2.4.0; the operator's acceptance of "no key" (O1 never asked); a .mpp through the doors (E-08).

**Do not repeat.** The mutation copy needs the two `.mpp` the tests read, no `--maxfail` (first run invalid). Playwright's `all_headers()` is blank for blocked requests: capture the wire (`p6_wire.py`).
