# Brief P6b — the studio's SCRIPT on n slides: one host per slide, and pick, drag, hover, rings, scrub, preview, full screen on EVERY host (PLAN 10; P6 SPLIT by [P10B-09]; browser)

Your id: `P6b`. Group G7 with D2p (no shared file); after G6 (P6a, D2b', D2c) is carried in. Read `$B/plan10/briefs/_COMMON-10.txt`
(part of this brief) WHOLE first; then `docs/DESIGN-SYSTEM.md`. Design: `$B/plan10/PLAN-10.md` b.8. Never end your turn on a run; ONE
browser at a time.

## You OWN
`src/schedule_forensics/web/static/lodestar_studio.js`; NEW `tests/lodestar/test_lodestar_slides_browser.py`.

## IN (anchors by name, READ by P10-revise: `paintSlide` (`var host = $("lsSlide")`), the pointer handlers
## (`ev.target.closest("#lsSlide svg")` on pointerdown and on hover, `D.querySelector("#lsSlide svg")` on pointermove), `view.slide`,
## `rings`, `setLead`, `moveDataDate` (the scrub), `previewToday` (`if (res.data.layout) paintSlide(false, res.data.layout)`), `openFull`,
## `readJson("lsState")`, the demo's `if (!$("lsSlide"))`; `lodestar_slide.js::paint(host, L)` READ ONLY — it draws one slide)
1. The n slides STACKED in `#lsSlide`'s panel, one host per slide (slide 1 keeps the id `lsSlide`; the others a class the CSS knows —
   name it for P6c), each captioned "Slide k of n" (n > 1 only); `paint(host, L)` once per host, from `S.slides` when present, else
   `S.layout` (one slide: today's DOM exactly).
2. EVERY interaction works on EVERY host (REVISED [P10B-04]): pick, drag (a link drawn between two items of the same slide), hover,
   rings, the lead item — each handler finds ITS host from the event (`ev.target.closest(<any slide host> svg)`), never `#lsSlide`
   alone; `view.slide` becomes per host. The scrub (`moveDataDate`) moves the today line on EVERY host. A drag between two hosts makes
   no link (an arrow cannot leave a slide) and says so in the page's status line.
3. The preview: `res.data.slides` repaints every host; the count of hosts may change while scrubbing (a window or a data date can change
   n) — hosts are added and removed to match.
4. Full screen: every slide, stacked, in the full-screen box.

## OUT
The print CSS and the page's CSS (P6c); the page model (P6a, carried in); every per-item drawing (D2p).

## Red first (`test_lodestar_slides_browser.py`, Chromium through `browser_chrome.chrome_kwargs()`)
- A 180-row Excel list → 3 hosts, each an `<svg>` whose texts = its layout's (`page_space_painters.dom_scene` per host, `problems ==
  []`); captions "Slide 1 of 3" …; a 4-row list → one host, no caption, today's DOM.
- On slide 3: a pick selects the item; a hover rings it; a drag between two items of slide 3 makes a link (or the page's own rule
  for links, as on slide 1 today); a scrub moves the today line on all 3 hosts. MUTANT (scratch copy): a handler left on `#lsSlide`
  only → the slide-3 case red by name.
- Full screen → 3 slides. With scripting off: the one no-script line, as today. RED on the unchanged tree.
- RENDERS (LOOK at most 2): the 3-slide page in Dark and Bright. Write what you saw.
- Tripwire: `tests/reports/test_record_2_2.py`.

## Gate
Your files; `test_record_2_2.py`; `tests/lodestar/test_lodestar_studio_browser.py` (run, not owned: green, one browser file at a time);
`node --check` on `lodestar_studio.js`; ruff, format. REBUILD NEEDED.
