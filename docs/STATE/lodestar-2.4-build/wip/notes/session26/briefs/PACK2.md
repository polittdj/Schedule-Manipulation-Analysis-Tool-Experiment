# The packager of LODESTAR 2.10.0 test 1, second zip (rules: COMMON.md; PACK.md is the first brief, its method stands)
The first zip was held back: the Timescale box has an Apply button now (R-A195-32 to 35). The main checkout is quiet; its HEAD is the program.
1. Build the zip: `bash /tmp/claude-0/s/136670852619/scratchpad/lead/mkzip.sh HEAD 1 2026-12-25` (it writes the zip and the sums into session26/test-build; the date is the one a person in the eastern United States will read on Christmas Day). "differ" must name only `lodestar_shell.py`, and the version line must hold HEAD's short name. If HEAD's own
   `lodestar/LODESTAR.pyz` is not current, stop and say so.
2. Run `smoke10.py.txt` on it (Python 3.10, fresh server), changed where the box's way changed, and again on 2.9.0's test zip (the new lines must fail there). Then drive the ten lines in Chromium as a person would, with the Apply button, and LOOK at each screenshot.
3. Rewrite TEST-BUILD-1.md: ten numbered lines, each at most three short sentences, exact words of the screen, no jargon; lines 2 to 5 use Apply. Then "Known in this test", only what is still true. Leave out how it was made; one paragraph "Checked before you got it".
Return as PACK.md says. No commit.
