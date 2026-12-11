# LANE CONV — the converter hole (LAW 2, NUMBERS; R-132, R-134, R-135). DESIGN ONLY this round. Lead A183.

THE HOLE (confirmed on the operator's Windows machine, R-135): LODESTAR 2.5's bridge (`src/schedule_forensics/lodestar/mpp_bridge.py`,
`_find_mpxj` / `_converter_places` / `_install_roots`) took the FIRST `tools/mpxj` it found. The TEST build was handed with no
`mpxj` folder beside it, so the bridge used an older POLARIS install's converter (MpxjToMspdi.class sha256 1A2C05DC…, from commit
42d92dc9, 2026-07-16), which writes NO TimephasedData. C' (the reader `lodestar/schedule_read.py` + the page) then saw every task
as "silent" (R-83 L3: no work blocks -> drawn as today) and SHADED the four bars across their recorded stops WITHOUT a notice.
The current class is sha256 DB634566… (163d1942). Nothing told the user which converter ran.
WHAT MUST BE TRUE AFTER (the lead's acceptance lines; trade none away without a ruling):
 (1) LODESTAR never shades a bar SILENTLY on a conversion whose work records it did not get because of the CONVERTER (not the
     file): either it refuses that converter BY NAME (and says how to fix it: keep the mpxj folder beside LODESTAR.pyz), or the
     page withholds the shading and SAYS why.
 (2) The page and the console NAME which converter ran (its path and a fingerprint), with no schedule content (LAW 1).
 (3) Every committed schedule reads exactly as today with the RIGHT converter (census: the C' table DIFFS 0, guard 3, the
     population's shaded / unshaded counts unchanged), on Python 3.10 and 3.13.
 (4) A file that TRULY carries no work records (an MSPDI exported by MS Project without timephased data, a .mpp whose tasks have
     no assignments) is NOT newly refused or withheld unless the lead rules it (R-83 L3 is a decided limit): measure that class.
 (5) The installed POLARIS's converter (`tools/mpxj` under the install folder) is POLARIS's: LODESTAR may refuse it but must not
     change or delete it.

THE DESIGNER (D, Opus high) — MEASURE FIRST (QC-1, QC-3), in copies under `$B/scratch/CONV-D/`, never in `$B/wt/b738` (read-only):
 a. Reproduce the hole RED on #738's head: fetch the July class (42d92dc9) and its lib jars AS THEY WERE at that commit (the class
    alone may not be the whole converter: diff `tools/mpxj/lib` between 42d92dc9 and 163d1942 and say what changed); build an
    "old install" folder; run the archive built from `$B/wt/b738` (build it into scratch with `tools/lodestar/build_lodestar.py`'s
    own code path, never touching the tracked pyz) on the committed twin `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` with the
    bridge finding ONLY that old folder: show 5540 / 5541 / 5543 / 6997 shaded and NO notice; then the vendored converter: unshaded
    with the notice. Print both.
 b. Census of the CLASS: every MpxjToMspdi.class in git history (`git log` on that path via gh API: each sha, date, whether it
    writes TimephasedData — read the .java at that commit), so the design knows which converters exist in the wild (R-135 found
    three on one machine).
 c. Measure (4): on every committed MSPDI / .mpp, how many files / tasks have progress but no work blocks with the RIGHT converter
    (the class a reader-side rule would hit). And what the XML from the OLD converter looks like (no `<TimephasedData>` at all? or
    some?) — the distinguishing signal.
 d. Candidates, each MEASURED on (a), (c) and the census: (i) a fingerprint PIN — the bridge accepts only the converter this
    LODESTAR was built with (sha256 of the class and of every lib jar, written into the archive at build time), else refuses by
    name; and what about a converter that is NEWER or a user pin (`LODESTAR_MPXJ` / `SF_MPXJ_HOME`)? (ii) a capability probe — the
    converter states what it writes (a version line / a marker element), the bridge refuses one that does not; (iii) reader-side —
    a converted .mpp whose XML carries no TimephasedData while tasks have progress withholds every paused-candidate task and the
    page says why (and the MSPDI-upload route?); (iv) a combination. Say which closes (1)-(5) with the fewest new premises, and
    what each costs (the archive's build, the tests that pin the bridge's search, the installers, POLARIS's own importer which
    shares the converter — does POLARIS have the same hole? measure, do not fix).
 e. The RESTORE route (R-133 (a)): does a record written by a pre-C' build restore its done-part cells and shade across a stop
    with no notice today? Measure on #738's head with a record you write by the pre-C' archive (the base of C': read R-127/R-129
    for its commit). Say whether the same design closes it; if not, name it as a separate item for the lead.
 f. Write `$B/notes/CONV-DESIGN.md`: the measurements (commands + printed lines), the candidates' table, the recommended design,
    every premise it rests on (numbered), the tests (red first) and mutants the builder will owe, the README / ADR sentences, and
    the questions the lead must rule (numbered, each with your recommended answer).
