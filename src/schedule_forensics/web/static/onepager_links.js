// onepager_links.js — the operator's LOGIC LINKS on both One-Pager slides (ADR-0539).
//
// Three jobs, shared by onepager.js and onepager_compare.js:
//  1. PAINT the links the server routed (reports/onepager_links.py) in the Console z-order
//     (ADR-0543): lanes and grid → every link's SHAFT → the items (bars, diamonds, ghosts, tags
//     and their haloed labels) → every link's ARROWHEAD and type tag → the red data-date line →
//     the legend → the pick rings. A shaft runs UNDER whatever bar or name it passes, so the
//     item stays readable and no route is ever "flagged"; the head and its tag sit over the
//     items. Geometry is never computed here, only painted, exactly as the .pptx export paints
//     the same points in the same order (reports/pptx.py _link_shafts / _link_heads).
//  2. PICK two items by clicking them: the first click fills the page's "From" select, the second
//     its "To" select, and both are ringed and tagged FROM / TO on the slide. The selects ARE the
//     form — they work with no script at all, and they are the keyboard path — so this only saves
//     hunting through two long lists. Nothing is posted from here: the operator presses "Add
//     logic link".
//
//  3. THE DECK (LODESTAR 2.5, stage Pj): a list that needs more than one slide is shown a slide
//     at a time — the pager under the chart frame, the arrow keys — and a page that draws a
//     slide prints one marked landscape sheet per slide, one slide included (section 4 below).
//     A page that draws no slide (no list loaded, or a date window that holds nothing) builds
//     no sheet and prints whole, as it did before stage Pj. It lives in this file because both
//     pages load it and the set of static files is pinned: the two page scripts paint, this
//     file pages and prints.
//
// Strict CSP (script-src 'self'): no inline handlers; everything is attached here.
(function () {
  "use strict";
  var SVG = "http://www.w3.org/2000/svg";
  function el(tag, attrs, text) {
    var n = document.createElementNS(SVG, tag);
    for (var k in attrs) if (attrs[k] !== null && attrs[k] !== undefined) n.setAttribute(k, attrs[k]);
    if (text !== null && text !== undefined) n.textContent = text;
    return n;
  }
  function points(a) {
    return a.map(function (p) { return p[0] + "," + p[1]; }).join(" ");
  }

  // ── 1. paint ──
  function paint(svg, L) {
    var links = L.links || [];
    var shafts = el("g", { class: "op-links-layer" }), heads = el("g", { class: "op-link-heads" });
    links.forEach(function (ln) {
      var name = ln.pred_name + " → " + ln.succ_name + " (" + ln.kind + ")";
      var g = el("g", { class: "op-link", "data-pred": ln.pred, "data-succ": ln.succ, "data-kind": ln.kind });
      g.appendChild(el("title", {}, name));
      g.appendChild(el("polyline", { points: points(ln.shaft), class: "op-link-line" }));
      shafts.appendChild(g);
      var h = el("g", { class: "op-link-arrow", "data-pred": ln.pred, "data-succ": ln.succ, "data-kind": ln.kind });
      h.appendChild(el("title", {}, name));
      h.appendChild(el("polygon", { points: points(ln.head), class: "op-link-head" }));
      if (ln.tag) { // haloed like the labels: a stroke in the slide's ground, 0.42 x its size
        h.appendChild(el("text", {
          x: ln.tag_x, y: ln.tag_y, "text-anchor": ln.tag_anchor, class: "op-link-tag",
          style: "font-size:" + ln.tag_pt + "px;stroke-width:" + 0.42 * ln.tag_pt + "px",
        }, ln.tag));
      }
      heads.appendChild(h);
    });
    // the shafts go UNDER the first item, the heads OVER the last one (and so under the
    // data-date line, which the painters draw right after the items)
    var items = svg.querySelectorAll(".op-item, .opc-item");
    if (items.length) {
      svg.insertBefore(shafts, items[0]);
      svg.insertBefore(heads, items[items.length - 1].nextSibling);
    } else {
      svg.appendChild(shafts);
      svg.appendChild(heads);
    }
    // the legend's "Logic link" symbol: its label is painted by the page's own legend loop
    (L.legend || []).forEach(function (e) {
      if (e.kind !== "link") return;
      var cy = e.y - 2.5, g = el("g", { class: "op-legend-link" });
      g.appendChild(el("line", { x1: e.x, y1: cy, x2: e.x + 7.4, y2: cy, class: "op-link-line" }));
      g.appendChild(el("polygon", {
        points: (e.x + 10) + "," + cy + " " + (e.x + 7.4) + "," + (cy - 1.3) + " " + (e.x + 7.4) + "," + (cy + 1.3),
        class: "op-link-head",
      }));
      svg.appendChild(g);
    });
    return shafts;
  }

  // ── 2. pick two items ──
  // ONE delegated listener on the slide's HOST (#opHost / #opcHost): it survives ⛶ ENLARGE and a
  // repaint, which replaces the SVG. The pick is shown by SHAPE and TEXT, never colour alone: a
  // dashed ring tagged FROM, a solid ring tagged TO (in two themes the focus and accent hues equal
  // the warning hue). The rings are an overlay, hidden in print. Clicking the From item again
  // un-picks it; a click after a full pair starts a new one.
  function ring(svg, g, tag) {
    var shape = g.querySelector(".op-bar, .op-diamond");
    if (!shape || !shape.getBBox) return;
    var b = shape.getBBox(), pad = 1.6, layer = svg.querySelector("g.op-pick");
    if (!layer) { layer = el("g", { class: "op-pick" }); svg.appendChild(layer); }
    layer.appendChild(el("rect", {
      x: b.x - pad, y: b.y - pad, width: b.width + 2 * pad, height: b.height + 2 * pad, rx: 1.5,
      class: "op-pick-ring op-pick-" + tag.toLowerCase(),
    }));
    layer.appendChild(el("text", { x: b.x - pad, y: b.y - pad - 1, class: "op-pick-tag" }, tag));
  }
  var marks = []; // [host, its mark()] — one per wired host (SFOnePagerLinks.mark)
  function wire(host, prefix) {
    var from = document.getElementById(prefix + "LinkFrom"),
      to = document.getElementById(prefix + "LinkTo"),
      hint = document.getElementById(prefix + "LinkHint");
    if (!host || !from || !to) return;
    function svg() { return host.querySelector("svg"); }
    function label(sel) {
      var o = sel.options[sel.selectedIndex];
      return o && o.value ? o.getAttribute("title") || o.textContent : "";
    }
    function has(sel, value) {
      for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value === value) return true;
      return false;
    }
    function mark() {
      var s = svg();
      if (!s) return;
      s.classList.add("op-pickable");
      var old = s.querySelector("g.op-pick");
      if (old) old.parentNode.removeChild(old);
      Array.prototype.forEach.call(s.querySelectorAll("[data-key]"), function (g) {
        var k = g.getAttribute("data-key");
        if (k && k === from.value) ring(s, g, "FROM");
        if (k && k === to.value) ring(s, g, "TO");
      });
      if (!hint) return;
      if (from.value && to.value) hint.textContent = "From " + label(from) + " to " + label(to) + " — choose the type and press Add logic link.";
      else if (from.value) hint.textContent = "From " + label(from) + " — now pick the successor.";
      else hint.textContent = "";
    }
    host.addEventListener("click", function (ev) {
      var g = ev.target && ev.target.closest ? ev.target.closest("[data-key]") : null;
      var key = g && g.getAttribute("data-key");
      if (!key || !has(from, key)) return; // not an item a link may join (e.g. REMOVED)
      if (key === from.value && !to.value) {
        from.value = "";
      } else if (!from.value || to.value) {
        from.value = key;
        to.value = "";
      } else {
        to.value = key;
      }
      mark();
    });
    from.addEventListener("change", mark);
    to.addEventListener("change", mark);
    marks.push([host, mark]);
    mark();
  }
  // Ring the picks again on the slide `host` shows NOW: a page change repaints the host, and a
  // second wire() would add a second click listener (two listeners undo each other's pick).
  function markAgain(host) {
    marks.forEach(function (m) { if (m[0] === host) m[1](); });
  }

  // ── 3. land clear of a sticky header ──
  // An add / remove lands on #opLinks / #opcLinks, where its result renders. The stylesheet's
  // scroll-margin clears no header; daylight's page header is a STICKY top bar whose height
  // follows its wrapping nav (224-458 px measured), so the block — result and all — landed under
  // it (review UIP-1). On landing, measure a sticky / fixed header spanning the top of the page
  // (never the dark views' left rail) and land the block just below it.
  function land() {
    var id = (location.hash || "").slice(1);
    if (id !== "opLinks" && id !== "opcLinks") return;
    var block = document.getElementById(id), head = document.querySelector("header");
    if (!block || !head) return;
    var pos = getComputedStyle(head).position, r = head.getBoundingClientRect();
    if ((pos !== "sticky" && pos !== "fixed") || r.width < window.innerWidth / 2) return;
    block.style.scrollMarginTop = Math.ceil(r.height) + 12 + "px";
    block.scrollIntoView({ block: "start" });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", land);
  else land();

  // ── 4. the deck: one slide at a time on the page, one marked sheet per slide on paper ──
  // (LODESTAR 2.5, stage Pj; A178's R-33, R-36, R-44, R-45, R-49, R-52.) The server lays the
  // deck out (#opPages / #opcPages: every slide's layout, only when a list needs two or more);
  // nothing here counts or lays out the list — K is the blob's own pages.length — and the
  // words this section writes are four: the count "Slide k of K", the two buttons'
  // "Previous slide" and "Next slide", and the pager's group label "Slides".
  //
  // THE SLIDE SHOWN ACROSS ONE FORM POST. The controls that change what the slide draws — the
  // title, the dates, the data date, the logic links, an upload, Clear and (Compare) Swap — are
  // form posts followed by a reload, so the slide shown would fall back to slide 1 under the
  // operator's hand. (The chart frame's buttons, the panels' DATA / EXCEL / ENLARGE and the
  // pager post nothing and do not reload; the panel's Reset reloads the page with no post.) On the
  // submit of the page's own title / dates / data-date / links forms the slide's INDEX — one
  // integer, nothing of the list — is put in sessionStorage; the next arrival reads it and
  // removes it, whatever it then draws. Any other arrival (a reload, Clear, an upload) shows
  // slide 1.
  var AT = "sf-onepager-at:"; // + the page's path
  var KEEP = /^\/(title|window|today|links)$/;
  function arrival() {
    var at = 0;
    try {
      var key = AT + location.pathname, v = sessionStorage.getItem(key);
      sessionStorage.removeItem(key);
      if (v !== null && /^\d+$/.test(v)) at = parseInt(v, 10);
    } catch (e) { /* no storage: slide 1 */ }
    return at;
  }
  // every slide of a deck of two or more, or null (one slide, no blob, or a blob that is not one)
  function pages(id) {
    var blob = document.getElementById(id), deck = null;
    if (!blob) return null;
    try { deck = JSON.parse(blob.textContent || "null"); } catch (e) { deck = null; }
    return deck && Array.isArray(deck.pages) && deck.pages.length > 1 ? deck.pages : null;
  }
  // o: { host, prefix ("op" | "opc"), pages (pages()'s answer), first (the one slide's layout),
  //      at (the slide already painted, 0-based), show(host, layout) — the page's own painter }
  function deck(o) {
    var host = o.host, prefix = o.prefix, P = o.pages, at = P ? o.at : 0;
    function make(tag, cls) { var n = document.createElement(tag); if (cls) n.className = cls; return n; }

    // ── print (every K, one slide included): the page leaves the print and each slide gets a
    // landscape sheet of its own — the marking strip, the slide, the exports' source line, the
    // marking strip. The strips copy the page's own banners (class and text: the session's
    // marking, never a literal here); the line is the host's data-source as the server wrote it,
    // and a host without one prints no line. Strips, line and count are shielded from the page
    // translator as the page's banners are; a sheet's slide is shielded exactly as the screen's.
    // The sheets are built for the print and removed after it; built twice, they print once.
    function noSheets() {
      var old = document.getElementById(prefix + "PrintPages");
      if (old) old.parentNode.removeChild(old);
      document.body.classList.remove("op-paged");
    }
    function strip(banner) {
      var bar = make("div", banner.className + " op-print-mark");
      bar.setAttribute("data-no-i18n", "");
      bar.textContent = banner.textContent;
      return bar;
    }
    function sheets() {
      noSheets();
      var all = make("div", "op-print-pages");
      all.id = prefix + "PrintPages";
      document.body.appendChild(all); // off-screen but laid out: a painter measures its texts
      var top = document.querySelector(".cui-banner:not(.bottom)"),
        bottom = document.querySelector(".cui-banner.bottom") || top,
        source = host.getAttribute("data-source") || "";
      (P || [o.first]).forEach(function (L) {
        var sheet = make("div", "op-print-page"), slide = make("div", "op-print-host");
        if (host.hasAttribute("data-no-i18n")) slide.setAttribute("data-no-i18n", "");
        if (top) sheet.appendChild(strip(top));
        sheet.appendChild(slide);
        if (source) {
          var line = make("div", "op-print-source");
          line.setAttribute("data-no-i18n", "");
          line.textContent = source;
          sheet.appendChild(line);
        }
        if (bottom) sheet.appendChild(strip(bottom));
        all.appendChild(sheet);
        o.show(slide, L);
      });
      document.body.classList.add("op-paged");
    }
    window.addEventListener("beforeprint", sheets);
    window.addEventListener("afterprint", noSheets);
    if (!P) return;

    // ── the pager, right after the chart frame (in full screen it is covered: the keys page) ──
    var bar = make("div", "op-pager"), of = make("span", "op-pager-of");
    function go(to) {
      var n = Math.max(0, Math.min(P.length - 1, to));
      if (n === at) return false;
      at = n;
      o.show(host, P[at]);
      markAgain(host);
      say();
      return true;
    }
    function button(id, label, glyph, step) {
      var b = make("button", "op-pager-btn");
      b.type = "button"; b.id = prefix + id; b.title = label;
      b.setAttribute("aria-label", label);
      b.textContent = glyph;
      b.addEventListener("click", function () { go(at + step); });
      return b;
    }
    var prev = button("PagePrev", "Previous slide", "‹", -1),
      next = button("PageNext", "Next slide", "›", 1);
    function say() {
      var held = document.activeElement;
      of.textContent = "Slide " + (at + 1) + " of " + P.length;
      prev.disabled = at === 0;
      next.disabled = at === P.length - 1;
      // a button switched off under the focus would swallow the keys: hand the focus on
      if (held === prev && prev.disabled) next.focus();
      else if (held === next && next.disabled) prev.focus();
    }
    bar.id = prefix + "Pager";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "Slides");
    bar.setAttribute("data-noprint", "1");
    of.id = prefix + "PageOf";
    of.setAttribute("aria-live", "polite");
    of.setAttribute("data-no-i18n", "");
    bar.appendChild(prev); bar.appendChild(of); bar.appendChild(next);
    var frame = host.closest(".cf-frame") || host;
    frame.parentNode.insertBefore(bar, frame.nextSibling);
    say();
    // the server's "this page draws slide 1 of K" notice is true only without a pager
    var note = document.getElementById(prefix + "DeckNote");
    if (note) note.parentNode.removeChild(note);

    // ── keys: ← / → walk the deck unless the focus is in a field, a modifier is held, or the
    // slide stands wider than its frame — zoomed, say (there the arrows pan it, as they always
    // have; a rounded pixel is not "wider");
    // PageUp / PageDown only with the focus in the chart frame or the pager, or in full
    // screen — anywhere else they scroll the page. A key is taken only when it changes the slide.
    document.addEventListener("keydown", function (ev) {
      if (ev.defaultPrevented || ev.ctrlKey || ev.metaKey || ev.altKey || ev.shiftKey) return;
      var t = ev.target && ev.target.closest ? ev.target : null, step = 0;
      if (t && t.closest("input, select, textarea, [contenteditable]")) return;
      var box = host.closest(".cf-frame"), scroll = host.closest(".cf-scroll");
      if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") {
        if (scroll && scroll.scrollWidth > scroll.clientWidth + 1) return;
        step = ev.key === "ArrowRight" ? 1 : -1;
      } else if (ev.key === "PageDown" || ev.key === "PageUp") {
        var full = !!box && (box.classList.contains("cf-max") ||
          (document.fullscreenElement || document.webkitFullscreenElement || null) === box);
        if (full || (t && (bar.contains(t) || (box && box.contains(t))))) step = ev.key === "PageDown" ? 1 : -1;
      }
      if (step && go(at + step)) ev.preventDefault();
    });

    // ── the slide shown survives ONE post of the page's own forms (see AT above) ──
    document.addEventListener("submit", function (ev) {
      var action = ev.target && ev.target.getAttribute ? ev.target.getAttribute("action") || "" : "";
      var path = location.pathname;
      if (action.indexOf(path + "/") !== 0 || !KEEP.test(action.slice(path.length))) return;
      try { sessionStorage.setItem(AT + path, String(at)); } catch (e) { /* no storage: the next page shows slide 1 */ }
    });
  }

  window.SFOnePagerLinks = { paint: paint, wire: wire, mark: markAgain, arrival: arrival, pages: pages, deck: deck };
})();
