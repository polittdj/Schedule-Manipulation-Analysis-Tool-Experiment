# REVIEW-A RETURN — independent merge-readiness review of PR #738 (LODESTAR 2.5.0), final head = b738 HEAD 309041e + STAGED close-out

VERDICT: **APPROVE-WITH-NOTES** — no defect in the tree that blocks. The merge still needs the PR-state steps in §6 (they are
preconditions, not tree defects): push the final head, CI 12/12 on it, retitle, rewrite the body, mark ready.

How I ran: b738 was only read. Two private copies:
- `review/REVIEW-A` — the tree exported from `git ls-files` (incl. staged = working tree; `git diff` unstaged is empty).
- `review/REVIEW-A-git` — `git clone /home/user/b738`, checkout 309041e, `git apply --index` of b738's staged diff, one
  scratch commit 0065e8f (never pushed). Its `ls-tree -r HEAD` equals b738's `ls-files -s` (3,891 entries, byte-identical
  blob ids) — so it IS the final head's tree, with history.

**WARNING about the brief's export command (other reviewers may be affected):** `git ls-files -z | xargs -0 tar -cf - | tar -xf -`
copies only **2,000 of 3,891** files — xargs splits into two tar runs, the reader stops at the first archive's end marker, the
second tar dies with SIGPIPE ("xargs: tar: terminated by signal 13"). Use `git ls-files -z | tar --null -T - -cf - | tar -xf -`.
And a copy without `.git` gives false reds: `ruff check .` reports 1,170 E501 under `00_REFERENCE_INTAKE/` (ruff applies
.gitignore only inside a git repo), and 5 guard/installer tests fail (intake manifest, merge leftovers, two precommit-blocklist
sweeps, installer zip remedy). All of those pass in the git clone. Any reviewer reporting those failures measured its copy.