THE ATTACKER (A, Opus high): read CONV-DESIGN.md and try to REFUTE each numbered premise by an EXECUTED probe (never by reading
 alone): the candidate that a hostile or merely odd machine defeats (two converters, a pinned one, a symlinked folder, a converter
 whose class matches and whose jars do not, a converter on a read-only share, Windows path case, the .pyz run from a folder that
 holds an old `tools/mpxj`, the installers' layout, Python 3.10); the census numbers re-measured by your own code; the over-refusal
 and over-withhold class. Verdict per premise SURVIVED / FELL with the printed line. Notes `$B/notes/CONV-ATTACK.md`.
THE FOLD (Opus high): fold the attack into `$B/notes/CONV-DESIGN-v2.md` — what fell and what replaced it; the final questions for
 the lead. Nothing is built this round: the lead rules first.

# BUILD ROUND (R-139). The design is `$B/notes/CONV-DESIGN-v2.md` §3-§6 AS RULED in R-139 (Q1-Q13). T = `$B/wt/CONV` (detached at
# #738's head daee665; the lead commits).
THE BUILDER (CONV-B, Opus high) OWNS in T: `src/schedule_forensics/lodestar/mpp_bridge.py` (D1, D2, the sibling of `convert`, the
console lines), the field and its read in `src/schedule_forensics/lodestar/intake.py` (D3) and the held Schedule's type where the
map says it lives, the page's card / Compare slot line in `src/schedule_forensics/web/lodestar_studio.py` (D4 (a)) and the server's
start line (D4 (c)) — ONLY the functions D3 / D4 need; new tests under `tests/lodestar/` (T1-T12); the FIXTURE MOVE BY NAME of
`Machine.mpxj` in `tests/lodestar/test_lodestar_mpp_bridge.py` (monkeypatch the pin to the fake converter's own digests; NO assert
changes; list every test it touches). NOT the builder's: `tools/mpxj/**`, `README` / `docs/**` (the lead's close-out writes §6's
sentences), the pyz (REBUILD NEEDED), POLARIS's importer.
QC-3 FIRST: re-attack the starred premises (P1', P3', P9') on T; THE MAP of Q5 before any edit (STOP if any writer, the record,
doc.notes, a repr, `asdict(CompareDoc)` or `compare_json` reaches the new field, or OnePagerDoc must change). RED FIRST for every
T (the hole red on T: the install-root July-style converter shades the twin's four with no notice), each mutant of §5 red BY NAME
in a copy. Census after: the C' table DIFFS 0, guard 3, "shaded 5340 stopped 166 withheld 4" with the right converter, 3.10 = 3.13.
THE FIRST VERIFIER (CONV-V1, Opus high; edits nothing): the lens — (i) can ANY route still shade silently on a converter that is not
the pinned one (every place `_find_mpxj` / the pins / the install roots can hand over; the Windows case rule simulated; a symlink;
a TOCTOU swap between hash and load — measure the window); (ii) does the path or digest reach ANY export, record, JSON block, log
of schedule content, or error message that leaves the page (LAW 1); (iii) the census and the twin, by your OWN code; (iv) every
builder test red BY NAME on its mutant, and your own mutants of the pin (a jar dropped from the set; normcase dropped; the pinned
branch passing over instead of refusing); (v) the fixture move changed no assert. Findings PRODUCT / TEETH / TEXT / NOTE.

# LOOP 1 (R-143). THE FIXER (CONV-FIX1, Opus high) in T = `$B/wt/CONV`: owns the files CONV-B changed and its new test file.
Do exactly R-143's F1, F2, X1, N2, N4 — each red first on T as it stands, each with a mutant red BY NAME in a copy; nothing else
(STOP, not RECORD). Gate per _COMMON-S16 (every test file naming a function you change).
THE RE-VERIFIER (CONV-RV1, Opus high; edits nothing): the fix's diff only what R-143 orders; re-run V1's mutants V1a-V8 and the
builder's M1-M15 (re-create from their descriptions in CONV-V1.md / CONV-B.md) + R-143's new ones, each red BY NAME; the census
(5340/166/4; 0 of 72 differ; 3.10 == 3.13); RUN the five browser files no one ran (tests/lodestar/*deck*browser*, *frame*browser*,
*page_space*browser*, *progress*browser*, *schedule_page*browser* — find them by name, one file per run, a timeout re-run ALONE).
Verdict PASS / REOPEN.
THE SECOND VERIFIER (CONV-V2, Opus high; edits nothing; Fable is spent): a lens V1 did not use — (i) build the archive the way
the release does (`tools/lodestar/build_lodestar.py` into scratch) and run it from a folder laid out as the hand-over would be
(LODESTAR.pyz + mpxj/ beside it; and WITHOUT mpxj/ beside it with an old POLARIS install root present) under Python 3.10 — the
whole user path: start line, upload, card, notice, exports, restore, Compare; (ii) every place a converter can come from (pins,
beside the archive, beside a checkout, install roots on each OS's layout simulated) against the pin, hunting a silent route;
(iii) README / docstring sentences against behaviour; (iv) your own mutants of the pin's identity code. Findings PRODUCT / TEETH /
TEXT / NOTE.

# LOOP 2 (R-146). THE FIXER (CONV-FIX2, Opus high) in T = `$B/wt/CONV`: exactly R-146's TEETH-1, TEETH-2, TEXT-1, the F1 sentence,
W44 and `_say`'s "…" map — red first, each with a mutant red BY NAME in a copy (V2's W14c, W24, W44 re-created from CONV-V2.md);
nothing else (STOP, not RECORD). NOT the README (the lead's). Gate per _COMMON-S16.
THE RE-VERIFIER (CONV-RV2, Opus high; edits nothing): the fix's diff only what R-146 orders; every earlier mutant (M1-M15, V1a-V8,
MF*, MX*, MN*, RV1/RV2, W14c, W24, W29, W6, W44) red BY NAME (re-create from the notes); the census (5340/166/4; 0 of 72 differ vs
daee665; 3.10 == 3.13); ONCE the user path on an archive built from T under python3.10 -I (mpxj/ beside: named; without: refused
by name, 0 JVM starts); the lane's test files whole. Verdict PASS / REOPEN.

# CARRY-IN (R-147). T = `$B/wt/b738` (branch claude/nice-fermi-vwsjau at 2df26c0 = main ad6bfebe merged in; CONV's final patch
# `$B/wip/CONV-final.patch` applied and STAGED with LODESTAR.pyz, the wheel and the nine installers rebuilt). READ-ONLY for both.
THE CARRY-IN REVIEWER (CONV-CR, Opus high): (1) `git -C T diff --cached` WHOLE: the src / test diff equals `$B/wip/CONV-final.patch`
byte for byte (no drift in the carry), and every changed assert of an EXISTING test file is listed with its ruling (R-139 / R-143 /
R-146 / R-147) — count them; (2) the gate on T, one file per run: every lane test file (converter_pin, mpp_bridge, intake, server,
lane_s_tools, py310, launch, startup_bootstrap, txlog_law1, java_search_roots, review_findings, schedule_words), tests/lodestar/
test_lodestar_pyz.py (lockstep: the archive rebuilt == src), tests/installer/test_installers.py, tests/test_state_docs.py,
tests/guards/test_precommit_blocklist.py, the print-marking wiring guard; ruff check . / ruff format --check . / mypy src/ / bandit;
(3) the archive under Python 3.10: tests/lodestar/test_lodestar_py310.py with LODESTAR_PYTHON310 set. Verdict CLEAN / FINDINGS.
THE BUILT-ARCHIVE PROBE + TEST BUNDLE (CONV-OP, Opus high): build the labelled TEST archive with
`docs/STATE/lodestar-2.4-build/wip/notes/session15/briefs/mk_test_build.sh.txt` (run it with bash from a scratch copy of the script)
on T with the label "2.5.0 TEST 2026-12-11 CONV" into `$B/scratch/CONV-OP/build`; then assemble the HAND-OVER exactly as the
operator will unpack it: a folder holding `LODESTAR.pyz` and `mpxj/` = a copy of T's tracked `tools/mpxj` (git ls-files; say which
files it holds and that the pin's 25 are byte-identical), zipped as `LODESTAR-2.5.0-TEST-CONV.zip` with its sha256. Then AS THE
OPERATOR (unzip into a fresh folder; `python3.10 -I LODESTAR.pyz`; a clean env; an installed-POLARIS-style folder holding the JULY
converter (gh 42d92dc9, 1a2c05dc…) under the install root this OS uses, as CONV-V2 did): upload the committed twin
00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp through the real page; RENDER and LOOK (screenshot) — the start line, the file card
naming `<folder>/mpxj` db634566…, 6997 / 5541 / 5540 / 5543 drawn without shading and named by the notice; export the deck and
read its four bars' Done shapes; then delete `mpxj/` from the unzipped folder and show the refusal BY NAME with 0 JVM starts.
Notes `$B/notes/CONV-OP.md`; the zip and its sha256 stay in `$B/scratch/CONV-OP/` (the lead commits them).
