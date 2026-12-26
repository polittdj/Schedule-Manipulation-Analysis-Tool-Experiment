// lodestar_slide.js — LODESTAR 2.0's slide painter (ADR-0543, the "Console" design handoff).
//
// Paints the layout the SERVER computed (reports/onepager.py, reports/onepager_compare.py —
// the same geometry the PowerPoint export draws) as one SVG in the slide's own 960 × 540-point
// coordinates. Nothing here computes geometry: every x, y, size and route arrives in the layout;
// this file only chooses the paint, in the design's z-order —
//   lanes and grid → logic-link SHAFTS → items (bars and their finished parts, diamonds, ghosts,
//   badges, haloed names and a bar's date runs)
//   → arrowheads and type tags → the data-date line → the legend → pick rings and the drag lead
// — so a link passes BEHIND every bar and name it crosses and its head stays on top. Every colour
// is a token (lodestar_tokens.css), so the four views restyle the slide.
//
// ADR-0545 (nothing off the slide, nothing on anything else): the layout also says how the
// TITLE and the SUBTITLE are set (their size, and their lines when they wrap), gives a swimlane
// name as many lines as it needs, puts a label that fits nowhere beside its shape on rows of its
// own (`lines`, start-anchored at `label_x`, the first line centred on `label_y`), and names the
// spans where the data-date line would cross a label (`today_gaps`) — the line is not drawn
// there. Every text is also HELD to the cell the layout gave it (`textLength`), as a backstop
// for a face the browser substitutes: the layout sizes every cell for the vendored faces, so on
// those no slide needs it (tests/lodestar/test_lodestar_page_space_browser.py asserts that).
//
// LODESTAR 2.4 (dates at the bar; the operator's ruling of 2026-12-01): a bar's start date and
// its finish date are texts of their own (`start_*` / `finish_*`), drawn where the layout put
// them — beside the bar in the label's ink and halo, or inside it at that end — and the label is
// then the name alone. Every text INSIDE a bar (a date or the name) is set in that bar's contrast
// ink (flags G9, G19): the item's group carries `--bar-ink`, the view's `--lane-N-contrast` token of
// its hue (lodestar_tokens.css), and the sheet reads it — ONLY while the layout says the dates are
// at the bar (`date_runs`, flag G20): with the switch off the group carries no style and the sheet
// falls back to 2.2's inside ink, so the slide is main's, colour included.
//
// LODESTAR 2.5 (CONTRACT rulings 22 and 24; the exporters' twin is reports/pptx.py `_finished_part`):
// a bar's FINISHED part is the layout's `progress_x` — read, never computed here from a percent, a
// done part or a date (LAW 2: no `progress_x`, nothing drawn). Right after the bar (so the bar stays
// the item's first shape) come two COPIES of it, each clipped to a band: the SPAN, `x0 .. progress_x`
// in `--done-part`, and — only where the part stops short of the bar's end — the MARK, its last
// point, never more than half of the part (`markRun`), in `--done-opposite`: one colour and its opposite
// in every swimlane (LODESTAR 2.10, the operator's test 1; a tone of each hue before). Both carry
// the bar's own class and transform origin, so they grow with it on the reveal. A Compare row's
// driving-slack run (`slack`) follows its label's last line in the neutral ink, as text only. The
// legend draws the `progress`, `slack` and `percent` kinds as the exporters do; a swimlane's hue is its
// `color` (the legend chip's) — never its index, which runs past the palette on a long deck.
//
// LODESTAR 2.10: every letter takes the ink of the ground it stands on. A text INSIDE a bar is
// painted in the bar's inside ink, and over it a copy in `--done-opposite`, clipped to the finished
// part, and one in `--done-part` over the mark, which is the opposite itself. The cut is the part's
// own edge, so nothing is measured. The copies (`lss-over*`, aria-hidden) have classes of their own,
// so what reads a label reads it once. The % complete after a name is a TAG, in the finished part's
// colour on its opposite, everywhere the same: `numberAt` finds it by the place the layout tied it
// to, and its ground is the one thing measured here (`placeTags`).
//
// LODESTAR 2.9: a task whose work stopped arrives in finished x runs (`pieces`, `dots`, `shaded`,
// `mark`; a prior ghost's `ghost_pieces`), and is drawn from them alone. It is still ONE shape: a
// path of one rounded box a piece, over one dotted line, with one copy of itself clipped to every
// finished run. `pieces` there but EMPTY means that the date window lies wholly inside a stop: the
// dots alone, never a solid bar. The hover gives each piece's own dates (`worked`).
//
// It also draws the overlays the studio drives (the FROM / TO pick rings, the hover ring, a
// demo's pulsing ring, the drag lead) and moves the red line for the data-date scrubber while it
// is dragged — the one position computed here, and only as feedback until the server's own layout
// for the new date arrives (lodestar_studio.js asks /api/preview).
//
// Strict CSP (script-src 'self'): no inline script and no inline handlers anywhere.
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg", D = document;
  var LANES = 10; // swimlane colour c → --lane-(c mod 10 + 1): the exporters' LANE_PALETTE[c] (2.8)
  // every paint's own clip ids: K pages, a repaint and a print of every page never share one
  var serial = 0;

  function el(tag, attrs, text) {
    var n = document.createElementNS(NS, tag);
    if (attrs) for (var k in attrs) if (attrs[k] !== null && attrs[k] !== undefined) n.setAttribute(k, attrs[k]);
    if (text !== null && text !== undefined) n.textContent = text;
    return n;
  }
  function pts(a) { return a.map(function (p) { return p[0] + "," + p[1]; }).join(" "); }
  function diamond(x, y, h) { return x + "," + (y - h) + " " + (x + h) + "," + y + " " + x + "," + (y + h) + " " + (x - h) + "," + y; }
  // a risk's glyph (ADR-0544): a triangle pointing UP, its apex at the row's top, never a diamond
  function triangle(x, y, h) { return x + "," + (y - h) + " " + (x + h) + "," + (y + h) + " " + (x - h) + "," + (y + h); }
  function riskClass(p) { return "is-risk-" + (p.prob || "unknown"); }
  // a swimlane's hue: the N of --lane-N — from the lane's `color`, the number its legend chip and
  // the exporters' LANE_PALETTE read (F-2, LODESTAR 2.5: the index runs on past ten swimlanes and
  // across a deck's pages, the colour does not); a layout older than `color` keeps the index.
  // LODESTAR 2.8 (item 11): the SAME colour the PowerPoint and the PDF paint — --lane-N is
  // LANE_PALETTE[N - 1] in Bright and print, a lighter shade of that hue in the dark views — and
  // the analyst's choice of a lane's colour arrives as its `color`, so nothing here knows of it
  function laneNo(c) { return ((c % LANES) + LANES) % LANES + 1; }
  function laneHue(L, laneIdx) {
    var ln = L.lanes[laneIdx];
    var i = ln && typeof ln.color === "number" ? ln.color : ln && typeof ln.index === "number" ? ln.index : laneIdx;
    return laneNo(i);
  }
  function laneColor(L, laneIdx) { return "var(--lane-" + laneHue(L, laneIdx) + ")"; }
  // the class of a swimlane's chosen background (LODESTAR 2.8.1; the layout's `ground`: White or
  // Grey), "" where none is chosen — the swimlane keeps the tint of its own colour
  function laneGround(ln) { return ln && ln.ground ? "lss-ground-" + slug(ln.ground).toLowerCase() : ""; }
  // the ink of a text set INSIDE a bar of that hue (flag G19): of the view's dark label ink, white
  // and its darkest ink (--ink-darkest: black in a light view), the one with the highest contrast
  // against the bar — chosen per hue and view in lodestar_tokens.css, never here
  function laneInk(L, laneIdx) { return "var(--lane-" + laneHue(L, laneIdx) + "-contrast)"; }
  function slug(s) { return String(s || "").replace(/ /g, "-"); }

  // ── item extents (what the hit area, the rings and the router's crossings all read) ──
  function shapeX(L, p) {
    if (p.x0 === null || p.x0 === undefined) return null;
    if (p.milestone) { var h = (p.ms || L.ms) / 2; return [p.x0 - h, p.x0 + h]; }
    return [p.x0, p.x1];
  }
  function ghostX(L, p) {
    if (p.ghost_x0 === null || p.ghost_x0 === undefined) return null;
    if (p.ghost_milestone) { var h = (p.ghost_ms || L.ms) / 2; return [p.ghost_x0 - h, p.ghost_x0 + h]; }
    return [p.ghost_x0, p.ghost_x1];
  }
  function labelX(p) {
    var x = p.label_x, w = p.label_w || 0;
    if (p.label_anchor === "end" && p.badge) x = p.label_x - (p.badge_w || 0) - 2;
    return p.label_anchor === "end" ? [x - w, x] : [x, x + w];
  }
  // a label on ROWS OF ITS OWN (ADR-0545): the layout's `lines`, drawn instead of `label`
  function ownRows(p) { return !!(p.lines && p.lines.length); }
  function labelY(p) { return p.label_y === null || p.label_y === undefined ? p.y : p.label_y; }
  // a bar's two DATE RUNS (LODESTAR 2.4): [side, class]; a run's x-extent, the cell the layout
  // reserved for it (`*_w`) from the x its anchor holds — null when the item draws none
  var RUNS = [["start", "lss-start-date"], ["finish", "lss-finish-date"]];
  function runSpan(p, side) {
    var x = p[side + "_x"], w = p[side + "_w"] || 0;
    if (!p[side + "_label"] || x === null || x === undefined) return null;
    return p[side + "_anchor"] === "end" ? [x - w, x] : [x, x + w];
  }
  function extent(L, p) {
    var xs = [], s = shapeX(L, p), g = ghostX(L, p), lab = labelX(p);
    if (s) xs.push(s[0], s[1]);
    if (g) xs.push(g[0], g[1]);
    if (p.arrow_x0 !== null && p.arrow_x0 !== undefined) xs.push(p.arrow_x0, p.arrow_x1);
    if (!ownRows(p) || !xs.length) xs.push(lab[0], lab[1]); // its rows have a hit area of their own
    if (p.badge) xs.push(p.badge_x, p.badge_x + p.badge_w);
    if (p.done && p.done_x !== null && p.done_x !== undefined) xs.push(p.done_x - p.done_r, p.done_x + p.done_r);
    RUNS.forEach(function (r) { var d = runSpan(p, r[0]); if (d) xs.push(d[0], d[1]); }); // its dates: on its row
    return [Math.min.apply(null, xs), Math.max.apply(null, xs)];
  }
  // the runs themselves, on the bar's own row and centred like a label there, each where the
  // LAYOUT put it: beside the bar in the label's ink with the label's halo, or inside it at that
  // end in the bar's contrast ink with none (lodestar_studio.css: .lss-date / .lss-date.is-in).
  // Each is held to its cell — exactly inside the bar, with a label's 2% beside it.
  function dateRuns(g, L, fits, p, over) {
    RUNS.forEach(function (r) {
      var side = r[0], inside = !!p[side + "_inside"];
      if (!runSpan(p, side)) return;
      var t = el("text", {
        x: p[side + "_x"], y: p.y + L.label_pt * 0.35, "text-anchor": p[side + "_anchor"], "font-size": L.label_pt,
        class: "lss-date " + r[1] + (inside ? " is-in" : ""), "stroke-width": inside ? null : (0.42 * L.label_pt).toFixed(3),
      }, p[side + "_label"]);
      g.appendChild(t);
      fits.push([t, p[side + "_w"], inside ? 1 : 1.02]);
      if (inside) over(t, runSpan(p, side), side);
    });
  }

  // where the % complete stands in the lines a label is painted in: [line, place], null for none
  // (reports/onepager.py `number_at`, its twin): right after the name, counted without blanks
  // because a wrapped label loses some — never by its digits: a name may hold "58%" itself.
  // BLANK is Python's own idea of one, which split the lines (a script's \s differs from it)
  var BLANK = /[\t-\r\x1c-\x20\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]/;
  function numberAt(p, lines) {
    var left = p.name.split(BLANK).join("").length, n, i;
    if (!p.percent_label) return null;
    for (n = 0; n < lines.length; n++) for (i = 0; i < lines[n].length; i++) {
      if (BLANK.test(lines[n][i])) continue;
      if (!left) return lines[n].substr(i, p.percent_label.length) === p.percent_label ? [n, i] : null;
      left--;
    }
    return null;
  }
  // its size in a text of `pt` (reports/pptx.py number_bit): 85 %, never under 5 where that is as large
  function numberPt(pt) { return Math.max(0.85 * pt, Math.min(pt, 5)); }
  // a number's ground, UNDER its text: a small rounded box, placed once the text can be measured
  function numberGround(g, tags, number, base, pt) {
    var h = numberPt(pt);
    tags.push([g.appendChild(el("rect", { x: 0, y: base - 0.85 * h, width: 0, height: h, rx: h / 6, class: "lss-number-bg", "aria-hidden": "true" })), number, 0.1 * pt]);
  }

  // the x runs of a bar drawn as finished: the layout's; and the mark at their end, the last point,
  // never more than half of the run it closes (reports/pptx.py finished_mark, its twin)
  function doneRuns(p) {
    if (p.pieces) return p.shaded || [];
    return p.progress_x === null || p.progress_x === undefined ? [] : [[p.x0, p.progress_x]];
  }
  function markRun(p) {
    var m = p.pieces ? p.mark : p.progress_x < p.x1 ? [p.progress_x - 1, p.progress_x] : null;
    return doneRuns(p).filter(function (q) { return m && q[1] === m[1]; }).map(function (q) { return [Math.max(m[0], (q[0] + q[1]) / 2), q[1]]; });
  }
  // the finished part's class; `is-short`: without the bar's own edge, of which a quarter of a point
  // lies inside, where that would leave less than half of the run its mark closes to see
  // (reports/pdf.py _done_edge, its twin)
  function doneClass(p) {
    var mark = markRun(p)[0], run = doneRuns(p).filter(function (q) { return mark && q[1] === mark[1]; })[0];
    return "lss-glyph lss-shape lss-done-span" + (run && mark[0] - run[0] - 0.25 < (run[1] - run[0]) / 2 ? " is-short" : "");
  }
  // a text INSIDE a bar, over its finished part: the same text once more in the opposite ink, cut
  // at the part's own edges, and once more in the part's own colour over the mark, which IS the
  // opposite; the text itself is cut away there (two paints of one letter look bolder than one),
  // but for its % complete, which has its own ground. `cell`: the text's x extent; what lies clear
  // of it needs no copy.
  function inkOver(clip, id, p, t, cell, copies, tags) {
    var pt = +t.getAttribute("font-size"), y = +t.getAttribute("y"), done = doneRuns(p), mark = markRun(p), g = t.parentNode;
    var dark = done.map(function (q) { return mark.length && q[1] === mark[0][1] ? [q[0], mark[0][0]] : q; });
    function band(a, b) { return el("rect", { x: a, y: y - 1.5 * pt, width: Math.max(0, b - a), height: 2.5 * pt }); }
    function cut(which, runs) {
      var cp = clip().appendChild(el("clipPath", { id: id + which }));
      runs.forEach(function (q) { cp.appendChild(band(q[0], q[1])); });
      return cp;
    }
    [["lss-over", dark, "o"], ["lss-over is-mark", mark, "m"]].forEach(function (ink) {
      var runs = ink[1].filter(function (q) { return q[0] < cell[1] && q[1] > cell[0]; });
      if (!runs.length) return;
      var c = t.cloneNode(true);
      cut(ink[2], runs);
      c.setAttribute("class", ink[0]);
      c.setAttribute("clip-path", "url(#" + id + ink[2] + ")");
      c.setAttribute("aria-hidden", "true");
      Array.prototype.forEach.call(c.children, function (n) { n.setAttribute("class", n.classList.contains("lss-number") ? "lss-over-number" : "lss-over-run"); });
      g.appendChild(c);
      copies.push([t, c]);
    });
    if (g.lastChild === t) return;
    var at = -1e4, rest = done.concat([[1e4, 1e4]]).map(function (q) { var gap = [at, q[0]]; at = q[1]; return gap; });
    var keep = cut("k", rest), url = "url(#" + id + "k)", tag = tags[tags.length - 1];
    if (tag && tag[1].parentNode === t) tag[3] = [t, url, keep.appendChild(band(0, 0))]; // placeTags
    else t.setAttribute("clip-path", url);
  }

  // a COPY of a box clipped to the band ``a .. b`` (a <clipPath> in the slide's one <defs>): the
  // finished part's span and mark, and the legend's — the copy keeps the box's rounded ends
  function clipped(clip, id, box, a, b, attrs) {
    var cp = el("clipPath", { id: id });
    cp.appendChild(el("rect", { x: a, y: box.y, width: Math.max(0, b - a), height: box.height }));
    clip().appendChild(cp);
    var r = el("rect", { x: box.x, y: box.y, width: box.width, height: box.height, rx: box.rx, "clip-path": "url(#" + id + ")", "aria-hidden": "true" });
    for (var k in attrs) if (attrs[k] !== null && attrs[k] !== undefined) r.setAttribute(k, attrs[k]);
    return r;
  }
  // a bar's FINISHED part (LODESTAR 2.5) — the layout's `progress_x`, read: the span from the bar's
  // left end, and, only where it stops short of the bar's end, the mark (`markRun`) in the opposite colour
  // (lodestar_studio.css .lss-done-mark). Nothing without a `progress_x`.
  function finishedPart(g, clip, id, p, box, origin) {
    var px = p.progress_x;
    if (px === null || px === undefined) return;
    g.appendChild(clipped(clip, id, box, p.x0, px, { fill: "var(--done-part)", class: doneClass(p), style: origin }));
    markRun(p).forEach(function (q) { g.appendChild(clipped(clip, id + "-m", box, q[0], q[1], { class: "lss-glyph lss-done-mark", style: origin })); });
  }

  // ── a SPLIT bar (LODESTAR 2.9) ──
  // one path of rounded boxes, `h` high from `y`, each as wide as its run and rounded as a <rect
  // rx="1.2"> of that size is: the pieces of a bar, or of a prior ghost
  function boxes(runs, y, h) {
    return runs.map(function (q) {
      var w = q[1] - q[0], r = Math.min(1.2, w / 2, h / 2), a = "a" + r + " " + r + " 0 0 1 ";
      return "M" + q[0] + " " + (y + r) + a + r + " " + -r + "H" + (q[1] - r) + a + r + " " + r + "V" + (y + h - r) +
        a + -r + " " + r + "H" + (q[0] + r) + a + -r + " " + -r + "Z";
    }).join("");
  }
  function stops(runs, y) { return runs.map(function (q) { return "M" + q[0] + " " + y + "H" + q[1]; }).join(""); }
  // the dots under it, its pieces, then the finished runs and the mark: copies of
  // the same path, each clipped to the layout's runs (a <clipPath> of several bands is their union)
  function splitBar(g, L, clip, id, p, hue, origin) {
    var y = p.y - L.bar_h / 2, d = boxes(p.pieces, y, L.bar_h);
    function copy(cid, runs, attrs) {
      var cp = el("clipPath", { id: cid });
      runs.forEach(function (q) { cp.appendChild(el("rect", { x: q[0], y: y, width: q[1] - q[0], height: L.bar_h })); });
      clip().appendChild(cp);
      attrs.d = d; attrs["clip-path"] = "url(#" + cid + ")"; attrs["aria-hidden"] = "true"; attrs.style = origin;
      g.appendChild(el("path", attrs));
    }
    if (p.dots.length) g.appendChild(el("path", { d: stops(p.dots, p.y), class: "lss-glyph lss-stop", style: origin }));
    if (!p.pieces.length) return;
    g.appendChild(el("path", { d: d, fill: "var(--lane-" + hue + ")", class: "lss-glyph lss-shape", style: origin }));
    if (p.shaded.length) copy(id, p.shaded, { fill: "var(--done-part)", class: doneClass(p) });
    var mark = markRun(p);
    if (mark.length) copy(id + "-m", mark, { class: "lss-glyph lss-done-mark" });
  }

  function doneBadge(parent, cx, cy, r) {
    parent.appendChild(el("circle", { cx: cx, cy: cy, r: r, class: "lss-done" }));
    parent.appendChild(el("polyline", {
      points: (cx - 0.5 * r) + "," + (cy + 0.02 * r) + " " + (cx - 0.12 * r) + "," + (cy + 0.42 * r) + " " + (cx + 0.55 * r) + "," + (cy - 0.4 * r),
      class: "lss-done-check", "stroke-width": Math.max(0.35, r * 0.32),
    }));
  }
  function moveArrow(parent, x0, x1, y, head, slip) {
    var d = x1 >= x0 ? 1 : -1, c = slip ? " is-slip" : " is-pull";
    parent.appendChild(el("line", { x1: x0, y1: y, x2: x1, y2: y, class: "lss-move" + c }));
    parent.appendChild(el("polygon", {
      points: x1 + "," + y + " " + (x1 - d * head) + "," + (y - head * 0.5) + " " + (x1 - d * head) + "," + (y + head * 0.5),
      class: "lss-movehead" + c,
    }));
  }
  function span(s, f) { return s === f ? f : s + " → " + f; }
  // every piece's own dates, of a bar that shows a stop (LODESTAR 2.9); [] for any other
  function worked(what, runs) { return (runs || []).length ? [what + " " + runs.map(function (q) { return span(q[0], q[1]); }).join(", ")] : []; }
  // the % complete the layout wrote after a bar's name, said whole (LODESTAR 2.10); [] with none
  function percent(p) { return p.percent_label ? [p.percent_label + " complete in the file"] : []; }
  function tip(L, p) {
    if (p.kind === "risk") {
      var when = p.finish || p.current_finish || "";
      return p.name + " — RISK · " + when + (p.impact || p.delta ? " · " + (p.impact || p.delta) : "") + " · probability " + (p.prob || "not read");
    }
    if (p.status === undefined) {
      return [p.name + (p.milestone ? " — " + p.finish : " — " + p.start + " → " + p.finish)].concat(worked("worked", p.worked), percent(p)).join(" · ") +
        (p.done ? " · complete" + (L.status_label ? " (" + L.status_label + ")" : "") : "");
    }
    var parts = [p.name];
    if (p.current_start && p.prior_start === p.current_start && p.prior_finish === p.current_finish) parts.push(span(p.current_start, p.current_finish));
    else {
      if (p.prior_start) parts.push("prior " + span(p.prior_start, p.prior_finish));
      if (p.current_start) parts.push("current " + span(p.current_start, p.current_finish));
    }
    parts = parts.concat(worked("prior worked", p.ghost_worked), worked(p.ghost_worked ? "current worked" : "worked", p.worked), percent(p));
    if (p.start_delta_days) parts.push("start " + (p.start_delta_days >= 0 ? "+" : "−") + Math.abs(p.start_delta_days) + " cal d");
    if (p.finish_delta_days) parts.push("finish " + (p.finish_delta_days >= 0 ? "+" : "−") + Math.abs(p.finish_delta_days) + " cal d");
    parts.push(p.status);
    if (p.done) parts.push("complete (" + (L.status_label || "status column") + ")");
    return parts.join(" · ");
  }

  // ── the line under swimlane ``i``, where the LAYOUT put it (reports/onepager.py lane_dividers) ──
  function laneLine(parent, L, right, i) {
    (L.dividers || []).forEach(function (d) {
      if (d[0] === i) parent.appendChild(el("line", { x1: L.lane_col_x0, y1: d[1], x2: right, y2: d[1], class: "lss-lane-divider" }));
    });
  }

  // ── the data-date marker: a dashed red line, a downward triangle at its top, its caption ──
  // ``gaps`` (ADR-0545): the layout's `today_gaps` — sorted, disjoint y-spans where the line
  // would cross a label, a tag or a timescale label. The line is drawn BETWEEN them, never
  // through them; the scrubber's preview passes none (the server's layout for the dragged date,
  // gaps included, arrives a moment later).
  function dataDate(layer, L, x, label, labelX, anchor, gaps) {
    var g = el("g", { class: "lss-dd", "data-ls-dd": "1" }), y = L.year_y0;
    (gaps || []).concat([[L.lanes_y1, L.lanes_y1]]).forEach(function (gap) {
      var stop = Math.min(gap[0], L.lanes_y1);
      if (stop - y > 0.01) g.appendChild(el("line", { x1: x, y1: y, x2: x, y2: stop }));
      y = Math.max(y, Math.min(gap[1], L.lanes_y1));
    });
    g.appendChild(el("polygon", { points: (x - 3) + "," + L.year_y0 + " " + (x + 3) + "," + L.year_y0 + " " + x + "," + (L.year_y0 + 4) }));
    g.appendChild(el("text", { x: labelX, y: L.today_label_y, "text-anchor": anchor }, label));
    g.appendChild(el("title", {}, "DATA DATE " + L.today_iso));
    layer.appendChild(g);
    return g;
  }

  // ── the legend ──
  function legend(svg, L, right, fits, clip, sid, tags) {
    svg.appendChild(el("line", { x1: L.lane_col_x0, y1: L.legend_y0, x2: right, y2: L.legend_y0, class: "lss-rule" }));
    (L.legend || []).forEach(function (e) {
      var g = el("g", { class: "lss-legend", "data-kind": e.kind }), cy = e.y - 2.5;
      if (e.kind === "activity") g.appendChild(el("rect", { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1, class: "lss-legend-sym" }));
      else if (e.kind === "manual") { // added by hand (LODESTAR 2.8, item 8): the bar, outlined dashed
        g.appendChild(el("rect", { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1, class: "lss-legend-sym" }));
        g.appendChild(el("rect", { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1, class: "lss-hand" }));
      }
      else if (e.kind === "milestone") g.appendChild(el("polygon", { points: diamond(e.x + 5, cy, 3.5), class: "lss-legend-sym" }));
      else if (e.kind === "done") doneBadge(g, e.x + 5, cy, 3);
      else if (e.kind === "today") g.appendChild(el("line", { x1: e.x + 5, y1: cy - 4, x2: e.x + 5, y2: cy + 4, class: "lss-legend-dd" }));
      else if (e.kind === "ghost" || e.kind === "removed") g.appendChild(el("rect", { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1, class: "lss-legend-ghost" }));
      else if (e.kind === "slip") moveArrow(g, e.x, e.x + 10, cy, 2.4, true);
      else if (e.kind === "pull") moveArrow(g, e.x + 10, e.x, cy, 2.4, false);
      else if (e.kind === "new") g.appendChild(el("text", { x: e.x, y: cy + 2, class: "lss-legend-new" }, "NEW"));
      else if (e.kind === "progress") {
        // the activity box in the first swimlane hue, its left 6 pt finished; no mark
        var box = { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1 };
        g.appendChild(el("rect", { x: box.x, y: box.y, width: 10, height: 5, rx: 1, fill: "var(--lane-1)", class: "lss-legend-done" }));
        g.appendChild(clipped(clip, sid + "-legend", box, e.x, e.x + 6, { fill: "var(--done-part)", class: "lss-legend-done" }));
      } else if (e.kind === "split") { // the ends of two pieces and the dotted line between them
        g.appendChild(el("path", { d: stops([[e.x + 2.8, e.x + 7.2]], cy), class: "lss-stop" }));
        g.appendChild(el("path", { d: boxes([[e.x, e.x + 2.8], [e.x + 7.2, e.x + 10]], cy - 2.5, 5), class: "lss-legend-sym" }));
      } else if (e.kind === "slack") {
        // the slack run's own two letters, centred in the symbol's 10 x 7 cell at the legend's size
        g.appendChild(el("text", { x: e.x + 5, y: cy + 0.35 * L.legend_pt, "text-anchor": "middle", class: "lss-legend-ds", "font-size": L.legend_pt }, "DS"));
      } else if (e.kind === "percent") { // the bare % of a name's % complete (LODESTAR 2.10), its tag
        var key = el("text", { x: e.x + 5, y: cy + 0.35 * L.legend_pt, "text-anchor": "middle", class: "lss-legend-ds lss-number", "font-size": numberPt(L.legend_pt) }, "%");
        numberGround(g, tags, key, cy + 0.35 * L.legend_pt, L.legend_pt);
        g.appendChild(key);
      }
      else if (e.kind.indexOf("risk-") === 0) g.appendChild(el("polygon", { points: triangle(e.x + 5, cy, 3.6), class: "lss-legend-risk is-" + e.kind }));
      else if (e.kind === "link") {
        g.appendChild(el("line", { x1: e.x, y1: cy, x2: e.x + 7.4, y2: cy, class: "lss-legend-linkline" }));
        g.appendChild(el("polygon", { points: (e.x + 10) + "," + cy + " " + (e.x + 7.4) + "," + (cy - 1.3) + " " + (e.x + 7.4) + "," + (cy + 1.3), class: "lss-head" }));
      } else {
        g.appendChild(el("rect", { x: e.x, y: cy - 3, width: 10, height: 6, rx: 1, fill: "var(--lane-" + laneNo(e.color) + ")" }));
      }
      // the entry's cell: from its text's start to the next entry's symbol (``w`` is the whole entry)
      fits.push([g.appendChild(el("text", { x: e.x + 13, y: e.y, class: "lss-legend-text", "font-size": L.legend_pt }, e.label)), e.w - 13, 1]);
      svg.appendChild(g);
    });
  }

  // ── the CHOSEN timeline rows (LODESTAR 2.10), drawn INSTEAD of the years over the months: every
  // band, stroke, hairline and label where the LAYOUT put it (reports/onepager_tiers.py). The top
  // row's shading fills the timescale strip only, as the years' does ──
  function chosenRows(svg, L, fits) {
    var strip = svg.appendChild(el("g", { class: "lss-tiers" })), top = L.tiers[0];
    top.bands.forEach(function (b) {
      strip.appendChild(el("rect", { x: b.x0, y: top.y0, width: Math.max(0, b.x1 - b.x0), height: Math.max(0, L.lanes_y0 - top.y0), class: "lss-year" + (b.shade ? " is-shade" : "") }));
    });
    L.tiers.forEach(function (t) {
      var row = strip.appendChild(el("g", { class: "lss-tier", "data-unit": t.unit }));
      t.lines.forEach(function (s) {
        row.appendChild(el("line", { x1: s[0], y1: s[1], x2: s[0], y2: s[2], class: "lss-tier-line is-" + t.style }));
      });
      if (t.rule) row.appendChild(el("line", { x1: t.rule[0], y1: t.rule[2], x2: t.rule[1], y2: t.rule[2], class: "lss-tier-rule" }));
      t.bands.forEach(function (b) {
        if (b.label_x === null) return;
        fits.push([row.appendChild(el("text", { x: b.label_x, y: t.base, "text-anchor": t.anchor, class: "lss-tier-label" + (t.bold ? " is-top" : ""), "font-size": t.pt, "letter-spacing": t.track || null }, b.label)), b.label_w, 1]);
      });
    });
  }

  // ── the whole slide ──
  function paint(host, L, opts) {
    opts = opts || {};
    var linkable = opts.linkable || null; // {key: true} — what a pick or a drag may join
    var compare = !!L.summaries;
    var right = L.summary_x1 || L.x1;
    var svg = el("svg", {
      viewBox: "0 0 " + L.w + " " + L.h, class: "lss" + (opts.reveal ? " is-reveal" : ""),
      role: "img", "aria-label": L.title, "data-ls-slide": "1", preserveAspectRatio: "xMidYMid meet",
    });
    var ground = svg.appendChild(el("rect", { x: 0, y: 0, width: L.w, height: L.h, class: "lss-bg" }));
    // the slide's one <defs>, made when a clip first needs it — right AFTER the ground, so the
    // ground stays the slide's first rect and a slide with nothing finished is drawn as before
    var defs = null, sid = "lss-pc-" + (++serial);
    function clip() {
      if (!defs) defs = svg.insertBefore(el("defs", {}), ground.nextSibling);
      return defs;
    }
    // every text with the width of the cell the layout gave it: [element, width, tolerance]
    var fits = [];
    // a number's ground with the number, and a text over a finished part with its copy: settle()
    var tags = [], copies = [];
    // ── the title and the subtitle AS THE LAYOUT FITTED THEM (ADR-0545): its size, its lines —
    // joined they are the whole text (the svg's aria-label) — line j one 1.2-em pitch lower ──
    var headW = right - L.lane_col_x0;
    function header(lines, whole, pt, y0, cls) {
      (lines && lines.length ? lines : whole ? [whole] : []).forEach(function (line, j) {
        fits.push([svg.appendChild(el("text", { x: L.lane_col_x0, y: y0 + j * 1.2 * pt, class: cls, "font-size": pt }, line)), headW, 1]);
      });
    }
    header(L.title_lines, L.title, L.title_pt || 15, L.title_y, "lss-title");
    header(L.subtitle_lines, L.subtitle, L.sub_pt || 6.2, L.sub_y, "lss-sub");
    // ── the timescale: year bands and labels, the dotted month grid, the header rule ──
    // A year's shading fills the timescale strip ONLY — down to the first swimlane, never under
    // the lanes: the lanes are drawn at 16 % over the slide's ground, so a shade under them made
    // every lane step at each 1 January (the operator's request of 2026-12-18, item 7). The PDF
    // and the PowerPoint draw their lanes opaque, so this is where they show it too.
    if (L.tiers && L.tiers.length) chosenRows(svg, L, fits);
    else {
      L.years.forEach(function (b) {
        svg.appendChild(el("rect", { x: b.x0, y: L.year_y0, width: Math.max(0, b.x1 - b.x0), height: Math.max(0, (L.lanes_y0 === undefined ? L.lanes_y1 : L.lanes_y0) - L.year_y0), class: "lss-year" + (b.shade ? " is-shade" : "") }));
        svg.appendChild(el("line", { x1: b.x0, y1: L.year_y0, x2: b.x0, y2: L.lanes_y1, class: "lss-year-line" }));
        // the year label where the LAYOUT centred it (ADR-0545): the band's middle, or beside the
        // data-date marker when that stands there; no label_x, no label
        if (b.label_x !== null && b.label_x !== undefined) svg.appendChild(el("text", { x: b.label_x, y: L.year_y0 + 8.5, "text-anchor": "middle", class: "lss-year-label" }, b.label));
      });
      svg.appendChild(el("line", { x1: L.x1, y1: L.year_y0, x2: L.x1, y2: L.lanes_y1, class: "lss-year-line" }));
      L.months.forEach(function (m) {
        svg.appendChild(el("line", { x1: m.x, y1: L.year_y1, x2: m.x, y2: L.lanes_y1, class: "lss-month-line" }));
        if (m.label) svg.appendChild(el("text", { x: m.label_x, y: L.mon_y1 - 3.5, "text-anchor": "middle", class: "lss-month-label", "font-size": L.month_pt }, m.label));
      });
    }
    svg.appendChild(el("line", { x1: L.lane_col_x0, y1: L.mon_y1, x2: right, y2: L.mon_y1, class: "lss-rule" }));
    if (compare) svg.appendChild(el("text", { x: L.summary_x0 + 2, y: L.mon_y1 - 3.5, class: "lss-sum-head" }, "CHANGE SUMMARY"));
    // ── the swimlanes: band, name block, edge, divider, name ──
    L.lanes.forEach(function (ln, i) {
      var c = laneColor(L, i), lh = ln.name_pt * 1.2, top = (ln.y0 + ln.y1) / 2 - (ln.lines.length - 1) * lh / 2;
      var g = el("g", { class: "lss-lane", style: "--d:" + (i * 70) + "ms" });
      var ground = laneGround(ln);
      if (ground) g.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: L.x1 - L.lane_col_x0, height: ln.y1 - ln.y0, class: ground }));
      else {
        g.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: L.x1 - L.lane_col_x0, height: ln.y1 - ln.y0, fill: c, class: "lss-band" }));
        g.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: L.lane_col_x1 - L.lane_col_x0, height: ln.y1 - ln.y0, fill: c, class: "lss-namebg" }));
      }
      g.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: 3, height: ln.y1 - ln.y0, fill: c }));
      if (i < L.lanes.length - 1) laneLine(g, L, right, i);
      // as many lines as the name needs (ADR-0545: never abbreviated), each held to the name's
      // cell — 7 pt into the column, 1 pt short of its edge (the exporters' text box)
      ln.lines.forEach(function (line, j) {
        fits.push([g.appendChild(el("text", { x: L.lane_col_x0 + 7, y: top + j * lh + ln.name_pt * 0.35, class: "lss-lane-name", "font-size": ln.name_pt }, line)), L.lane_col_x1 - L.lane_col_x0 - 8, 1]);
      });
      svg.appendChild(g);
    });
    (L.summaries || []).forEach(function (s) {
      var ground = laneGround(L.lanes[s.lane]);
      var g = el("g", { class: "lss-summary" }), lh = s.pt * 1.25, top = (s.y0 + s.y1) / 2 - (s.lines.length - 1) * lh / 2;
      g.appendChild(el("rect", { x: s.x0, y: s.y0, width: s.x1 - s.x0, height: s.y1 - s.y0, rx: 1, fill: ground ? null : laneColor(L, s.lane), class: ground || "lss-sum-bg" }));
      s.lines.forEach(function (line, j) {
        fits.push([g.appendChild(el("text", { x: s.x0 + 2.5, y: top + j * lh + s.pt * 0.35, class: "lss-sum-text", "font-size": s.pt }, line)), s.x1 - s.x0 - 5, 1]);
      });
      svg.appendChild(g);
    });
    // ── the logic links' SHAFTS — under every item ──
    var shafts = el("g", { class: "lss-shafts", "aria-hidden": "true" });
    (L.links || []).forEach(function (ln) {
      var len = 0;
      for (var i = 1; i < ln.shaft.length; i++) len += Math.abs(ln.shaft[i][0] - ln.shaft[i - 1][0]) + Math.abs(ln.shaft[i][1] - ln.shaft[i - 1][1]);
      shafts.appendChild(el("polyline", {
        points: pts(ln.shaft), class: "lss-shaft", style: "--len:" + len.toFixed(2),
        "data-pred": ln.pred, "data-succ": ln.succ, "data-kind": ln.kind,
      }));
    });
    svg.appendChild(shafts);
    // ── the items ──
    var items = el("g", { class: "lss-items" }), index = {};
    var barH = L.bar_h, rowH = L.row_h || 10;
    L.items.forEach(function (p, i) {
      var risk = p.kind === "risk";
      var c = laneColor(L, p.lane), key = p.key || "", hot = !!(key && !risk && (!linkable || linkable[key]));
      var g = el("g", {
        class: "lss-item" + (hot ? " is-hot" : "") + (p.status ? " is-st-row-" + slug(p.status) : "") + (risk ? " is-risk" : ""),
        "data-key": key || null, "data-status": p.status || null, "data-kind": p.kind || null,
        style: L.date_runs ? "--bar-ink:" + laneInk(L, p.lane) : null, // a text inside its bar (G19), only with the switch on (G20)
      });
      g.appendChild(el("title", {}, tip(L, p)));
      var ext = extent(L, p), own = ownRows(p), ly = labelY(p), lines = own ? p.lines : [p.label];
      g.appendChild(el("rect", { x: ext[0] - 1, y: p.y - rowH / 2 + 0.5, width: ext[1] - ext[0] + 2, height: Math.max(1, rowH - 1), class: "lss-hit" }));
      // a label on rows of its own is part of what a click or a hover on the item reaches
      if (own) g.appendChild(el("rect", { x: p.label_x - 1, y: ly - L.label_pt * 0.6, width: (p.label_w || 0) + 2, height: (lines.length - 1) * 1.2 * L.label_pt + L.label_pt * 1.2, class: "lss-hit" }));
      var gx = ghostX(L, p);
      if (gx) {
        if (p.ghost_milestone) g.appendChild(el("polygon", { points: diamond(p.ghost_x0, p.y, (p.ghost_ms || L.ms) / 2), stroke: c, class: "lss-ghost" }));
        else if (p.ghost_pieces) { // in its own pieces, with nothing over its stops — [] : no outline
          if (p.ghost_pieces.length) g.appendChild(el("path", { d: boxes(p.ghost_pieces, p.y - barH / 2, barH), stroke: c, class: "lss-ghost" }));
        }
        else g.appendChild(el("rect", { x: p.ghost_x0, y: p.y - barH / 2, width: Math.max(0, p.ghost_x1 - p.ghost_x0), height: barH, rx: 1.2, stroke: c, class: "lss-ghost" }));
      }
      if (p.arrow_x0 !== null && p.arrow_x0 !== undefined) moveArrow(g, p.arrow_x0, p.arrow_x1, p.arrow_y, L.arrow_head, p.status === "slipped");
      if (p.x0 !== null && p.x0 !== undefined) {
        var origin = "transform-origin:" + p.x0 + "px " + p.y + "px;--d:" + (p.lane * 70 + 60) + "ms";
        if (risk) g.appendChild(el("polygon", { points: triangle(p.x0, p.y, (p.ms || L.ms) / 2), class: "lss-glyph lss-risk " + riskClass(p), style: origin }));
        else if (p.milestone) {
          g.appendChild(el("polygon", { points: diamond(p.x0, p.y, (p.ms || L.ms) / 2), fill: c, class: "lss-glyph lss-shape", style: origin }));
          // an item ADDED BY HAND, its mark on (LODESTAR 2.8, item 8): a dashed outline over it
          if (p.dashed) g.appendChild(el("polygon", { points: diamond(p.x0, p.y, (p.ms || L.ms) / 2), class: "lss-hand", style: origin }));
        } else if (p.pieces) splitBar(g, L, clip, sid + "-" + i, p, laneHue(L, p.lane), origin);
        else {
          var box = { x: p.x0, y: p.y - barH / 2, width: Math.max(0, p.x1 - p.x0), height: barH, rx: 1.2 };
          g.appendChild(el("rect", { x: box.x, y: box.y, width: box.width, height: barH, rx: 1.2, fill: c, class: "lss-glyph lss-shape", style: origin }));
          finishedPart(g, clip, sid + "-" + i, p, box, origin);
          if (p.dashed) g.appendChild(el("rect", { x: box.x, y: box.y, width: box.width, height: barH, rx: 1.2, class: "lss-hand", style: origin }));
        }
      }
      if (p.done && p.done_x !== null && p.done_x !== undefined) doneBadge(g, p.done_x, p.y, p.done_r);
      function over(t, cell, which) { inkOver(clip, sid + "-" + i + "-" + which, p, t, cell, copies, tags); }
      dateRuns(g, L, fits, p, over); // a bar's start and finish dates, where the layout put them
      // the label: ONE run centred on the row — or, on rows of its own, the layout's lines
      // start-anchored at label_x, line j centred 1.2 em lower; a risk's impact (or a delta)
      // follows the LAST line. Each line is held to the width the layout reserved (label_w).
      var tx = (!own && p.label_anchor === "end" && p.badge) ? p.label_x - p.badge_w - 2 : p.label_x;
      var extra = risk ? (p.impact || p.delta) : p.delta, t = null, at = numberAt(p, lines);
      lines.forEach(function (line, j) {
        var tied = at && at[0] === j ? at[1] : -1, base = ly + j * 1.2 * L.label_pt + L.label_pt * 0.35;
        t = el("text", {
          x: tx, y: base, "text-anchor": own ? "start" : p.label_anchor, "font-size": L.label_pt,
          class: "lss-label" + (p.inside ? " is-in" : ""), "stroke-width": p.inside ? null : (0.42 * L.label_pt).toFixed(3),
        }, tied < 0 ? line : line.slice(0, tied));
        if (tied >= 0) { // the % complete: a run of its own, its ground under the whole line
          var after = tied + p.percent_label.length, number = el("tspan", { class: "lss-number", "font-size": numberPt(L.label_pt) }, p.percent_label);
          t.appendChild(number);
          if (after < line.length) t.appendChild(D.createTextNode(line.slice(after)));
          numberGround(g, tags, number, base, L.label_pt);
        }
        if (extra && j === lines.length - 1) t.appendChild(el("tspan", { class: "lss-delta " + (risk ? riskClass(p) : "is-st-" + slug(p.status)) }, " " + extra));
        // a Compare row's driving-slack run (LODESTAR 2.5) after the delta: the layout's text, set as
        // text (never markup), in the neutral ink — never a date-status colour
        if (p.slack && j === lines.length - 1) t.appendChild(el("tspan", { class: "lss-slack" }, " " + p.slack));
        g.appendChild(t);
        fits.push([t, p.label_w, 1.02]);
        if (p.inside) over(t, [p.label_x, p.label_x + (p.label_w || 0)], "n" + j);
      });
      if (p.badge) {
        g.appendChild(el("rect", { x: p.badge_x, y: p.y - L.label_pt * 0.6, width: p.badge_w, height: L.label_pt * 1.2, rx: 1, class: "lss-badge-bg is-st-" + slug(p.status) }));
        fits.push([g.appendChild(el("text", { x: p.badge_x + 1.6, y: p.y + L.label_pt * 0.35, class: "lss-badge is-st-" + slug(p.status), "font-size": L.label_pt, "stroke-width": (0.42 * L.label_pt).toFixed(3) }, p.badge)), p.badge_w - 3.2, 1]);
      }
      items.appendChild(g);
      if (key) index[key] = { p: p, g: g, label: t };
    });
    svg.appendChild(items);
    // ── the heads and the type tags — over the items ──
    var heads = el("g", { class: "lss-heads", "aria-hidden": "true" });
    (L.links || []).forEach(function (ln) {
      var g = el("g", { class: "lss-link-head", "data-pred": ln.pred, "data-succ": ln.succ, "data-kind": ln.kind });
      g.appendChild(el("title", {}, ln.pred_name + " → " + ln.succ_name + " (" + ln.kind + ")"));
      g.appendChild(el("polygon", { points: pts(ln.head), class: "lss-head" }));
      if (ln.tag) g.appendChild(el("text", { x: ln.tag_x, y: ln.tag_y, "text-anchor": ln.tag_anchor || "start", class: "lss-tag" }, ln.tag));
      heads.appendChild(g);
    });
    svg.appendChild(heads);
    // ── the data date (its own layer, so the scrubber can redraw it in place) ──
    var ddLayer = el("g", { class: "lss-dd-layer" });
    svg.appendChild(ddLayer);
    if (L.today_x !== null && L.today_x !== undefined) dataDate(ddLayer, L, L.today_x, L.today_label, L.today_label_x, L.today_label_anchor, L.today_gaps);
    // the line under a White last swimlane, over the caption's halo: under it, it was cut away
    laneLine(svg, L, right, L.lanes.length - 1);
    // ── the legend ──
    legend(svg, L, right, fits, clip, sid, tags);
    // ── the overlays: rings (picks, hover, demo) and the drag lead — never printed ──
    var rings = el("g", { class: "lss-rings", "data-noprint": "1" });
    var lead = el("g", { class: "lss-drag", "data-noprint": "1" });
    svg.appendChild(rings);
    svg.appendChild(lead);
    host.textContent = "";
    host.appendChild(svg);
    // a text the face draws wider than the layout reserved is held to its reserved width, so the
    // server's geometry — what the router and the PowerPoint read — stays the truth: an item's
    // label (EVERY item's — a REMOVED row, which has no key, used to be skipped), the summary
    // strip's lines and the tags (ADR-0544), since ADR-0545 the title, the subtitle, every
    // swimlane-name line and every legend entry, and since LODESTAR 2.4 a bar's two date runs
    // (`start_w` / `finish_w`). A backstop for a face the browser substitutes —
    // never what makes a slide fit: the layout sizes each cell for the vendored faces.
    settle(svg, fits, copies, tags);
    refit(svg, function () { settle(svg, fits, copies, tags); });
    return { svg: svg, L: L, index: index, rings: rings, lead: lead, dd: ddLayer };
  }

  // ``tol`` is the overrun a text may keep: a label beside its shape may run 2% long (nothing
  // bounds it); text INSIDE a box (a summary line, a tag) is held to the box exactly — "exactly"
  // to DUST: the browser reports a length in 1/64-px steps, so a tag sized to its box to the
  // hundredth measured 26.40625 against 26.40 and was "squeezed" by nothing (ADR-0545)
  var DUST = 0.02;
  function squeeze(t, w, tol) {
    if (!(w > 0) || !t.getComputedTextLength) return;
    try {
      t.removeAttribute("textLength"); // measure the face itself, never an earlier fit
      var have = t.getComputedTextLength();
      if (have > w * (tol || 1) + DUST) { t.setAttribute("textLength", w.toFixed(2)); t.setAttribute("lengthAdjust", "spacingAndGlyphs"); }
    } catch (e) { /* not laid out (hidden): leave it */ }
  }
  function fitAll(fits) { fits.forEach(function (f) { squeeze(f[0], f[1], f[2]); }); }
  // each number's ground, from its first letter's left edge to its last one's right (either may
  // come first: a name written right to left turns them round), and a little beyond
  function placeTags(tags) {
    tags.forEach(function (tag) {
      try {
        var a = tag[1].getExtentOfChar(0), b = tag[1].getExtentOfChar(tag[1].getNumberOfChars() - 1);
        var x0 = Math.min(a.x, b.x) - tag[2], x1 = Math.max(a.x + a.width, b.x + b.width) + tag[2];
        (tag[3] ? [tag[0], tag[3][2]] : [tag[0]]).forEach(function (box) {
          box.setAttribute("x", x0.toFixed(3));
          box.setAttribute("width", (x1 - x0).toFixed(3));
        });
        if (tag[3]) tag[3][0].setAttribute("clip-path", tag[3][1]);
      } catch (e) { /* not laid out: the number keeps the halo of its ground (.lss-number) */ }
    });
  }
  // what is MEASURED, in order: each text held to its cell, its copy held alike, the tags' grounds.
  // A slide painted where nothing is laid out yet (the full-screen box is filled before it opens)
  // is laid out for this on a stage beside the window, and put back
  function settle(svg, fits, copies, tags) {
    var home = svg.parentNode, stage = null;
    if (home && !svg.getBoundingClientRect().width) {
      stage = D.createElement("div");
      stage.setAttribute("aria-hidden", "true");
      stage.className = "lss-stage";
      D.body.appendChild(stage).appendChild(svg);
    }
    fitAll(fits);
    copies.forEach(function (c) {
      ["textLength", "lengthAdjust"].forEach(function (k) {
        if (c[0].hasAttribute(k)) c[1].setAttribute(k, c[0].getAttribute(k)); else c[1].removeAttribute(k);
      });
    });
    placeTags(tags);
    if (stage) { home.appendChild(svg); D.body.removeChild(stage); }
  }
  // the first paint may precede the web fonts: once they are in, measure again with the real faces
  function refit(svg, again) {
    if (!D.fonts || !D.fonts.ready) return;
    D.fonts.ready.then(function () { if (svg.isConnected) again(); });
  }

  // ── overlays the studio drives ──
  function ringBox(ctx, p) {
    var L = ctx.L, s = shapeX(L, p) || ghostX(L, p) || [p.label_x, p.label_x], hh = Math.max(L.bar_h, L.ms) / 2, pad = 1.8;
    return { x: s[0] - pad, y: p.y - hh - pad, w: s[1] - s[0] + 2 * pad, h: 2 * hh + 2 * pad };
  }
  function ring(ctx, key, cls, tag) {
    var it = ctx.index[key];
    if (!it) return;
    var b = ringBox(ctx, it.p);
    ctx.rings.appendChild(el("rect", { x: b.x, y: b.y, width: b.w, height: b.h, rx: 1.5, class: "lss-ring " + cls }));
    if (tag) ctx.rings.appendChild(el("text", { x: b.x, y: b.y - 1.2, class: "lss-ring-tag " + cls }, tag));
  }
  function setRings(ctx, o) {
    if (!ctx) return;
    while (ctx.rings.firstChild) ctx.rings.removeChild(ctx.rings.firstChild);
    o = o || {};
    if (o.from) ring(ctx, o.from, "is-from", "FROM");
    if (o.to) ring(ctx, o.to, "is-to", "TO");
    if (o.hover && o.hover !== o.from && o.hover !== o.to) ring(ctx, o.hover, "is-hover", null);
    (o.demo || []).forEach(function (k) { ring(ctx, k, "is-demo", o.demoTag || null); });
  }
  function setLead(ctx, d) {
    if (!ctx) return;
    while (ctx.lead.firstChild) ctx.lead.removeChild(ctx.lead.firstChild);
    if (!d || d.x === null || d.x === undefined) return;
    var it = ctx.index[d.from];
    if (!it) return;
    var s = shapeX(ctx.L, it.p) || [it.p.label_x, it.p.label_x];
    ctx.lead.appendChild(el("line", { x1: s[1], y1: it.p.y, x2: d.x, y2: d.y }));
    ctx.lead.appendChild(el("circle", { cx: d.x, cy: d.y, r: 2.4 }));
    ctx.lead.appendChild(el("text", { x: d.x + 4, y: d.y - 3 }, d.over ? "release to link (" + (d.kind || "FS") + ")" : "drop on the successor"));
  }
  function point(svg, ev) {
    if (!svg || !svg.createSVGPoint) return null;
    var pt = svg.createSVGPoint();
    pt.x = ev.clientX; pt.y = ev.clientY;
    var m = svg.getScreenCTM();
    if (!m) return null;
    var loc = pt.matrixTransform(m.inverse());
    return { x: loc.x, y: loc.y };
  }
  // the scrubber's feedback: the red line at ``iso`` on THIS layout's timescale, until the
  // server's layout for that date arrives (a date can re-lay the slide when no window is set)
  function utcDay(y, m, d) {
    // setUTCFullYear, never Date.UTC: Date.UTC reads a year below 100 as 1900 + it (R34-V2 P2)
    var t = new Date(0);
    t.setUTCFullYear(y, m, d);
    return t.getTime();
  }
  function days(a, b) {
    var p = a.split("-"), q = b.split("-");
    return (utcDay(+q[0], +q[1] - 1, +q[2]) - utcDay(+p[0], +p[1] - 1, +p[2])) / 86400000;
  }
  // reports.onepager.mdy's twin: two digits for 2000-2068 (the pivot's own window), four for any
  // other year (2.7, debt B; verify F7)
  function mdy(iso) {
    var p = iso.split("-"), y = +p[0];
    return (+p[1]) + "/" + (+p[2]) + "/" + (y >= 2000 && y <= 2068 ? p[0].slice(2) : p[0]);
  }
  function moveDataDate(ctx, iso) {
    if (!ctx) return;
    var L = ctx.L, total = days(L.t0, L.t1), off = days(L.t0, iso);
    while (ctx.dd.firstChild) ctx.dd.removeChild(ctx.dd.firstChild);
    if (!(total > 0) || off < 0 || off >= total) return;
    var x = L.x0 + off / total * (L.x1 - L.x0), anchor = x > L.x1 - 110 ? "end" : "start";
    dataDate(ctx.dd, L, x, "DATA DATE " + mdy(iso), x + (anchor === "end" ? -3 : 3), anchor);
  }

  window.LSSlide = {
    paint: paint, setRings: setRings, setLead: setLead, point: point, moveDataDate: moveDataDate,
    days: days, mdy: mdy, extent: extent,
  };
})();
