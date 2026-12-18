# E-14-v1 RETURN — the record (format 4), head c664873 — verifier, 2026-12-10 17:17Z

21 entries: HOLDS 18 · FAILS 1 (LAW1-258) · MOOT 1 (NUM-116) · UNVERIFIED 1 (NUM-014). 14 mutants, 0 survived.
Detail: `notes/E-14-v1.json`; probes `scratch/E-14/p1..p11`.

## PRODUCT (LAW 1) — both pre-existing in the released 2.4.0, both now carry a schedule
- **E-14-F1** A record whose data date is not `yyyy-mm-dd` (the workbook's `today` cell re-typed, or JSON `"today":"garbage"`) answers
  **500 after its lists are on the session and before its marking is applied**: a CUI export in an Unclassified session is then
  exported under "Unclassified • no CUI controls asserted". `p5.py`; `session_payload.py:1225` before `:1227`; no history step.
- **E-14-F2** On the no-script form route a restore that LOWERS the marking says nothing (banner `''`); the other page's CUI
  schedule pair then exports as Unclassified. The fetch route says "marking Unclassified applied to both pages". `p9.py`.

## TEXT / NOTE (one line each)
- F6 TEXT: two docstrings say a refusal leaves the session as it was (false under F1).
- F3 NOTE: the 8 MB refusal comes after the layout: a real 8.53 MB record's xlsx export gave no answer in 110 s.
- F4 NOTE: a stripped schedule deck restores in 2.2.2 / 2.4.0 as a plain list (README, stage F).
- F5 NOTE: `check_format` echoes the format value whole (100,093-character sentence).
- F7 NOTE: a 14th values cell is never read; NUM-116 names a defect head does not have.

## What held, by an independent oracle
Hand table of the 12th cell (K 1 and 3, window and none, three doors, both pages): 512 OK. Released 2.4.0 and 2.2.2 run as
programs: cells equal, "format 4" refused. The six export pins and Z1-Z3 recomputed from the released archive / cc165f5: equal.

## UNVERIFIED
NUM-014 at the door; what Excel does to a re-typed date cell; the notes' counts 31, "3/4/7", "4→1, 7→3" (fixtures gone);
SWITCH_OFF against 2.2.1; disk and network (E-07 / E-08).

## Do not repeat
`lodestar_probe.multipart` cuts a file name at `"`. The restore sentence is only in the fetch answer's `toast`.
Run released archives with `python3.10 -I`.
