# JOIN-FIX RETURN — STOP (Opus 5.5), 21:54Z
T UNEDITED (git status clean). Red reproduced: the deck file on T gives "24 failed, 39 passed", all 24 at :580 (strips rgb(255,255,255) on rgb(80,43,133); banners black on white). LODESTAR is unaffected (it loads no base.css or app.css; its strips are .ls-print-mark): no archive member changed, no REBUILD.
WHY STOP: R-149's ONE source cannot be met in app.css. The strip needs a white ground of its own. background-color does not inherit, and the deck test pins .op-print-page TRANSPARENT (test_the_source_line_prints_in_an_ink_that_reads_on_white). So the only app.css route writes #000/#fff a second time. The brief says a shared selector in base.css's rule B means: say so first, STOP.
MEASURED IN COPIES:
- A (recommended): rule B's ink moved into ONE shared rule `body>.cui-banner,.cui-banner.op-print-mark{color:#000!important;background:#fff!important;border:0!important;box-shadow:none!important}`. The _BAR_INK literal still occurs once, and the mInk twin then whitens the strips too. Deck 63 passed; cui_marking 89 passed; print_guard 122 passed. Cost: #738's base.css differs from main's by one split rule.
- B: the same four declarations on .op-print-mark in app.css's print block (a second copy). Deck 63 passed.
LEAD RULES: A or B. Then: edit T, the mutant, the full gate list, the real-dialog print (Background graphics off), the screen check.
Notes: $B/notes/JOIN-FIX.md
