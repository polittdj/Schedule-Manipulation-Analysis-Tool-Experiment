# R-F RETURN — lane R folder (session 18, lead A184; Opus 5.5, Fable spent)

STATUS: DONE. No tracked file edited (T clean). Written: `$B/lanes/R-design/DESIGN-R-v2.md` (complete design, Q1-Q16),
`$B/lanes/R-design/R-proto-v2.patch` (15 files; reproduces the v2 copy `$B/scratch/R-F/proto` byte for byte; REBUILD
NEEDED), notes `$B/notes/R-F.md`.

FOLDED (each measured on v2, 3.13 = 3.10, red on T or v1, a mutant red BY NAME):
- A-1: linear depth scan (closing quote optional): 8 MiB worst 1.2 s; 0 verdict differences vs an independent oracle.
- A-2: the data date bounded at the control, preview and record, plus intake's StatusDate. T gives [500 x5] there; v2 gives 0.
- A-3 (Q15): row width ≤ 16,384; grid ≤ 20M cells. At the budget the export takes 22.7 s and 3 GB.
- A-4: the notice compares the FILE labels, so no false notice.
- A-5: `test_lodestar_lane_s_dates.py` moved BY NAME, cases kept. R-94's teeth hold (12 red).
- E-20 digests zip MEMBERS, so it no longer depends on zlib.

PINS (268 non-browser files: 6,755 passed): v1's 8 plus lane_s_dates; the other reds are environment-only. Browser: 14
files, 654 passed.

MEASURED ORDER: R1+R2 apply cleanly on DD-v2 and P-v3. R3+R4 hit two FAILED hunks on DD (`_preview`, `page_model`), so they
go after DD.

Census: 71 of 71 identical.

UNVERIFIED: 16 browser files; the v1-designed mutants; the PDF worst case (extrapolated, Q14); DD's `status_date` door;
3.11/3.12; Windows/macOS.

LEAD: Q10 is flipped to yes. Q10b: tell DD that the data date needs a bound.
