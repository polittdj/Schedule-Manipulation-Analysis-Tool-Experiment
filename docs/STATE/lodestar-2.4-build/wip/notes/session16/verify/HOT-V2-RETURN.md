# HOT-V2 RETURN (third run) — 2nd verifier, POLARIS print hotfix, lead A182. 14:10Z.
OPUS 5.5: the Fable agent died ~13:01Z; an Opus continuation returned at 13:35Z (R-128 ruled it). This relaunch re-verified that run by its own runs and went where it had not. T unchanged (diff md5 ba5af7b8).
STATUS: REOPEN (not PASS). S1 and the LAW 1 guard survivors stand. No new product defect.
HELD (real dialog, 46 runs, with MY reader, which I first saw go red on main): T marks every sheet (Tabloid, A3-land, Legal-land Min-hf 175 %, UNCLASSIFIED A5 90 %, /driving-path, /groups, /compare, /settings, inner scrollers at their end); main is red. Only the HUD's letters are lost. The guard prints one sheet with the notice between the bars. Ctrl+P cancel gives the scroll back (CLOSED). The trial merge is clean, and the deck and the studio are pixel-equal. All new witnesses red on main; gate green (83 + 122, wiring 7, statics).
FINDINGS:
- S1 PRODUCT (re-verified, also on main): "Selection only" prints unmarked sheets. It is offered only through Ctrl+P / the menu.
- TEETH (LAW 1): T-ci2 x4 re-verified, plus 3 NEW: a workflow-level `defaults.run.shell`, a job-level `defaults`, `needs: [browser]` on print-marking. T-pg1 and T-pg2 re-verified.
- N-ci1 SETTLED (GitHub docs): a skipped job "will not prevent a pull request from merging, even if it is a required check". A failed need skips `check`, so a red print-marking does NOT block. The fix is `if: always()` on check plus a needs-result step. R-128 forbids any `if:` on check.
- TEXT: ci.yml's "blocks a merge" reasoning. X-q7a is literally true but misleading. X-q7b stands.
- NOTES: N-pw (CI runs Chromium 159, measured on 158), N-z1b (/sra header cut at 100 %), N-halfbox, N-xscroll, vHscreen (screen TEETH).
LEAD RULING: N-ci1 vs R-128.
