# Pj-v1-r3 notes Tue Dec  8 10:24:27 UTC 2026
- 10:24Z start. HEAD 7c0fed12 = H5 OK. status: 4 M static + M page-space test + ?? deck test (all Pj's OWNS). sha at start scratch/Pj-v1-r3/sha_start.txt
  (css 464ec7c7 op 3b27be59 opc 60a06f68 links 1230e8ac deck 35176609 ps 5ef2c9db). No pytest/chrome alive at start.
- READ: _COMMON-R4, RULINGS A178 (R-27..R-54), brief, addendum, ATK2 amendments, ATK/ATK2/CRITIC/CRITIC2/Ps returns, Pj RETURN, v1, v1-r1, v1-r2(+DEFECTS), fix r1/r2/r3.
- src diff read whole (app.css +40, onepager.js, onepager_compare.js, links.js section 4).
- 10:26Z import under wt/Pj/src printed; gate: ruff All checks passed!; format 2069 already formatted; mypy no issues in 195; bandit exit 0; node --check x3 ok
- 10:28Z BUILD deck file whole: "55 passed in 115.46s".
- 10:36Z LENS B H5 copy scratch/Pj-v1-r3/h5 (git archive H5 + the two test files; links.js sha c0ee34ea == H5's): deck file "51 failed, 4 passed in 442.65s"
  (out/h5_deck.out). 4 green on H5: pdf reader (instrument test), one_slide census x2, blob-does-not-parse. Every other id red by name.
  -> TEXT candidate: module docstring :29-34 says "every test below ... failing on H5 ... except two" — at this head FOUR pass on H5 (reader test too),
     and "(no mutant was run against it ...)" — v1's MV3 was red against it (v1-RETURN). Stale.
- 10:41Z H5 page-space re-pinned set "9 failed, 1 passed, 34 deselected in 269.40s" (out/h5_ps.out; the 1 = console-operator one-slide pair, by design).
- 10:45Z case search (seam): my cases timeline-143 K3, -176 K3, compare-287 K3, -035 K2 links[1,0], -222 K2 [1,0]; K1 timeline-127 (4 links), compare-109 (4 links). poppler present (local only).
- NEXT: probes/a1.py (pages+print+themes+UNCLASSIFIED+es), a3 (one-shot), a4 (marks).
- 10:44Z a1 (out/a1.out, a1_variants.out): pages run 7 cases (t143 K3, t176 K3, c287 K3, c035 K2, c222 K2, t127 K1, c109 K1): ALL OK (walk by Next + arrows, keys/items/links/sub == seam page k, blob K, headline K, read-me K, print-media DOM strips==banners, ONE line==served attr, ink >=4.5 on white, Letter+A4 sheets==K landscape, poppler marking x2 source x1, no sentinel). variants (UNCL+es t176/c222, UNCL c109 K1, es t127 K1, 4 themes c035): RESULT 343 ok 0 bad. (first run's 58 'after print' fails = MY probe bug: walk=False left slide 1; fixed)
- 10:46Z a3 one-shot (t143 K3, c287 K3, from last slide): title/today/links(add on last slide, drawn there)/window(whole) keep slide K (store at doc start ONE int, after []), reload->1, empty window -> no host, key gone, show all ->1, upload ->1: RESULT 46 ok 0 bad. a4 marks (my rows: marks on FIRST + middle row, sentinel in TWO unselected cols, file named with marks; t/c x K3/K1): RESULT 248 ok 0 bad (no sentinel in response/DOM/sheets/pdftotext; marks text; b/tags == plain; line==served whole).
- 10:50Z mutant scan: compare status_label constant ('column F') over 64 decks -> tip.label mutant equivalent (skipped). Candidate MUT-A: onepager.js clamp Math.min(was,K-1) -> was % K (timeline seeds only '7' at K2 = same answer).
- 10:51Z MUT-A (scratch mut/: onepager.js `at = P ? was % P.length : 0`) SURVIVES: deck file whole "55 passed in 114.09s" (out/mutA_deck.out); subset -k one-shot "7 passed".
  Behaviour (probes/b1.py, out/b1_mutA.out) timeline-005 K2, seeded key then reload: BUILD seeds 1,2,3,4,7 -> 'Slide 2 of 2' each; MUT seeds 2,4 -> 'Slide 1 of 2'.
  The test's only Timeline clamp seed is "7" (odd: 7 % 2 == 1 == K-1). -> TEETH defect.
- 10:54Z MUT-B (links.js keydown: overflow check only for ArrowRight) SURVIVES: deck file "55 passed in 116.40s" (out/mutB_deck.out).
  Behaviour (probes/b2.py, out/b2_mutB.out): zoomed, slide 2, scrollLeft 200, ArrowLeft: BUILD stays 'Slide 2 of 2' (t005) / 'Slide 2 of 3' (c068);
  MUT -> 'Slide 1 of 2' / 'Slide 1 of 3'. Tests press only → while zoomed (on slide 1, where ← is a dead end anyway). -> TEETH defect.
- 10:55Z MUT-C (compare clamp -> modulo) RED BY NAME: own_forms[compare] '1 failed, 6 passed, 48 deselected' (out/mutC.out): Compare's clamp is held; the Timeline's is not (MUT-A). mut copy restored.
- 11:03Z page-space BUILD whole '44 passed in 458.69s'.
- 11:12Z must-hold A (28 files, out/musthold_A.out) all green (tripwire 22 passed; deck_page 19; source 25; audits xfailed as baseline; pyz 36); B browser (out/musthold_B.out): onepager 4, compare 9, links 45, render_throw 10, chartframe order 8, print_noprint 1, control census 59 passed; installer 1 failed = wheel lockstep naming EXACTLY the 4 static files (REBUILD NEEDED, expected); caption [3]/[40] env-only.
- 11:16Z lodestar_server 197 passed. QC-2 text checked. RETURN written (FIX-NEEDED: 0 PRODUCT, 2 TEETH (MUT-A, MUT-B), 1 TEXT (docstring :29-34)). sha unchanged; no run of mine alive. DONE.
