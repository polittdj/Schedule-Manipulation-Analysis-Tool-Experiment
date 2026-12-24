// onepager_compare.js — paints the One-Pager COMPARE slide the server laid out
// (reports/onepager_compare.py) as ONE SVG in the same logical coordinates the .pptx export uses
// (960 x 540 points, 16:9). The ADR-0446 one-pager language plus the delta encoding: the CURRENT
// position solid, the PRIOR as a dashed ghost where it moved (an unchanged item is drawn ONCE), an
// arrow from the old finish to the new one with the move in calendar days, NEW / REMOVED /
// DUPLICATE NAME tags, the status column's check beside what is complete (ADR-0524), and a per-swimlane
// summary column. Geometry is never computed here — only painted — so the page is an honest
// preview of the slide. Since ADR-0545 the calendar-day variance is written in the CHANGE SUMMARY
// column, line by line, not after each label (the layout's `delta` is blank for a compared row).
//
// Strict CSP (script-src 'self'): the layout arrives in a non-executable JSON block (#opcData).
// The data-date marker is the tool-wide SFGantt.dataDateLine (ADR-0342; here the data date is
// TODAY) and the axis captions go through SFChartFrame.axisTitles (ADR-0298).
//
// Intake: TWO slots — PRIOR and CURRENT — each its own form. A drop lands on the slot it was
// dropped on; a drop anywhere else is refused with a hint, because which list is the prior one is
// the operator's choice and the page never guesses it from a file name or a drop position.
(function () {
  "use strict";
  var SVG = "http://www.w3.org/2000/svg";
  function el(tag, attrs, text) {
    var n = document.createElementNS(SVG, tag);
    for (var k in attrs) if (attrs[k] !== null && attrs[k] !== undefined) n.setAttribute(k, attrs[k]);
    if (text !== null && text !== undefined) n.textContent = text;
    return n;
  }
  function laneVar(i) { return "var(--lane-" + ((i % 10) + 1) + ")"; }
  function slug(status) { return status.replace(/ /g, "-"); }
  function diamondPoints(x, y, h) {
    return x + "," + (y - h) + " " + (x + h) + "," + y + " " + x + "," + (y + h) + " " + (x - h) + "," + y;
  }
  // an arrow along y from x0 to x1: a line plus a solid head at x1 pointing the way it moved
  function arrow(parent, x0, x1, y, head, cls) {
    var d = x1 >= x0 ? 1 : -1;
    parent.appendChild(el("line", { x1: x0, y1: y, x2: x1, y2: y, class: "opc-arrow " + cls }));
    parent.appendChild(el("polygon", {
      points: x1 + "," + y + " " + (x1 - d * head) + "," + (y - head * 0.5) + " " + (x1 - d * head) + "," + (y + head * 0.5),
      class: "opc-arrow-head opc-arrow-head-" + cls.replace("opc-arrow-", ""),
    }));
  }
  function span(s, f) { return s === f ? f : s + " → " + f; }
  function tip(p) {
    var parts = [p.name];
    // an unchanged item has ONE set of dates — say them once
    if (p.current_start && p.prior_start === p.current_start && p.prior_finish === p.current_finish) {
      parts.push(span(p.current_start, p.current_finish));
    } else {
      if (p.prior_start) parts.push("prior " + span(p.prior_start, p.prior_finish));
      if (p.current_start) parts.push("current " + span(p.current_start, p.current_finish));
    }
    if (p.start_delta_days) parts.push("start " + (p.start_delta_days >= 0 ? "+" : "−") + Math.abs(p.start_delta_days) + " cal d");
    if (p.finish_delta_days) parts.push("finish " + (p.finish_delta_days >= 0 ? "+" : "−") + Math.abs(p.finish_delta_days) + " cal d");
    parts.push(p.status);
    if (p.done) parts.push("complete (" + (tip.label || "status column") + ")");
    return parts.join(" · ");
  }
  // the status column's check (ADR-0524): a --muted disc ("completed work") with a --bg check, BESIDE the
  // current shape — the same points reports/pptx.py's _done_badge draws
  function doneBadge(parent, cx, cy, r) {
    parent.appendChild(el("circle", { cx: cx, cy: cy, r: r, class: "opc-done" }));
    var vx = cx - 0.12 * r, vy = cy + 0.42 * r;
    parent.appendChild(el("polyline", {
      points: (cx - 0.5 * r) + "," + (cy + 0.02 * r) + " " + vx + "," + vy + " " + (cx + 0.55 * r) + "," + (cy - 0.4 * r),
      class: "opc-done-check", "stroke-width": Math.max(0.35, r * 0.32),
    }));
  }

  // ── ADR-0545: nothing off the slide, nothing on anything else ──
  // The exports set the title at 16 pt and the subtitle at 7.5 pt where LODESTAR's slide sets
  // 15 and 6.2; the layout fits both scales (reports/onepager.py TITLE_EXPORT_F / SUB_EXPORT_F),
  // and this page — the preview of the export — keeps the export's.
  var TITLE_F = 16 / 15, SUB_F = 7.5 / 6.2;
  // a text the face draws wider than the cell the layout gave it is held to that cell — a
  // backstop for a substituted face, never what makes a slide fit (the layout sizes every cell).
  // DUST: the browser reports a length in 1/64-px steps; a text that fits to the hundredth is
  // not "too wide" by that much.
  var DUST = 0.02;
  function squeeze(t, w) {
    if (!(w > 0) || !t.getComputedTextLength) return;
    try {
      t.removeAttribute("textLength"); // measure the face itself, never an earlier fit
      if (t.getComputedTextLength() > w + DUST) { t.setAttribute("textLength", w.toFixed(2)); t.setAttribute("lengthAdjust", "spacingAndGlyphs"); }
    } catch (e) { /* not laid out (hidden): leave it */ }
  }
  function fitAll(fits) { fits.forEach(function (f) { squeeze(f[0], f[1]); }); }
  // the title or the subtitle as the layout fitted it: its lines (joined, the whole text) at
  // its size, line j one 1.2-em pitch lower, each held to the header's width
  function header(svg, L, fits, lines, whole, pt, y0, cls, right) {
    (lines && lines.length ? lines : whole ? [whole] : []).forEach(function (line, j) {
      fits.push([svg.appendChild(el("text", { x: L.lane_col_x0, y: y0 + j * 1.2 * pt, class: cls, style: "font-size:" + pt + "px" }, line)), right - L.lane_col_x0]);
    });
  }
  // an item's label: ONE run centred on its row — or, when the layout put it on rows of its own
  // under the shape (`lines`), those lines start-anchored at label_x, line j centred 1.2 em
  // lower. Returns the LAST line's element (a delta run is appended to it).
  function label(g, L, fits, p, x) {
    var own = !!(p.lines && p.lines.length), lines = own ? p.lines : [p.label], t = null;
    var y = p.label_y === null || p.label_y === undefined ? p.y : p.label_y;
    lines.forEach(function (line, j) {
      t = el("text", { x: own ? p.label_x : x, y: y + j * 1.2 * L.label_pt + L.label_pt * 0.35, "text-anchor": own ? "start" : p.label_anchor, class: "op-label" + (p.inside ? " op-label-in" : ""), style: "font-size:" + L.label_pt + "px" + (p.inside ? "" : ";stroke-width:" + 0.42 * L.label_pt + "px") }, line); // haloed in the slide's ground (ADR-0543)
      g.appendChild(t);
      fits.push([t, p.label_w]);
    });
    return t;
  }
  // The tool-wide data-date marker, fitted to the SLIDE (ADR-0545):
  // (1) its line is NOT drawn where it would cross a label, a tag or a timescale label — the
  //     layout's `today_gaps` (sorted, disjoint y-spans) split the marker's one line;
  // (2) its "DD" label goes. It sits just above the timescale, in the zone the layout now fits
  //     a wrapped title and subtitle into (it lay on a long subtitle's descenders before; on a
  //     second subtitle line it would lie on the words), and the slide labels its data date
  //     itself — the dated caption at the line's foot (.op-today, "DATA DATE m/d/yy") and the
  //     legend's entry — exactly as the exported slide does. The hover title stays.
  function slideMarker(g, top, bottom, gaps) {
    var line = g && g.querySelector("line"), dd = g && g.querySelector("text");
    if (dd) g.removeChild(dd);
    if (!line || !gaps || !gaps.length) return;
    var y = top, last = null;
    gaps.concat([[bottom, bottom]]).forEach(function (gap) {
      var stop = Math.min(gap[0], bottom);
      if (stop - y > 0.01) {
        var seg = last ? line.cloneNode(false) : line;
        seg.setAttribute("y1", y);
        seg.setAttribute("y2", stop);
        if (last) g.insertBefore(seg, last.nextSibling);
        last = seg;
      }
      y = Math.max(y, Math.min(gap[1], bottom));
    });
    if (!last) g.removeChild(line);
  }

  function paint(host, L) {
    var svg = el("svg", { viewBox: "0 0 " + L.w + " " + L.h, class: "op-svg opc-svg", role: "img", "aria-label": L.title });
    var fits = []; // [text element, the width of the cell the layout gave it]
    svg.appendChild(el("rect", { x: 0, y: 0, width: L.w, height: L.h, class: "op-bg" }));
    // ── title block: the layout's own fit (ADR-0545) ──
    header(svg, L, fits, L.title_lines, L.title, (L.title_pt || 15) * TITLE_F, L.title_y, "op-title", L.summary_x1);
    header(svg, L, fits, L.subtitle_lines, L.subtitle, (L.sub_pt || 6.2) * SUB_F, L.sub_y, "op-sub", L.summary_x1);
    // ── header: year bands, month grid ──
    L.years.forEach(function (b) {
      svg.appendChild(el("rect", { x: b.x0, y: L.year_y0, width: b.x1 - b.x0, height: L.lanes_y1 - L.year_y0, class: "op-year op-year-" + b.shade }));
      svg.appendChild(el("line", { x1: b.x0, y1: L.year_y0, x2: b.x0, y2: L.lanes_y1, class: "op-year-line" }));
      if (b.label_x !== null && b.label_x !== undefined) svg.appendChild(el("text", { x: b.label_x, y: L.year_y0 + 9, "text-anchor": "middle", class: "op-year-label" }, b.label)); // where the LAYOUT centred it (ADR-0545): the band's middle, or beside the data-date line; no label_x, no label
    });
    svg.appendChild(el("line", { x1: L.x1, y1: L.year_y0, x2: L.x1, y2: L.lanes_y1, class: "op-year-line" }));
    L.months.forEach(function (m) {
      svg.appendChild(el("line", { x1: m.x, y1: L.year_y1, x2: m.x, y2: L.lanes_y1, class: "op-month-line" }));
      if (m.label) svg.appendChild(el("text", { x: m.label_x, y: L.mon_y1 - 3.5, "text-anchor": "middle", class: "op-month-label", style: "font-size:" + L.month_pt + "px" }, m.label));
    });
    svg.appendChild(el("line", { x1: L.lane_col_x0, y1: L.mon_y1, x2: L.summary_x1, y2: L.mon_y1, class: "op-header-line" }));
    svg.appendChild(el("text", { x: L.summary_x0 + 2, y: L.mon_y1 - 3.5, class: "op-month-label opc-sum-head", style: "font-size:5.5px" }, "CHANGE SUMMARY"));
    // ── swimlanes: band, name block, summary box ──
    L.lanes.forEach(function (ln) {
      var fill = laneVar(ln.color);
      svg.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: L.x1 - L.lane_col_x0, height: ln.y1 - ln.y0, fill: fill, class: "op-lane-band", "data-lane": ln.index }));
      svg.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: L.lane_col_x1 - L.lane_col_x0, height: ln.y1 - ln.y0, fill: fill, class: "op-lane-name-bg" }));
      svg.appendChild(el("rect", { x: L.lane_col_x0, y: ln.y0, width: 3, height: ln.y1 - ln.y0, fill: fill, class: "op-lane-edge" }));
      var lh = ln.name_pt * 1.2, top = (ln.y0 + ln.y1) / 2 - (ln.lines.length - 1) * lh / 2;
      // as many lines as the name needs (ADR-0545: never abbreviated), each held to its cell
      ln.lines.forEach(function (line, i) {
        fits.push([svg.appendChild(el("text", { x: L.lane_col_x0 + 7, y: top + i * lh + ln.name_pt * 0.35, class: "op-lane-name", style: "font-size:" + ln.name_pt + "px" }, line)), L.lane_col_x1 - L.lane_col_x0 - 8]);
      });
    });
    // the lines between the swimlanes, where the LAYOUT put them (reports/onepager.py lane_dividers)
    (L.dividers || []).forEach(function (d) {
      svg.appendChild(el("line", { x1: L.lane_col_x0, y1: d[1], x2: L.summary_x1, y2: d[1], class: "op-lane-divider" }));
    });
    L.summaries.forEach(function (s) {
      var fill = laneVar(L.lanes[s.lane].color), g = el("g", { class: "opc-summary" });
      g.appendChild(el("rect", { x: s.x0, y: s.y0, width: s.x1 - s.x0, height: s.y1 - s.y0, fill: fill, class: "opc-sum-bg" }));
      var lh = s.pt * 1.25, top = (s.y0 + s.y1) / 2 - (s.lines.length - 1) * lh / 2;
      s.lines.forEach(function (line, i) {
        fits.push([g.appendChild(el("text", { x: s.x0 + 2.5, y: top + i * lh + s.pt * 0.35, class: "opc-sum-text", style: "font-size:" + s.pt + "px" }, line)), s.x1 - s.x0 - 5]);
      });
      svg.appendChild(g);
    });
    // ── items: ghost, arrow, current shape, label with its delta, tag ──
    var barH = L.bar_h, ms = L.ms;
    L.items.forEach(function (p) {
      var fill = laneVar(L.lanes[p.lane].color), st = slug(p.status);
      var g = el("g", { class: "opc-item opc-" + st + (p.milestone ? " op-ms" : " op-act"), "data-status": p.status, "data-lane": p.lane, "data-key": p.key || null, style: L.date_runs ? "--bar-ink:" + laneInk(L.lanes[p.lane].color) : null }); // --bar-ink: a text inside its bar (G19), only with the switch on (G20)
      g.appendChild(el("title", {}, tip(p)));
      if (p.ghost_x0 !== null) {
        if (p.ghost_milestone) g.appendChild(el("polygon", { points: diamondPoints(p.ghost_x0, p.y, (p.ghost_ms || ms) / 2), stroke: fill, class: "opc-ghost opc-ghost-ms" }));
        else g.appendChild(el("rect", { x: p.ghost_x0, y: p.y - barH / 2, width: p.ghost_x1 - p.ghost_x0, height: barH, rx: 1.2, stroke: fill, class: "opc-ghost" }));
      }
      if (p.arrow_x0 !== null) arrow(g, p.arrow_x0, p.arrow_x1, p.arrow_y, L.arrow_head, p.status === "slipped" ? "opc-arrow-slip" : "opc-arrow-pull");
      if (p.x0 !== null) {
        if (p.milestone) g.appendChild(el("polygon", { points: diamondPoints(p.x0, p.y, (p.ms || ms) / 2), fill: fill, class: "op-diamond" }));
        else g.appendChild(el("rect", { x: p.x0, y: p.y - barH / 2, width: p.x1 - p.x0, height: barH, rx: 1.2, fill: fill, class: "op-bar" }));
      }
      if (p.done && p.done_x !== null) doneBadge(g, p.done_x, p.y, p.done_r);
      dates(g, L, fits, p); var t = label(g, L, fits, p, (p.label_anchor === "end" && p.badge) ? p.label_x - p.badge_w - 2 : p.label_x); // the CURRENT bar's two date runs (LODESTAR 2.4), then its name
      if (p.delta) t.appendChild(el("tspan", { class: "opc-delta opc-delta-" + st }, " " + p.delta)); // after the LAST line
      if (p.badge) { // the tag stays on the SHAPE's row, whatever rows the label took
        g.appendChild(el("rect", { x: p.badge_x, y: p.y - L.label_pt * 0.6, width: p.badge_w, height: L.label_pt * 1.2, rx: 1, class: "opc-badge opc-badge-" + st }));
        fits.push([g.appendChild(el("text", { x: p.badge_x + 1.6, y: p.y + L.label_pt * 0.35, class: "opc-badge-text", style: "font-size:" + L.label_pt + "px" }, p.badge)), p.badge_w - 3.2]);
      }
      svg.appendChild(g);
    });
    // ── today: the tool-wide DD marker, plus the one-pager's own dated caption ──
    if (L.today_x !== null && window.SFGantt && SFGantt.dataDateLine) {
      slideMarker(SFGantt.dataDateLine(svg, { x: L.today_x, top: L.year_y0, bottom: L.lanes_y1, iso: L.today_iso }), L.year_y0, L.lanes_y1, L.today_gaps);
      svg.appendChild(el("text", { x: L.today_label_x, y: L.today_label_y, "text-anchor": L.today_label_anchor, class: "op-today" }, L.today_label));
    }
    // ── legend: the encoding first, then one chip per swimlane ──
    L.legend.forEach(function (e) {
      var g = el("g", { class: "op-legend-item opc-legend-" + e.kind }), cy = e.y - 2.5;
      if (e.kind === "activity") g.appendChild(el("rect", { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1, class: "op-legend-bar" }));
      else if (e.kind === "ghost" || e.kind === "removed") g.appendChild(el("rect", { x: e.x, y: cy - 2.5, width: 10, height: 5, rx: 1, class: "opc-legend-ghost" }));
      else if (e.kind === "slip") arrow(g, e.x, e.x + 10, cy, 2.2, "opc-arrow-slip");
      else if (e.kind === "pull") arrow(g, e.x + 10, e.x, cy, 2.2, "opc-arrow-pull");
      else if (e.kind === "new") g.appendChild(el("rect", { x: e.x, y: cy - 3, width: 10, height: 6, rx: 1, class: "opc-badge opc-badge-new" }));
      else if (e.kind === "done") doneBadge(g, e.x + 5, cy, 3);
      else if (e.kind === "today") g.appendChild(el("line", { x1: e.x + 5, y1: cy - 4, x2: e.x + 5, y2: cy + 4, class: "op-legend-today" }));
      else if (e.kind !== "link") g.appendChild(el("rect", { x: e.x, y: cy - 3, width: 10, height: 6, rx: 1, fill: laneVar(e.color), class: "op-legend-lane" })); // "link": onepager_links.js
      // the entry's cell: from its text's start to the next entry's symbol
      fits.push([g.appendChild(el("text", { x: e.x + 13, y: e.y, class: "op-legend-text", style: "font-size:" + L.legend_pt + "px" }, e.label)), e.w - 13]);
      svg.appendChild(g);
    });
    svg.appendChild(el("line", { x1: L.lane_col_x0, y1: L.legend_y0, x2: L.summary_x1, y2: L.legend_y0, class: "op-header-line" }));
    if (window.SFChartFrame && SFChartFrame.axisTitles) {
      SFChartFrame.axisTitles(svg, {
        // B: the SVG's empty strip under the legend (ADR-0540: the lanes reach the legend on
        // every slide now, so a caption at their foot would lie on the bottom row)
        L: L.lane_col_x0 - 4, R: L.x1, T: L.lanes_y0 - 12, B: L.h - 3,
      }, {
        xLabel: "Timeline by month and year (prior as ghost, current solid)", yLabel: "Swimlane",
      });
    }
    host.textContent = "";
    host.appendChild(svg);
    fitAll(fits);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (svg.isConnected) fitAll(fits); });
    // R-57 (A178): a text the page translator rewrites has a new length, so fit it to its cell
    // again (fitting sets attributes only, which this does not observe: it cannot re-trigger)
    if (window.MutationObserver) new MutationObserver(function () { if (svg.isConnected) fitAll(fits); }).observe(svg, { childList: true, subtree: true, characterData: true });
    return svg;
  }

  // ── LODESTAR 2.4 (dates at the bar; the operator's ruling of 2026-12-01): the CURRENT bar's
  // two DATE RUNS (a REMOVED row's, beside its ghost: its prior dates), its start date
  // (`start_*`) and its finish date (`finish_*`), each where the LAYOUT put it — beside the
  // bar, in the label's ink on the label's halo, or inside it at that end, in the bar's
  // contrast ink (flags G9, G19: --bar-ink on the item's group, the view's --lane-N-ink of its
  // hue — sf-themes.css — set ONLY while the layout says the dates are at the bar, `date_runs`,
  // flag G20: switched off, the sheet's 2.2 ink) — on the bar's own row and centred like a label there, each held to the
  // cell the layout reserved for it (`start_w` / `finish_w`). Both helpers sit BELOW the axis
  // caption's call site, whose line two tests pin (test_dd_line_ledger,
  // test_r11_panel_contract): a function declaration is hoisted, so paint() calls them above. ──
  function laneInk(i) { return "var(--lane-" + ((i % 10) + 1) + "-ink)"; }
  function dates(g, L, fits, p) {
    ["start", "finish"].forEach(function (side) {
      var x = p[side + "_x"], inside = !!p[side + "_inside"];
      if (!p[side + "_label"] || x === null || x === undefined) return;
      var t = el("text", { x: x, y: p.y + L.label_pt * 0.35, "text-anchor": p[side + "_anchor"], class: "op-date op-" + side + "-date" + (inside ? " op-date-in" : ""), style: "font-size:" + L.label_pt + "px" + (inside ? "" : ";stroke-width:" + 0.42 * L.label_pt + "px") }, p[side + "_label"]);
      g.appendChild(t);
      fits.push([t, p[side + "_w"]]);
    });
  }

  // LODESTAR 2.5 (stage Pj): a comparison that needs two or more slides arrives as a DECK
  // (#opcPages: every slide's layout; #opcData is slide 1) and is shown a slide at a time — the
  // pager, the keys and the print's one marked sheet per slide are onepager_links.js's (its
  // section 4), which this page hands its painter. One slide: the screen is what it was.
  function boot() {
    var D = window.SFOnePagerLinks;
    var was = D ? D.arrival() : 0; // the slide kept across ONE form post: read and removed FIRST, on every arrival
    var host = document.getElementById("opcHost"), data = document.getElementById("opcData");
    if (!host || !data) return;
    var L;
    try { L = JSON.parse(data.textContent || "null"); } catch (e) { L = null; }
    if (!L) return;
    function show(where, one) {
      tip.label = one.status_label; // the status column the lists used (ADR-0539), for the tooltip
      var svg = paint(where, one);
      // the operator's logic links (ADR-0539): shafts under the items, heads over them (ADR-0543)
      if (D) D.paint(svg, one);
      return svg;
    }
    if (!D) { show(host, L); return; }
    var P = D.pages("opcPages"), at = P ? Math.min(was, P.length - 1) : 0;
    show(host, P ? P[at] : L);
    D.wire(host, "opc"); // ONCE: a page change re-marks the picks (D.mark), it never wires again
    D.deck({ host: host, prefix: "opc", pages: P, first: L, at: at, show: show });
  }
  // ── intake: two slots, each the home.js idiom (a dropped workbook is handed to the SAME form the
  // picker submits, so there is one upload path per slot and it works without fetch) ──
  function intake() {
    var hint = document.getElementById("opcHint");
    var slots = ["Prior", "Current"].map(function (k) {
      return {
        form: document.getElementById("opcForm" + k), input: document.getElementById("opcFile" + k),
        pick: document.getElementById("opcPick" + k), dz: document.getElementById("opcDrop" + k),
      };
    }).filter(function (s) { return s.form && s.input && s.dz; });
    if (!slots.length) return;
    function submit(s, files) {
      if (!files || !files.length) return;
      try {
        var dt = new DataTransfer();
        dt.items.add(files[0]);
        s.input.files = dt.files;
      } catch (e) { return; }
      s.dz.classList.add("busy");
      s.form.submit();
    }
    slots.forEach(function (s) {
      if (s.pick) s.pick.addEventListener("click", function () { s.input.click(); });
      s.input.addEventListener("change", function () { if (s.input.files && s.input.files.length) { s.dz.classList.add("busy"); s.form.submit(); } });
      ["dragover", "dragenter"].forEach(function (e) {
        s.dz.addEventListener(e, function (ev) { ev.preventDefault(); ev.stopPropagation(); s.dz.classList.add("over"); });
      });
      s.dz.addEventListener("dragleave", function () { s.dz.classList.remove("over"); });
      s.dz.addEventListener("drop", function (ev) {
        ev.preventDefault();
        ev.stopPropagation();
        s.dz.classList.remove("over");
        if (hint) hint.hidden = true;
        submit(s, ev.dataTransfer && ev.dataTransfer.files);
      }, false);
    });
    // a drop anywhere else is refused, not guessed into a slot
    window.addEventListener("dragover", function (ev) { ev.preventDefault(); }, false);
    window.addEventListener("drop", function (ev) {
      ev.preventDefault();
      slots.forEach(function (s) { s.dz.classList.remove("over"); });
      if (hint) {
        hint.textContent = "Drop the workbook onto the PRIOR or the CURRENT slot — the page never guesses which list is which.";
        hint.hidden = false;
      }
    }, false);
  }

  window.SFOnePagerCompare = { paint: paint };
  function init() { boot(); intake(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