## 1. Up to date with main; squash conflict
- `git fetch origin main` -> origin/main = 16368b22 (v1.0.320, #760). `git rev-list --count HEAD..origin/main` = **0**;
  `git merge-base HEAD origin/main` = 16368b22 = origin/main. `git merge-tree --write-tree origin/main HEAD`: clean.
  The staged changes touch 31 files, none conflicting (base is main itself). PASS.
- GitHub's head of #738 is still 1b34899 (323e2c1, 8b1e413, 309041e and the staged commit are local only).

## 2. Documents true
- HANDOFF.md read whole (131 lines, 11,904 B). Checked against the tree:
  - Highest ADR on disk 0575 (0569-0575 present, no duplicate number in docs/adr). pyproject 1.0.321; main's 1.0.320 at 16368b22. TRUE.
  - Archive 2,016,613 B, sha256 4f34c4f2…5cf1b, answers "LODESTAR 2.5.0"; identical at 419c1e0, HEAD and staged; `git diff 419c1e0 HEAD -- src` and staged `-- src lodestar/LODESTAR.pyz` empty ("the close-out changes no byte of it and none under src/"). TRUE.
  - Commits d02bbcb, f135412, 9ac9c8b, aba695c, 96097ce, 419c1e0, 2a9e2f7 (RS), ace4c94 (CONV) exist and are ancestors. TRUE.
  - print-marking floor: ci.yml at 419c1e0 `-lt 456`; now `-lt 485` and `MIN_PASSED = 485` (tests/guards/test_print_marking_ci_wiring.py:69); collected counts 98 / 152 / 45 / 190 = 485. TRUE.
  - Zip sha256 5fc11513…a9ec4 (re-hashed), its LODESTAR.pyz = 4f34c4f2…. TRUE.
  - Operator's words "2.5.0 passes" (~17:28Z), known issues accepted, compass/Text4-Flag13 "not reported" — match R-202 verbatim. Next-build answers (1-7, question 3, three builds, Timeline only) match NEXT-BUILD-REQUEST.md. TRUE.
  - Archive rotation: main's current section is at the top of HANDOFF-ARCHIVE.md with only the heading demoted; the rest of main's archive is byte-identical below it (diff empty); exactly one `# (prior)` in HANDOFF.md. TRUE.
  - Every path it names exists (stageF/STAGE-E-BACKLOG.md, EF-SCOPE.md, session19/CP-AUDIT/PLAN-APPROVED.md, both LEAD-RULINGS, NEXT-BUILD-REQUEST.md, the four build files, README/USER-GUIDE/DESIGN-SYSTEM/lodestar/README). `--shortcut` exists (lodestar/__main__.py:126); "25 files" (mpp_bridge.py:33); ADR-0570 item 14 and ADR-0571 item 8 are the two known issues; ADR-0575 has §5 / §7 / §12 / §13; README has "Limits of 2.5" (lodestar/README.md:349). TRUE.
  - No sentence claims CI's result on the final head, the merge, or an unrecorded operator action ("read it off the pull request" throughout).
- Placeholders: no `@@X@@` / `{{…}}` left in a living document (HANDOFF, SESSION-LOG, LESSONS, NEXT-SESSION-PROMPT, ADR-0569-0575, README, USER-GUIDE, DESIGN-SYSTEM, lodestar/README). Hits exist only as quotations (archive lines quoting #744's markers in backticks, NEXT-SESSION.md history) and in notes (stageF `*-DRAFT*.md` drafts, patches, JSON) — not placeholders of this close-out.
- SESSION-LOG has the session's entry (2026-12-17/18, A186); LESSONS-LEARNED Part VIII has the 2026-12-18 entries (lines 438-507+); NEXT-SESSION-PROMPT says Highest ADR 0575 / 1.0.321.
- ADR numbers: open PRs (REST) claim 0561 (#753), 0560 (#752), 0562 (#751), 0556 (#750, already on main), 0558 (#748). 0569-0575 collide with none.
- Text notes (not blocking): see notes list.

## 3. The archive, the hand-over, the installers
- `python tools/lodestar/build_lodestar.py --check` in the copy: "current (2,016,613 bytes)", rc 0. Teeth: one appended comment line in lodestar/__main__.py -> "stale", rc 1; restored -> rc 0.
- `python lodestar/LODESTAR.pyz --version` -> `LODESTAR 2.5.0`.
- Hand-over zip: SHA256.txt matches; extracted LODESTAR.pyz sha256 = 4f34c4f2… = the committed archive; its 28 mpxj files are byte-identical (cmp) to the 28 tracked tools/mpxj files. What the operator tested is what merges.
- Nine installers: each names `schedule_forensics-1.0.321-py3-none-any.whl` only and carries 163d1942030851cae63bbf6cb50e8ed37795bb5a (2 hits each). tests/installer passed in the git clone with the pin dereferenceable (tree-equality leg ran).

## 4. LAW 1 / egress
- `bash tools/ci_cui_guard.sh 16368b22… pull_request` in the git clone (as CI's cui-guard job): "1567 file(s) added/modified/renamed … the blocklist found nothing in this diff", rc 0. `--self-test`: "the hook refused a staged .mpp (exit 1)".
- The hand-over zip was in that diff and passed. Teeth on the zip rule: a PROBE.zip in the same folder with member `mpxj/x.mpp`, staged -> "COMMIT BLOCKED … ZIP carries blocked-extension member(s): mpxj/x.mpp", exit 1. The real zip holds .pyz/.java/.class/.jar/.ps1/.sh only — allowed by the guard's own rules.
- No .mpp/.xlsx/.docx/.xer/.aft added by the session (census of 231 files touched since 6c9e0d1: 9 PNG icon previews, 1 zip, the pyz; no `.py` under notes; `.py.txt` only).
- Egress: tests/guards/test_egress.py passed; the only new socket import in src (lodestar/server.py) sets SO_REUSEADDR/SO_EXCLUSIVEADDRUSE on the local server — no client.

## 5. Statics and tests (copy / git clone)
- ruff check . : All checks passed (git clone; see the warning above for the no-.git copy). ruff format --check . : 2,651 files already formatted.
- mypy src/ (strict): Success, 195 source files. bandit -q -r src: exit 0. node --check on every static/*.js: clean.
- tests/test_state_docs.py + tests/test_standing_rules.py + tests/lodestar/test_lodestar_pyz.py: 48 passed.
- tests/guards + tests/installer (git clone): 582 passed, 2 skipped (the two pre-existing loopback URL round-trips).
- tests/lodestar/test_lodestar_print_sheets_browser.py (staged-edited): 45 passed (117 s).

## 6. What the lead must change before merging
- Push the final head (323e2c1, 8b1e413, 309041e + the close-out commit); CI 12/12 on THAT head; re-check `HEAD..origin/main` = 0 right before merging.
- Title: drop "WIP — do not merge:". Draft -> ready (POST …/pulls/738/ccr/ready_for_review).
- Body is stale and false today: says the archive "still reports 2.4.0", the build files are "deleted at close-out" (R-203 ruled they STAY), "a bar is shaded by the file's % complete" (it is shaded to the Stop date, ADR-0575 §1), "installers' lockstep is red on purpose", and a "NOT in it yet" list of things now done. Replace it.
- Proposed squash title:
  `LODESTAR 2.5.0: native .mpp with field mapping, progress shading, driving slack to a target Unique ID and the paged deck; every printed sheet marked (ADR-0569 … ADR-0575) · v1.0.321 (#738)`
- Proposed squash body (15 lines; each checked against the tree above):
```
LODESTAR 2.5.0: lodestar/LODESTAR.pyz, 2,016,613 B, sha256 4f34c4f2…5cf1b, the frozen archive of 419c1e0, rebuilt byte-identical from src.
A native .mpp (vendored MPXJ, Java 17+) or MS Project XML loads on the Timeline or Compare: swimlane Text field, include Flag field, up to six extra fields; tasks known by Unique ID.
The finished part of each bar is shaded to the task's Stop date; a restored slide says its shading is the file's (ADR-0572).
Driving slack to a target Unique ID on Compare: working days, two decimals, half up, equal to POLARIS's engine.
The paged deck: as many slides as the tasks need, labels never below 5.0 pt, no task left off; every export writes every page.
Print, LAW 1 (ADR-0569): each slide on its own marked sheet, or ONE marked sheet that says why not, incl. a deck whose slides have not arrived.
Reader and record bounds (ADR-0570): XML read as UTF-8 or refused by name; depth / rows / width / grid bounded; drawn dates 0002-01-01 … 9998-12-31.
The data date starts at the drawn schedule's status date (Compare: the CURRENT's); a typed date wins (ADR-0571).
A .mpp is converted only by the converter LODESTAR was built with (25 files hashed), named on the page (ADR-0573); the compass icon (ADR-0574).
POLARIS² changes riding along (ADR-0575 §5): workbook marking, the deck strips' print ink, R4's date bounds, the paged deck on its One-Pager pages.
CI's print-marking floor is 485 (98 + 152 + 45 + 190; ci.yml and MIN_PASSED).
Wheel and nine installers rebuilt at 1.0.321, pinned to MPXJ 163d1942030851cae63bbf6cb50e8ed37795bb5a.
The operator tested the hand-over zip (same archive) and wrote "2.5.0 passes" (R-202); two pre-existing known issues are disclosed and out of 2.5.0 (README "Limits of 2.5", ADR-0575 §7).
ADR-0569 … ADR-0575 and dated amendments to ADR-0541 / 0543 / 0545; README, USER-GUIDE, DESIGN-SYSTEM, lodestar/README and the state documents; the build's notes stay under docs/STATE/lodestar-2.4-build/.
Highest ADR 0575 · product v1.0.321.
```
  (append the session's attribution lines.)

## 7. Things in the diff that may not belong (notes, none blocking)
- Two commit subjects say "WIP-LOCAL … (not pushed)": 29c0f22 (already pushed in the branch history) and 323e2c1 (will be pushed with the final head). The squash removes them from main; untrue only in the branch log.
- The squash lands ~35 MB of hand-over binaries in main's history under wip/notes: session20 LODESTAR-2.5.0.zip (16,435,907 B — the tested artifact, worth keeping), session17 LODESTAR-2.5.0-TEST-CONV.zip (16,408,537 B) and session16 LODESTAR-2.5.0-TEST.pyz (1,931,172 B) — superseded test builds; the operator's choice whether those two stay.
- No scratch file, no stray WIP-LOCAL file, no `.py` under notes, no merge leftovers (test_no_merge_leftovers green).

## Notes (TEXT, non-blocking)
- docs/STATE/HANDOFF.md:115 and docs/STATE/SESSION-LOG.md:21632 say the A186 rulings are "R-188 … R-202"; the staged LEAD-RULINGS-A186.md:306 holds R-203.
- docs/STATE/HANDOFF.md:60 "WP-3 … WP-6, each read by a verifier" — SESSION-LOG's entry and R-203 say WP-3 … WP-5 were read by Opus verifiers and WP-6 by the lead.
- tests/web/test_onepager_deck_browser.py:2713-2715 (staged): the new comment ends mid-sentence ("…which read as LAW 1's").
- HANDOFF.md:3 calls the card "the operator's order of 2026-12-18"; the operator ordered PLAN MODE and efficiency; model and effort were left to the lead (NEXT-BUILD-REQUEST.md:96-98).
