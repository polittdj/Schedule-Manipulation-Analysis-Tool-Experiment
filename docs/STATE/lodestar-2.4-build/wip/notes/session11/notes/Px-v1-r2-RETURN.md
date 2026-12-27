# Px-v1-r2 RETURN — FIX-NEEDED (tests only; the product is right). wt/Px untouched. 06:35Z, uptime 22:34, load 0.8
DEFECTS (two surviving mutants of NEW code, neither equivalent; `scratch/Px-v1-r2/probes/mkmut.py`):
1. Y3: Compare deck PDF without `_links_annex`. deck_exports "25 passed"; fallback+roundtrip+pdf_export+painters_render "2 failed (pdfdetach), 187 passed". My reader prints "PROBLEM compare-053… annex pages 0 True". Nothing tests a Compare links annex. LAW 1 / NUMBERS.
2. Y4: Compare settings on EVERY slide. deck_exports "25 passed"; interop+onepager_deck+surface_uid "87 passed, 11 skipped". Reader: "PROBLEM pair130 settings record on slide 2 1". `described_once` covers Timeline only. LAW 1.
RED BY NAME: Y1 → written_bare. Y2 → only_cross_slide_links. Y5 → related_both_ways. Y7 → marking_pdf. Y6 → fallback 3. R-21 HEAD-held → fallback 7. Drop-everywhere → fallback 3, payload_uid 4.
RED/GREEN: new file on HEAD "17 failed, 8 passed" (the 8 hold on HEAD by design). Build "25 passed". Re-pins red on HEAD by name.
LENS A: 164 K≥2 decks and 5 fixtures, "PROBLEMS 0". K 3/3/3/4/7. cmp300 last page holds 1 item (NUMBERS). There are 2 notes per cross link. The sentinel twin is caught.
F3 vs HEAD's actions: 599 K=1 (LTF included), 1787 of 1797 equal. The 5 floor cases differ in pptx/pdf only.
Restore by record: deck_json equal ×8. Alt text: list/pair equal; s120 4→1, cmp300 7→3. R-21 holds both ways.
Released 2.2.2 and 2.4.0: 130 restored from pptx, noxml and pdf. A PDF without its attachment: "no slide record". Schedule deck: "format 4". The 3.10 pyz writes K=2. LibreOffice 3/3/4/7.
GATE: clean (mypy 195). Tripwire "22 passed". guards+installer: wheel 1 red. pyz 2: REBUILD NEEDED. Must-hold files green; env reds only.
NOTED: census floors 30→5, named (measured 15/10/7, 8).
UNVERIFIED: PowerPoint; browser files not run.
