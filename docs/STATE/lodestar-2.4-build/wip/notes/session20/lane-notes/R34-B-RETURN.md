# R34-B RETURN — lane R, R3 + R4 BUILT on T = $B/wt/R34 (0b4dac7 = #738 head + P + R1/R2 + DD, local)

Builder R34-B (Opus 5.5), session 20 (lead A186). Nothing committed, nothing pushed, LODESTAR.pyz / installers NOT rebuilt in T.
Running notes: `$B/notes/R34-B.md`. Probes: `$B/mut/R34-B/probe/`. Logs: `$B/runs/R34-B/`.
PATCH: `$B/patches/R34-on-0b4dac7.patch` (private GIT_INDEX_FILE: read-tree HEAD; add -A; diff --cached --binary HEAD) —
14 files, +1,092 / -25 (10 src, 4 tests). HEAD + patch == T: see §6.

## 1. STEP 1 (QC-3) — premises attacked on pristine T, before any edit

| premise | printed on T | verdict |
| --- | --- | --- |
| DD-alone near-edge class (9999-03-01 beside data 9998-12-22..26) | DDR-A doors.py on T: `TOTAL T {'entry500': 1, 'route500': 35, 'lines': 60}` | SURVIVED (= ATTACK-DDR) |
| F2 record key (8 carriers) | doors2.py: `TOTAL2 {'entry500': 0, 'route500': 40, 'lines': 14}`; untouched.py `RESTORED (no refusal) \| untouched: False` | SURVIVED |
| /api/today | `API /api/today timeline 9999-03-01 -> 500 … 500s=5/11` (compare the same) | SURVIVED |
| F2b: far dates the layout does not widen to crash nothing | 9999-06-30 / 9999-12-31 / 0001-01-01 -> 0/11 | SURVIVED (witnesses use 9999-03-01) |
| E-11-F1 / F2 red | `'Prior Phase (Text2)' True`, notice False; `'Duration (d = 10 h)' False` | SURVIVED |
| W17 / W18 / W19 / risk / record rows | each 5/11 | SURVIVED |
| W20 "a schedule with Finish 9999-12-31" | task 0 (the project summary, never drawn) -> 0/11 — FELL in that form; a DRAWN task -> 5/11 | SURVIVED for drawn tasks; witness moves task 4 |
| upper edges | window ..9998-12-31 0/11, ..9999-01-01 5/11; typed 9998-12-31 0/11, 9999-01-01 5/11 | SURVIVED |
| lower edge "0001-12-31 crashes" | 0/11 for window / typed date / rows 0001-12-27..31; rows ISO 0001-03-01 -> 5/11 (plot_window's `lo - 183 days` underflow, OverflowError reproduced); `3/1/0001` parses as 2001 | year 1 CAN 500 (survived); 0001-07-03..0001-12-31 drew fine — the ruled bound (Q9) over-refuses them: NOTE |
| data-date doors are three; status date enters at two | grep `onepager_today =`: _preview, set_today, restore_payload; status date: lodestar_schedule.document (intake.read, one caller) + schedule_from_record | SURVIVED |
| the prototype applies with -3, no conflict, 8 files (the card) | in a copy with a private index: `git apply -3` rc=1 ("lacks the necessary blob", page_model hunk FAILED); `--reject`: 10 of 11 files clean, the page_model hunk rejected | FELL as stated (NOTE); the line placed by hand after DD's W6 block (DDB-X2) |

## 2. STEP 2 — witnesses first (red on T), then the build

New `tests/lodestar/test_lodestar_drawn_dates.py` (37) and `tests/lodestar/test_lodestar_compare_headings.py` (10).
RED on pristine: drawn_dates "33 failed, 4 passed" (the 4: the in-range edges, the over-refusal guards, green on both);
compare_headings 9 of 9 + W5b red ("assert [] == [['PRIOR “Lan…']]"). Every red line read: the product's behaviour (set /
restored / 500 / old heading), no harness error. GREEN on the built T: 37 + 10 passed.
Build = the prototype (each hunk in a function DESIGN-R-v2 §9 or R-180 names) + the page_model line after W6 + these:
- `schedule_from_record` (Q10b, F2) words: "the record's <slot> schedule carries a status date no slide can draw — a slide draws
  dates from 0002-01-01 to 9998-12-31 only" (prototype "carries a status date — …"; ATTACK-DDR §8: "R4's builder words them");
  `_positional`: "row N of the record's <slot> schedule carries a date no slide can draw — …". Default words.
- docstrings made true: lodestar/intake.py module ("two" -> "three LODESTAR modules", the new refusal named) and `read`;
  `parse_window`; `_window`.
