# Fixer 5: in the exports, no letter lost on the white line and no stray white letter (COMMON.md; R-A196-6; the look is built: `../B5-NOTES.md`)
Work in the main checkout on `claude/amazing-archimedes-78n7r7`, alone in it. Notes: append to `../B5-NOTES.md`. Commit small.
The page is right already: it cuts every letter exactly, with a third ink on the end mark (keep it). The lead looked at the sheets of the PowerPoint and the PDF and saw at once:
- (a) Orange, Gold, Teal: "Both dates inside" begins right after the finished part, and its "B" is white on the bar, the rest black. The letter only touches the white line, or its own side air does.
- (b) Every colour: a letter, or a date's digit (Compare's "1/27/25"), that stands on the 1-pt end mark is white on white and partly or wholly gone ("modu e"). On a date that is not a matter of taste.
**R-A196-6.** A bar has THREE grounds: the finished part up to 1 pt before its end, the end mark (that last point, the opposite colour), the bar. A letter takes the ink that leaves most of it readable. For each letter of a text inside a bar with a finished part, take the share of its INK box (its cell less its side air: read the side bearings from the font as the widths were, or take 0.07 em a
side) on each of the three grounds, and give it the one of two inks, the opposite colour or a dark one (the bar's own ink where that is dark, else the finished part's colour), that is readable, 3 : 1 or better, on the larger share; on a tie the bar's own ink. Where a place is known only as a span (kerned or not), judge at both ends and take the ink whose worse case is better. A text of unknown
widths stays white as a whole. A bar finished to its end has no mark; a split bar has one mark at most.
1. Red first on today's tree: (a) and (b) by name in all ten colours, PowerPoint and PDF, both slides, names, start and finish dates; the end of the finished part swept through a name and a date in steps of a tenth of a letter. The oracle works out grounds, places and shares by itself (font files, not our tables) and holds: no letter has less of its ink box readable than the better
   of the two inks could give (0.02 for rounding); no letter beyond the mark is in another ink than its bar's own. Mutants on each part of the rule, red by name.
2. Nothing else changes: same layouts, same shapes, same marks, same texts. Say in the README what is still true of the limit, or take the sentence out.
3. One rename in `test_lodestar_splits_browser.py` carries no `lead note:`; give it one.
4. Remake `sheet-pptx*.png` and `sheet-pdf*.png` in `S/b5/shots/` and look at each; run the touched tests and the One-Pager export suites in parts; statics; rebuild the archive.
Return as B5.md says.
