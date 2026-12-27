# WP5-V RETURN — verifier of the ADRs (LODESTAR 2.5.0 close-out, lead A186, session 20), 2026-12-18

Tree T = /tmp/claude-0/s/633146967856/scratchpad/build/wt/CLOSE (323e2c1). I edited ONLY docs/adr/0569 … 0575 (7 files,
+127 / -75). No byte under src/, no byte of lodestar/LODESTAR.pyz (sha256 4f34c4f2…cf1b re-read), nothing committed,
nothing staged, nothing pushed, /home/user/b738 only read. My diff: runs/WP5-V/WP5-V-on-323e2c1.patch (sha256 f41dc29d…0477).
The three amendments (0541 / 0543 / 0545) read whole: they follow ADR-0557's block convention and needed no change.

## Verdict
0 PRODUCT. The ADRs' figures hold against their named RETURNs and rulings except the items fixed below. R-202 (a)-(d) applied.

## Figures (QC-1 / QC-2)
- Sampled over 150 figures across the seven ADRs, every LAW 1 / NUMBERS row included: lane P (P-B, P-V1, P-FIX1-4, P-RV1-4,
  PW-DIAG, PW-CHECK, PRT-B, PRT-V, R-173/181/182/186/189/191/199/201), lane R (R12-*, R34-B/V1/FIX1/RV1/V2, SRC-FIX,
  SRC-RV, RVT-RV, DESIGN-R-v2), DD (DD-B, DD-V1, DD-V2, DD-RV2, R-191/193/195), RS / CONV (R-143/146/147/158/159/161/162),
  ICON-B, R-91, CONTRACT.md line refs, DELIVERY-PROBE, TEST-BUILD.md, WP3 / WP4 RETURNs. A script listing every ADR number
  absent from the whole build record found one (CONTRACT :1134, a line ref — checked, true).
- RE-RUN by me on the frozen tree: pyz 2,016,613 B / 60 members / sha 4f34c4f2… / "LODESTAR 2.5.0"; VERSION "2.5.0" and
  the three pins (surface_uid :674 / :677, launch :99); FIRST_DRAWN / LAST_DRAWN / OUTSIDE_DRAWN :382-384; 9 of 9
  installers pin 163d1942; ico 11,281 B; every "(tree: … :N)" line cited (server.py :214, studio.js :749-750, :606-608,
  slide.js :485-487, session_payload :170 / :176 / :1457, schedule_read :2773 / :2786, onepager_compare :2797 / :2814,
  onepager :649 / :3374, studio.py :445-449 / :477 / :1013, mpp_bridge :217 / :328-329, desktop_icon :240, shortcut :59,
  test_desktop_icon :147-149); the hand-over zip (sha 5fc11513…, 28 mpxj files + the pyz); worklist.json counts (2,516 /
  2,371 / open 1,506 = 335 + 69 + 1,102); open PRs' ADR numbers via REST (#748 0558, #752 0560, #753 0561, #751 0562, #750
  edits 0556); no duplicate ADR number; CI on 419c1e0 at 17:26Z (9 of 11 success, test 3.11 / 3.13 in progress).
- `parse_date` from `main`'s released 2.4.0 archive and from the frozen archive: "0026-03-28" / "Mar 28 0026" -> year 26
  on BOTH; "3/28/0026" -> 2026, "1/15/0099" -> 2099 on BOTH (parser level only; drawing on 2.4.0 not run).

## Findings
- TEXT (fixed): ADR-0569 stated the print-marking floor as 456 at "ci.yml :266-271, wiring :65" — on this tree WP-3 made it
  485 = 98 + 152 + 45 + 190 (WP3-RETURN; ci.yml :270, MIN_PASSED :69). Decision 6, the table (a WP-3 row), limit 12
  (T1-T8 now WITNESSED), a new limit 13 (WP-3's P-5 deferral, unpinned error text), Consequences and UNVERIFIED updated;
  ADR-0575 §2 / §7 likewise (E-20-F2 deferral recorded).
- TEXT (fixed): ADR-0570 limit 12 "972-973 from 20 frames deeper" — R12-RV3 prints 973; "972" has no source.
- TEXT (fixed): ADR-0569's P-FIX3 / P-RV3 row credited "5 of 5 hostile rows" to P-RV3 — it is P-FIX3's; mutant wording made
  unambiguous. ADR-0571's pyz 1,988,875 B sourced to R34-V1 (not in R-192 / R-193). ADR-0570 ":2797, :2814" named its file.
- TEXT (fixed, stale after WP-4): ADR-0573 ("SF_MPXJ_HOME advice: WP-4's edit") and ADR-0575 §9 (R-L1 README sentence;
  assumption 8 "needs a RUN") now say what WP-4 did (WP4-RETURN).
- TEXT (fixed, R-202): (a) 0570 limit 14, 0571 limit 8, 0575 §7 — OUT of 2.5.0, disclosed, workaround (calendar button or
  slider) for item 1; item 2's 2.4.0 status measured for m/d/yyyy (WP-4) and UNVERIFIED for ISO / "Mar 28 0026". (b)
  package 1.0.321 in all seven headers. (c) 0575 §13: the build folder stays. (d) 0570 limit 10, 0574, 0575 §12: defaults
  stand. R-202 added to the rulings lists.
- TEXT (fixed): "What fell" now states R-191 (the lead changed the repository under its own gate) and R-190 (round 2 run
  twice) in ADR-0569 too, and R-191 plainly in 0575 §6. R-196, R-198 / R-199 were already plain.
- TEXT (fixed): CI / operator test — every CI sentence now carries a dated read and "read off the pull request"; 0575 §10
  says the operator's test result is read in the session record, not here. No ADR claims CI's final result or the merge.
- NOTE: 0571 limit 8's workaround — DELIVERY-PROBE drove neither the calendar picker nor the slider; the slider is SRC-RV's
  (786 key steps, 0 wrong); the picker is UNVERIFIED (said in the ADR).
- NOTE: R-202 is not yet in LEAD-RULINGS-A186.md (it ends at R-201); the ADRs now cite R-202 — the lead must record it there.
- NOTE: CONTRACT.md:1 says it is deleted at close-out; R-202 (c) keeps the folder but does not rule that file. 0575 cites it
  by line; 0575 §13 now says a deletion leaves those citations in git history only. The lead's call at WP-6.
- NOTE: DELIVERY-PROBE TEXT 3 and NOTES 7 / 8 are placed by no ruling; 0575 §7 lists them as follow-up items.
- NOTE: EF-SCOPE's ADR-0554 / ADR-0556 amendments were not made (not in this brief; WP5 said so too).

## Gate
- ADR-reading tests (state docs, standing rules, nine audit modules, loopback allowlist, precommit blocklist): "3 failed,
  291 passed, 2 skipped, 94 xfailed" — the 3 are the expected WP-6 reds (HANDOFF / SESSION-LOG / NEXT-SESSION-PROMPT lack
  0575). Same 3 before my edits. Control: with 0569-0575 held out in a copy, test_state_docs 5 passed (DOC-014 reads the
  git index in that copy, so its control was not established there; WP5's own control held it).
- `ruff format --check .` 2,647 files already formatted (ruff 0.16.9); the seven ADRs carry no fenced python.

## lead_ruling_needed
none.