- Pins (anti-weakening, LEAD NOTES): `tests/lodestar/test_lodestar_schedule.py::test_a_duration_extra_is_shown_by_display_g35s_named_exception`
  RE-PINNED BY NAME `"Duration"` -> `"Duration (d = 8 h)"` (old kept as a comment; values unchanged); `test_lodestar_lane_s_dates.py`
  moved as R-180 Q16 rules (edges 0002-01-01 / 9998-12-31, window end 9998-12-31, `_UNDRAWN` x4 refused + its own test; "was"
  comments added). No other assert deleted or changed.
DDR-A's probes on the built T: doors `TOTAL B {'entry500': 0, 'route500': 0, 'lines': 60}`; doors2 `TOTAL2 {… 'route500': 0 …}`;
/api/today 200, 0/11 both pages; untouched.py `REFUSED: … | untouched: True`; `echoed=True` on no refusal line.

MUTANTS (probe/mutate.py: a copy of src+tests+pyproject each, one replacement asserted once, module path inside the copy;
runs/R34-B/mutants.log, mutants2.log): 41 RED BY NAME, 1 equivalent (42 mutants; F1-M8 counted after its witness was added).
- R3: F1-M1 (extras_headers ignores prior), M2 (prior fields not passed), M3 (_headed_notices not added), M4 (lane/include not
  compared), M5 (include not compared), M5b (extras not compared), M6 (A-4: headed extra_fields instead of _file_labels), M7 (day
  suffix not stripped after a restore), M8 (notice only with no typed date — SURVIVED FIRST; W5 gained a typed-date step, then RED),
  W1-W3 (notice words / item form / title), F2-M1 (duration_day ""), M2 (minutes_per_day, not the declared day), M3 (day in the
  value), M4 (document's extras line reverted), W1 (heading form).
- R4: N-M1 (list row), M1b (parse_window), M2 (_window), M3 (intake task dates), M4 (LAST 9999-12-31), M4b (FIRST 0001-01-01),
  M4c (`<` at the top), M5 (record rows), M6 (risk row), M7a (set_today), M7b (record today), M7c (_preview), M7d (intake status
  date), **N-Q10b (the record-key bound removed: the 8 carriers red by name)**, N-T1 (assign before refusing: the untouched check),
  N-W0..W8 (every refusal sentence, incl. echoing the value).
- N-M6b (risk checks span[0] only) SURVIVED — EQUIVALENT: parse_date's span is one day or one month (its docstring; read), always
  inside one year, and the bounds are a year's first / last day.

## 3. STEP 3 — no decision moves; 3.10 == 3.13

Census (probe/census.py, every tracked non-source file, .gz gunzipped; intake.take, read_list, read_risks, restore_export x 2
pages): 818 lines, `diff` pristine vs built = 0 lines. intake READ 72 / REFUSED 204; read_list 98 / 25; read_risks 98 / 25;
restore 0 READ / 148 REFUSED per page (no committed carrier holds a record). FIRST RUN'S INSTRUMENT WAS WRONG (25 read_list EXC
AttributeError on both trees: my digest read `item.label`); fixed and BOTH sides re-run.
Archive COPY ($B/mut/R34-B/arch, src+tests == T): rebuilt "1,998,458 bytes, 60 members", --check current;
test_lodestar_pyz 36 passed; test_lodestar_py310 23 passed. The archive as a PROGRAM under python3.10 -I and 3.13 (probe/drive310.py,
every R3 + R4 door): "SAME", DIGEST 85da04679f8c352635f8bb9957e23d05 on both, 500s [] at every step, stderr 0 bytes.

## 4. STEP 4 — gate in T

ruff check "All checks passed!"; ruff format --check "2595 files already formatted"; mypy 2.3.1 and 2.5.0 "Success: no issues
found in 195 source files"; bandit exit 0; node --check clean.
Population = every test file under tests/ that NAMES a changed module (grep -w of intake / onepager / onepager_compare /
onepager_risks / schedule_read / session_payload / lodestar_schedule / lodestar_studio / onepager_actions / LodestarServer /
lodestar.server / the bare-name helpers lodestar_probe, schedule_page + the R-F name list): 182 files ($B/mut/R34-B/pop.txt),
ONE pytest per file, sequential, LODESTAR_PYTHON310 set, a private TMPDIR per file (probe/runpop.sh; runs/R34-B/pop_plain/,
pop_browser/ — summary.txt + one log per file).
- 162 non-browser files: 6,829 passed, 4 failed, 86 xfailed, 4 skipped. The 4 reds, each read:
  `test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build` and
  `::test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim` = REBUILD NEEDED (expected; 36 passed on the archive
  copy); `test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes` and
  `::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants` = this image's pdfdetach (named environment reds).
  Skips: test_axis_titles 3 (its own conditions: "got empty parameter set", gantt.js / path.js INCIDENTAL_SVG);
  test_onepager_date_runs 1 = `test_switch_off_is_the_pristine_checkout` (LODESTAR_PRISTINE_SRC unset) — RUN SEPARATELY with
  LODESTAR_PRISTINE_SRC = the pristine copy's src: "1 passed" (the population's slides laid out by 0b4dac7's code == this tree's).
