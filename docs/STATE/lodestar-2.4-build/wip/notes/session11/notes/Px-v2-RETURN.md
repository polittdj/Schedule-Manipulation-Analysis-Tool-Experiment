# Px-v2 RETURN — FIX-NEEDED (tests only; the product checked right). wt/Px untouched (`git status` md5 9d5d147e before and after). 07:31Z, uptime 23:31, load 1.5. Scratch: scratch/Px-v2/ (probes/lensA.py, restore.py, f3.py, relread.py, mkmut.sh)

DEFECTS (my mutants of NEW code survive `test_onepager_deck_exports.py` "25 passed"; my reader catches each; none is equivalent)
1. M6: PDF pages 2..K written in reverse (`annex=[*pages[:0:-1], …]`). It also survives painters_render + pdf_export ("2 failed [pdfdetach, env], 86 passed"). lensA: "PROBLEM s120 pdf page 2 lacks slide 2 of 4". NUMBERS: no test pins the PDF's page order.
2. M4 / M16: the links annex past one page. M4 repeats page 1's rows; M16 puts the source line on the first annex page only. A 40-link deck gives "/Count 5 = K 3 + annex 2". lensA: "annex 'Row 000' is on slide 1: 2" and "pdf page 5 no source line". No test builds an annex of more than one page. LAW 1 / NUMBERS.
3. M15: notes-slide Overrides for every slide. It also survives pptx_roundtrip + interop ("83 passed, 11 skipped"). lensA: "Override for a missing part /ppt/notesSlides/notesSlide2.xml".
4. STILL OPEN (from Px-v1-r2's Y3/Y4, re-checked by reading the file): `_k_slide_inputs` holds no Compare deck, and no test checks a Compare links annex.

LENS A (my own zip/XML/PDF-xref readers): K 3/3/4/7, PROBLEMS 0. Each check passed: parts, sldIds 256.., rIds, Overrides, `<Slides>K`; notes only on cross-link slides, 2 per link; /Count = K + annex; 1 attachment; pptx record == pdf record == HEAD's; marking + source + "slide k of K" on every slide and page; items once with the bare lane; settings on slide 1 only; sentinel absent (the twin finds it in pptx, pdf and xlsx); the K sentence once.
- F3 vs HEAD's actions: 96 K=1 cases, 0 unequal. Plng Pkg 6.02 pt and Honeycutt 5.0 pt are K1.
- Restore by record (pptx/pdf/xlsx): equal ×12. From alt text: list and pair equal; s120 4→1, cmp300 7→3.
- R-21: a stripped schedule deck reads "outside its window"; a stripped Excel deck keeps the clause.
- Released 2.2.2 and 2.4.0 (3.10 -I) restore 130 items from pptx, noxml, pdf and xlsx. A PDF with no record: "no slide record". A schedule deck: "format 4". LibreOffice 3/3/4/7.

LENS B: re-pins red on HEAD by name: words 4, page 1, surface_uid 2, change_log 1, painters_render 8. Deck_exports on HEAD: "17 failed, 8 passed" (the 8 pass by design). M21 (R-21 reverted) → fallback 7 red. M3, M9 and M7 are each red by name. Census floors moved 30→5: loosened, named. Tripwire: "22 passed". 64 name-files: green, apart from the env reds (pdfdetach 2, caption [3]/[40]) and the 2 pyz lockstep reds. guards "493 passed"; installer: 1 wheel red. REBUILD NEEDED. Gate clean (mypy 195, bandit 0).
UNVERIFIED: PowerPoint, and whether it tolerates M15-style extra Overrides.
