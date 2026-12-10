# E-08 (disk, temp folders, the Java bridge) — verifier v1 RETURN, head c664873, 2026-12-10

**Counts.** 13 entries: 11 HOLD, 2 FAIL (LAW1-047, LAW1-067), 0 moot, 0 unverified whole. 46 mutants in a copy:
44 red by name, 1 equivalent survivor (M39, shown), 1 hang (M44). Baselines green.

**PRODUCT (lead ruling needed on both).**
- **E-08-F1** LAW 1: the first run executes a `gio` planted in the working folder when PATH has `.` or an empty
  entry (`shortcut.py:244`, bare `shutil.which`; also `py` :130, `powershell` :160). #753's fix is NOT in the head.
  Printed: `PLANTED gio RAN: ./gio set …/Desktop/LODESTAR.desktop metadata::trusted true`.
- **E-08-F2** LAW 2's safe direction (G46 a): an MS Project XML that declares ISO-8859-1 / windows-1252 is read as
  UTF-8 — `Caf� Z�rich �` on the slide, page and PowerPoint, pass toast, no word. The product's importer does the same.

**TEETH.** E-08-K1: the hard-timeout mutant is caught only as an endless loop in `…on_every_path[hung]`.

**TEXT.** T1 `lodestar/README.md` is 2.4.0's ("live only in memory", no .mpp, no caps): stage F. · T2 G17's "until
the next start sweeps it" omits the 300 s (254 s kept, 302 s removed). · T3 D-P1's false sentence, `mpp_bridge.py:985`.

**Notes.** D-L1 open and wider (a non-UTF-8 byte in a PIN: HTTP 500). NUM-036 re-measured: +1,382 MiB under the
element cap; 5.3 s lock hold with all 2,126 tasks. The work-list's "Leveled .mpp not in the tree" is wrong.

**HOLDS, through the real archive:** temp root empty after success, refusal, SIGTERM, SIGINT, SIGHUP, Quit; no
planted Java run in 15 working-folder cases; others-writable refused by name; sniff; one conversion at a time;
stopped page names an unremovable folder, escaped; digest in no carrier; no socket; caps; NUM-018.

**UNVERIFIED.** Windows / macOS (D-W1, the shortcut's `py` / PowerShell, junctions); the 180-s timeout at its real
value; whether #753 merged upstream (no fetch); F2's reach on real exports; LAW1-024 at K ≥ 2 and with a window.

**Do not repeat.** The matrix in `scratch/E-08/probes/` (rig.py, c_plant.py, f_stopped.py, mut*.py): refute only
F1 (`scratch/E-08/gio`) and F2 (`p_f2slide.py`, `g2_enc.py`). A mutant copy needs `00_REFERENCE_INTAKE` linked.