- 20 browser files: 1,057 passed, 2 failed: `tests/web/test_onepager_caption_browser.py::test_the_data_date_captions_box_clears_the_last_band_on_both_pages[3]`
  / `[40]` — "assert 495.9784851074219 > 496.5" — RED ON PRISTINE TOO with the SAME numbers (p0 src: "2 failed, 1 passed",
  identical E lines): pre-existing on 0b4dac7, not R3 / R4 (NOTE N4 below).
- No .mpp "LODESTAR is stopping" flake appeared (runs serial).
- The new modules alone on the built T: drawn_dates 37 passed, compare_headings 10 passed; lane_s_dates 43 passed;
  test_lodestar_schedule 28 passed; test_lodestar_status_date 73 passed; test_lodestar_restore_api 30 passed.

## 5. Findings

- **N1 NOTE (prototype apply).** The card's "applies with -3, no conflict (8 files)" did not reproduce in my copy: `git apply -3`
  rc=1 ("repository lacks the necessary blob"), the page_model hunk FAILED; `--reject` applied 10 of 11 files; the rejected
  `model.notices += _headed_notices(st, model)` sits AFTER DD's W6 block, before `model.banner, …` (DDB-X2) — placed by hand.
- **N2 NOTE (words, default).** The record-key refusal (Q10b) and the record-row refusal are worded by me (DDR-A left them to
  the builder): "…carries a status date no slide can draw — a slide draws dates from 0002-01-01 to 9998-12-31 only" /
  "row N of … carries a date no slide can draw — …". Fixed words: no date of the file is echoed (mutants N-W4 / N-W5 red). The
  list / risk row sentences keep their siblings' `row N (lane · name)` prefix (the file's own lane and task name, page only, as
  every sibling skip line does); the intake sentence starts with the file's name, as every intake sentence does.
- **N3 NOTE (ruled behaviour beyond the 500s).** Inside the ruled range (Q9 / Q10 / Q10b), dates that did NOT 500 on T are now
  refused: a typed / proposed 9999-06-30 (T: set / taken, 0/11); a record status_date 0001-12-31 over rows in 0002-01 (T:
  restored, 0/11); year-1 dates 0001-07-03 … 0001-12-31 (T drew them). Year 1 before ~July DID 500 on T (rows 0001-03-01:
  5/11). The ruling's range is applied as written; nothing beyond it.
- **N4 NOTE (pre-existing, not this lane).** test_onepager_caption_browser.py [3] / [40] red on 0b4dac7 itself (same numbers);
  cause UNVERIFIED (not investigated: no R3 / R4 code reaches it differently — identical on both trees).
- **N5 NOTE (instrument).** My first census digest was wrong (read `item.label`; 25 EXC on BOTH trees, so it "agreed"); caught on
  reading the EXC lines, fixed, both sides re-run — the agreeing-but-blind failure QC-1 names.
- **N6 NOTE (TEETH, self-found and closed).** F1-M8 (the headed notice shown only with no typed data date — DD's W6 guard shape)
  survived my first witness set; W5 now types a date and asserts the notice stays: RED by name.
- **N7 NOTE (equivalent survivor).** N-M6b (the risk row checks span[0] only) is equivalent (parse_date's spans never cross a
  year); dismissed as equivalent per ADR-0564.
- No PRODUCT, no open TEETH, no TEXT finding against the built lane. No STOP: every behaviour change is one the rulings name.

## 6. HEAD + patch == T

`$B/patches/R34-on-0b4dac7.patch` sha256 0ce0edba681a0ac3c789c95d682a42b751687fdf67176713dd4a3a8d5b3d2021 (saved twice, same
sha). `git archive HEAD src tests tools lodestar pyproject.toml` into a fresh dir + `git apply --binary` -> "APPLIED"; `diff -r`
(no __pycache__) vs T: "src IDENTICAL", "tests IDENTICAL". T's `git status --short`: 12 M + 2 ?? (the two new test modules); T's
own index untouched (the private index only).

## 7. UNVERIFIED

- 3.11 / 3.12, Windows and macOS (the E-20 member-digest witness on CI's runners settles them).
- Browser files that do not NAME a changed module (the population is by name; R-F's 30 "browser-touching" files by reach): any
  outside my 20 were not run. CI's full suite is the judge.
- The cause of N4 (pre-existing caption-box geometry red).
- The lower edge: year-1 dates that drew on T are now refused (ruled Q9); no operator file reaches them (none of 72 READ files).
- The operator's own files (not in this container).
