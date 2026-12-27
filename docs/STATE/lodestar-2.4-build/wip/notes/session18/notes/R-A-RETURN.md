# R-A RETURN — lane R attacker (session 18, lead A184; Opus 5.5, Fable spent)

STATUS: DONE. Nothing tracked was edited (T is clean). Written: `$B/lanes/R-design/ATTACK-R.md` (18 premises) and the
notes `$B/notes/R-A.md`. Prototype: `$B/scratch/R-A/proto`.

FELL:
- P11 (PRODUCT, created by the prototype): `json_too_deep`'s regex is quadratic on an unterminated string of escaped
  quotes (32 KB takes 3.4 s). A 200 KB deck record, a 60 KB API body and a PDF attachment get NO ANSWER on proto, with
  the lock held. T answers each in 0.0 s. Measured remedy: a linear regex (0 of 3,000 verdicts differ).
- P14 / Q10 (PRODUCT on proto): a list ending 9998-12-31 plus a data date of 9999-06-30 gives HTTP 500 at all five
  doors, through the control, the record and `/api/preview` (3.10 = 3.13). The cause is the year band in `timescale`.
- P12 (H1, the same class left open): the record's row width × the last row. A 60 KB deck exports until the OOM kill.
- P6 (TEXT): the "headed differently" notice fires on LODESTAR's day suffix alone.
- P15 (pin missed): `test_lodestar_lane_s_dates.py`, 2 tests red. Their windows must move to drawable dates, not to
  None, to avoid weakening the test.

SURVIVED: E-08 with my own bytes (3.10 = 3.13). The census through `intake.take`: 71/71 identical. The carriers: 117
identical, but 0 committed files carry a record. D1's depth at four sites (PDF door: RED on T 3.10, fixed on proto).
E-20: 2 passed. XML depth gives one answer.

NOTES: the day is rounded (8.33 h); `d` heads `ed` values; the E-20 oracle depends on zlib on CI (UNVERIFIED).

UNVERIFIED: ~110 non-browser and 15 browser test files; DD's door; 3.11 / 3.12; Windows and macOS. One OOM kill may have
hit another agent's process.
