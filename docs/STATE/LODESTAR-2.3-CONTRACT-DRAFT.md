# LODESTAR 2.3 — the lead's contract (DRAFT; the close-out folds this into ADR-0546 and deletes this file)

Base: `main` @ `88fd0cf8` (#735, ADR-0545, v1.0.300, LODESTAR 2.2.0). Target: v1.0.301, LODESTAR 2.3.0, ADR-0546.
Both programs share the One-Pager modules: one layout, five painters.

## The operator's ask (2026-12-01, verbatim)

> Reverse this decision "A list too big for one slide leaves its last rows off by name and says so, instead of
> drawing them off the page."  Instead always try and fit everything so that it is readable and legible and a
> reasonable font size but if unable note the first slide that it continues and move the remainder to a second
> slide.  If it helps you can also consider using 11" x 17" for your page size in order to fit all requested
> information. Do not ever omit anything because it doesn't fit.

## The operator's four rulings (2026-12-01, answered to the lead's questions)

1. **Smallest readable task label: 7 pt.** Below it the list continues on another slide.
2. **Page size is the operator's choice:** a page-size setting on each page — 16:9 widescreen by default, 11 x 17 in
   when they pick it. When a list spills onto a second 16:9 slide, the page says whether 11 x 17 would hold it on one.
3. **"Never omit" covers everything:** changes that do not fit a CHANGE SUMMARY box go on a "Change log
   (continued)" slide at the end of the deck, and the legend ALWAYS keeps its swimlane colour chips. Nothing is
   left only in the Excel export.
4. **Slides break between swimlanes:** a swimlane stays whole on one slide whenever it fits (a slide may end
   with empty space); a swimlane too big for one slide is split and marked "continued".

## The lead's decisions (each is a claim to attack before it is built — QC-3)

- **D1 — one floor.** No text the layout sizes is drawn under 7 pt to make a list fit: item labels, swimlane
  names, CHANGE SUMMARY lines. `FLOORS` / `EMERGENCY` below that go. OPEN FOR THE ATTACK: text whose DESIGN size
  is already under 7 pt today (legend 6.5, subtitle 6.2, summary lines, month / year labels, the data-date
  caption, the exporters' source / read-me / marking lines) — measure every one, and price raising each to 7 pt
  against leaving it at its design size and never stepping it DOWN. The lead rules after the measurement.
- **D2 — the fit ladder.** At the chosen page size: one slide, labels from the design size down to 7 pt. If
  that does not hold the list, paginate: FEWEST slides first (found at the 7-pt floor), then the LARGEST label
  size that keeps that count, the same size on every slide of the deck.
- **D3 — where it breaks.** Swimlanes in the list's own order (no reordering). A swimlane that fits an empty
  slide but not the space left starts the next slide. A swimlane taller than a slide is split by rows; every
  part carries the whole name, the later parts marked "(continued)".
- **D4 — what every slide repeats.** Title with "slide k of n", subtitle, the SAME time scale on every slide
  (bars compare across slides), the data-date line, the legend, and the continuation notes: "Continues on slide
  k+1" on every slide but the last (the operator's words: note on the first slide that it continues),
  "Continued from slide k-1" on every slide but the first.
- **D5 — the change log on the deck.** A CHANGE SUMMARY box that cannot hold its swimlane's changes ends "+N
  more on slide m"; the deck then ends with "Change log (continued)" slide(s) carrying every change that fit no
  box, grouped by swimlane, at 7 pt or more. A split swimlane's box: the attack proposes (counts once, lines
  per part). The Timeline deck has no change log.
- **D6 — page size.** Two pages: 960 x 540 pt (13.333 x 7.5 in) and 1224 x 792 pt (17 x 11 in, landscape). A
  per-page session setting, default 16:9, carried in the record so export -> restore returns the same deck. One
  size per deck. All five painters draw either size (the .pptx's slide size, the PDF's MediaBox, the three
  browser painters' viewBox). When a 16:9 list spills, a notice says how many 11 x 17 pages it would take.
- **D7 — nothing else dropped for space.** Legend chips always stay (`LEGEND_CHIPS_YIELD` goes). A year label in
  a band too narrow for it is still drawn (the attack proposes how). A logic link whose two ends are on
  different slides is still shown (a stub at each end naming the slide and the item it runs to — the attack
  proposes). The "rows left off the slide" path (subtitle count, warning, deck notes, the PDF's annex page) is
  REMOVED: there is nothing left off. NOT a fit omission, unchanged: the operator's own date window (R3 stays
  open by decision), the 120-character file-name cap (said at upload), month letters on a narrow axis.
- **D8 — exports and restore.** .pptx: n slides. PDF: n pages. Excel: unchanged tables plus what the deck's
  slides hold (a "Slides" table: which swimlanes and rows on which slide). Each restores to the same deck.
  LODESTAR's studio shows one slide with a pager; the two Polaris² pages show the deck's slides in order.
- **D9 — the proof.** The page-space oracle judges EVERY slide of every deck of the population (zero faults),
  and the deck: every row of the list drawn exactly once; every change on a box or a continuation slide; no
  sized text under the floor; the same time scale on every slide; the continuation notes present and right; no
  slide count above the minimum for its floor. Each new rule red first, each with a hand-built twin.
- **D10 — close-out.** As ADR-0545's: pyz, the gate in chunks, ADR-0546, the state docs, wheel + nine
  installers LAST. ADR-0545's open item 18 (the "LibreOffice drops the alt text" sentence) rides this `src`
  change. Flags F4 and F6 are REVERSED by this unit; F1, F2, F3, F5 stand.

## Assumptions to attack (A1-A12)

A1 the layout can be re-entered per slide with a row subset and a fixed time scale, without rewriting the packer ·
A2 `W`, `H` and every zone constant derived from them can become a page parameter without a silent 960 / 540
left in a painter, a test helper or the oracle · A3 the three browser painters size their viewBox from the
layout (`w`, `h`) · A4 the .pptx writer and the reader take n slides and a slide size; the PDF writer n pages and
a MediaBox · A5 the record (format 1 / 2) can carry a deck and a page size, and a 2.2 program refuses or reads a
2.3 export honestly · A6 at 7 pt a 16:9 slide holds about 40 rows and an 11 x 17 page about 64 (the lead's
arithmetic: lanes zone 421.5 pt, pitch 1.5 x label) — measure on the population · A7 "fewest slides, then
largest label" is well defined and stable (adding a row never REDUCES readability by more than one step) · A8
a swimlane-boundary break never needs more slides than a row-fill break by more than a stated bound · A9 the
CHANGE SUMMARY column still fits at 7 pt and the continuation slide's table has a layout the five painters can
all draw · A10 logic links and risk rows survive a split · A11 the studio, the tour, the DATA drawer and both
Polaris² pages have ONE seam for "which slide" · A12 the population, its digests and the 2.2 pins move for
named reasons only.
