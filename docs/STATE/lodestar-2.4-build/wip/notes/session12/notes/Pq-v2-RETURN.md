# Pq-v2 RETURN (16:33Z) — PASS (second, independent NUMBERS verify; nothing wrong found)
Tree wt/Pq @ d20f393d. Six changed files, all Pq's (brief OWNS + R-31 links_form + R-34 dense pins); every changed line read. Import printed under wt, H (`scratch/Pq-v2/h`), the mutant copies.

**Oracle** (`scratch/Pq-v2/probes/dump.py` + `oracle.py`; the oracle imports no product code). Expected values come from each case's RAW rows: K pages; each row and risk exactly once across the pages; no left_off; continued/more consistent; one timescale; subtitles "slide k of K". It also checks the headline L/M/A and "K slides"; "N of M" (drawn = both ends on one page, == the blob's drawn set); marks, notes once, aria; the deck note and read-me K; the K-slides sentence once; `#Pages == deck_json` (absent at K = 1); pptx K == page K; and K = 1 == H.
- 107 cases: the stage's 13, the K = 1 sample, every 10th of `deck_cases()` (761), plus t3/c3. K {1:77, 2:22, 3:5, 8:1, 29:1, 30:1}. **FAULTS 0.**
- t3 reads 816/86/783 on 29 slides (R-27 record). c3: 30 slides, 877 rows. timeline-014 3 of 4. compare-053 2 of 5.
- K = 1: 72 pages are byte-equal to H once R-31's words are put back and the launch token is blanked. Only the five AT_THE_FLOOR pages differ: the blob, plus compare-030's 4.6-pt note.
- Teeth: on H's pages the oracle reports 35 faults. Mutants ma (header = notes; read-me; lanes from page 1; note k+1) → 30 faults by name; mb (Compare's links from page 1) → 4; mc (pages blob without page 1) → 14.

**LAW 1** (`law1.py`, the `#opcPages` sink): the five marks sit in a page-3 row and its swimlane, the sentinel in column G, plus a cross-slide link. The tag and attribute census equals the benign twin (b 48/48, attrs 2468). Raw marks are absent, all six sentinel forms are absent, and the header reads "1 of 1" with 2 notes.

**Re-runs** (wt, one at a time):
- Green: deck_page 19; the twelve 313; tripwire 22; schedule_words 111; lodestar surface_uid 26; links_resume 29; log_counts 13; painters 100; deck_exports 30; monolith 88; inline 7; scoped 7; guards all green.
- Browser: 4 / 9 / 45 passed; page_space 42 passed. Caption [3]/[40] fail: environment-only.
- REBUILD NEEDED: lodestar_pyz 2 failed, installer lockstep 1 failed.
- Red on H code with the build's tests: deck_page 17f/2p, surface_uid 3f, change_log 2f, dense browser 2f by name.

**Gate:** ruff clean; format 1973; mypy 195 ok; bandit 0; 3.10 parse ok; no new `round(`.

**BUILD / rulings:** items 1–8 and R-27/28/29/30/31/33/34/35 are built. ATK-Pq 01–05 and 07, and critic 3/4/5/7, are in the tests. links_form is rendered only by the two POLARIS² bodies.

**Records (not defects):**
- The ink re-pin moved both ink and lane: Pj restores panel/amber on slide 2.
- Interim listing: a link drawn on a later page shows as drawn (ATK-Pq-09).
- `left_off_block` is dead code (R-30).
- The new helpers are public-named, not "private" as the brief said (nit).
- NUMBERS / LAW 1 → stage E.

DEFECTS: none.
