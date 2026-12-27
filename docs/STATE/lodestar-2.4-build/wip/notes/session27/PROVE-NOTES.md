# Prover notes (A196)
- 1: read COMMON, PROVE, LEAD-A196-LOG, LEAD-A195-LOG, session26 COMMON/BASELINE/lead-byte-check. NOT read: B5.md, B6.md, DRAFT.md, any builder notes or code.
- Design: one file per case on disk (raw layouts, pptx slides, pdf objects, painted DOM + computed style in 4 views and print); a differ that reads both. The population and the fixtures always come from S/base/tests, so a builder's change to a test helper cannot change the cases.
- 2: leg.py written, OLD side started in the background: out/old (one process), log out/old.log
- 3: faces.py (own widths), mock.py (own reading of the rulings + faults), diff.py written; first mock run of 17 cases in 38 s
- 4: OLD done: 1,242 cases in 633 s, one process. OLD alone breaks the new rules by name (out/old-rules.txt), as it must. Mock on 17 cases: EQUAL. Planted faults running: faults.sh -> out/faults.txt
- 5: 36 faults run once: two not named. tone-left was not planted (my mock hit a bar with nothing finished): mended, named now. page-css still EQUAL: being looked at. diff.py now also reads a ground of its own group and hidden part copies (other-form EQUAL)
- 6: 25 more cases (the end of the finished part through a name, its number and its slack run): 1,267 in all, OLD whole. faults.sh runs again with the last instrument
- 7: last instrument (diff.py with groups); faults.sh full run started 01:58Z or so; then run.sh ../base 1 (OLD again) and the mock on every case
- 8: 36 faults, each named; both controls EQUAL (out/faults.txt). Now in the background: run.sh ../base 1 with --no-rules (OLD twice), then the mock on all 1,267 cases -> out/verdict-old-old.txt, out/verdict-mock.txt
- 9: OLD against a second whole run of OLD through run.sh: EQUAL, 763 s on one process (out/verdict-old-old.txt)
- 10: mock on every case EQUAL. A hole found by its count and closed: a one-day bar's two equal dates were read as one text and its copy; fault page-finish planted for it; page faults run again
- 11: DONE. Final diff.py: OLD against its second whole run EQUAL; mock on 1,267 cases EQUAL; other-form EQUAL; 37 faults named (out/faults-exports-and-page.txt, and out/faults.txt for the page after the last change of diff.py).
## How to run
`S/prove/run.sh NEWTREE 2` -> one verdict line, exit 0/1/2; the whole report in out/verdict.txt. Words of the page that were meant to change: a third argument, a regex of cells, for instance 'state\..*\.bar\.lsMenuHelp|html\..*\.lsBar'. They are then listed, not hidden.
## Not covered
POLARIS2's own page painter; pixels (the page is read as elements, computed paint and letter places); real PowerPoint and its Calibri; a risk's impact or a delta INSIDE a bar (none exists in any case); the reveal animation and the studio's rings; the studio script; the words "opposite colour" of the dark views beyond: one colour a view, end mark 7:1 against it.
