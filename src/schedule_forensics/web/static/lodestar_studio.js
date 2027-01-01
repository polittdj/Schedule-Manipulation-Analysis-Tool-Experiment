// lodestar_studio.js — LODESTAR 2.0's studio controller (ADR-0543, the "Console" design handoff).
//
// The studio page is server-rendered and works with scripting off: every control is a plain form
// that posts to a v1 route and redirects. This script turns those same forms into live calls —
// it intercepts each submit, posts its fields as JSON to /api/<action> (an upload: the file, with
// Accept: application/json), and repaints from the answer: the server's state for the page,
// carrying the MAIN and RAIL regions as HTML (one renderer, in Python) and the slide's layout as
// data, which lodestar_slide.js paints. Nothing here decides a rule, a sentence or a coordinate.
//
// What lives only here is the interaction the design adds on top: picking two items on the slide
// (and dragging one onto the other), the data-date scrubber (fed by /api/preview while dragged),
// undo / redo on the keyboard, the ⌘K command palette, the full-screen slide, the guided tour,
// the Show-me demos (each run on /api/preview — a demo never changes the session or its log),
// the toasts, the client-side page tabs, and Print. A list that needs more than one slide
// (LODESTAR 2.5, stage P) is shown ONE SLIDE AT A TIME: the state's ``pages`` hold every slide's
// layout, the pager and the arrow keys walk them, and Print gives each slide a sheet of its own.
//
// Strict CSP (script-src 'self'): no inline script, no inline handlers — every listener is
// attached here, most of them delegated on the document so they survive a region swap.
(function () {
  "use strict";
  var D = document;
  function $(id) { return D.getElementById(id); }
  function readJson(id) {
    var n = $(id);
    if (!n) return null;
    try { return JSON.parse(n.textContent || "null"); } catch (e) { return null; }
  }
  var CFG = readJson("lsConfig"), S = readJson("lsState");
  if (!CFG || !S) return;

  var view = {
    page: S.page, slide: null, full: null,
    pick: { from: "", to: "", kind: "FS" }, hover: "", drag: null,
    dataOpen: false, historyOpen: false, tour: null, demo: null, timers: [], pane: null,
    scrubbing: false, previewSeq: 0, autoTourDone: false, busy: false, pendingToday: null,
    queue: [], sent: {}, moving: {}, at: 0, scaleSent: null,
  };
  try { view.autoTourDone = sessionStorage.getItem("lodestar-tour-seen") === "1"; } catch (e) { /* none */ }
  // todayKeyed: a key was pressed in the data-date box since it took focus (item 6, below);
  // deferred: a region's latest swap, held while the analyst types in the box inside it
  var todayKeyed = false, deferred = {};

  // ── talking to the server ──────────────────────────────────────────────────────────────────
  function post(url, body) {
    return fetch(url, {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body || {}),
    }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, data: j }; }); });
  }
  function act(action, fields) {
    if (view.busy && action !== "preview") return Promise.resolve(null);
    view.busy = true;
    var body = Object.assign({ page: view.page }, fields || {});
    if (action === "timescale") {
      // what the box's lists said when they were sent (the palette's way back sends none of them)
      var was = scaleOf(D);
      view.scaleSent = "row1" in body ? [body.row1, body.row2, body.row3, body.years].join() : was ? was.now.join() : "";
    }
    var m = moves(action, body.page);
    hold(m);
    return post(CFG.api + action, body).then(function (res) {
      view.busy = false;
      letGo(m);
      if (!res.ok) { view.scaleSent = null; toast(res.data && res.data.error ? res.data.error : "Marco refused that.", "warn"); flushQueue(); flushPendingToday(); return null; }
      if (action === "example" || action === "clear" || action === "swap") view.at = 0;
      apply(res.data);
      view.scaleSent = null;
      flushQueue();
      flushPendingToday();
      return res.data;
    }, function () { view.busy = false; view.scaleSent = null; letGo(m); toast(CFG.gone, "fail"); flushQueue(); flushPendingToday(); return null; });
  }
  // A FORM submitted while another call is in flight is never dropped: its LATEST submission
  // waits — one place per form, keyed by the form's id, in the order the forms were first
  // submitted — and is sent when the answer lands. A form with no id is not queued (as before).
  var SLOT_NAME = { list: "the Timeline's schedule", prior: "PRIOR", current: "CURRENT" };
  function slotsOf(seg, fields) {
    if (seg === "mapping") {
      if (fields.page !== "compare") return ["list"];
      return fields.slot === "prior" || fields.slot === "current" ? [fields.slot] : [];
    }
    return seg === "target" || seg === "slack" ? ["prior", "current"] : [];
  }
  function enqueue(id, seg, fields) {
    for (var i = 0; i < view.queue.length; i++) {
      if (view.queue[i].id === id) { view.queue[i].seg = seg; view.queue[i].fields = fields; return; }
    }
    view.queue.push({ id: id, seg: seg, fields: fields, page: fields.page, slots: slotsOf(seg, fields) });
  }
  function notSent(gone, why) {
    // LAW 1: the action and the slot — never a field, a task or a value
    if (!gone.length) return;
    var names = [];
    gone.forEach(function (e) { e.slots.forEach(function (x) { var n = SLOT_NAME[x]; if (n && names.indexOf(n) < 0) names.push(n); }); });
    var who = names.length ? names.join(" and ") : "this page";
    toast((gone.length === 1 ? "The choice waiting for " + who + " was" : gone.length + " choices waiting for " + who + " were") + " not sent: " + why + ".", "warn");
  }
  function dropQueued(slots, why) {
    var gone = [];
    view.queue = view.queue.filter(function (e) {
      var hit = e.slots.some(function (x) { return slots.indexOf(x) >= 0; });
      if (hit) gone.push(e);
      return !hit;
    });
    notSent(gone, why);
  }
  // A call that replaces or moves a slot's schedule (an undo, a redo, a clear, the example, a
  // swap, an upload) holds that slot from the moment it is SENT until its answer lands: a choice
  // still waiting for the slot is dropped then, and a choice made on its card meanwhile is not
  // sent at all — it would change a schedule other than the one it was made on. One toast each.
  function moves(action, page) {
    var pageSlots = page === "compare" ? ["prior", "current"] : ["list"];
    if (action === "undo" || action === "redo") return { slots: ["list", "prior", "current"], why: (action === "undo" ? "Undo" : "Redo") + " was sent first" };
    if (action === "clear") return { slots: pageSlots, why: "the slot was cleared" };
    if (action === "example") return { slots: pageSlots, why: "the example was loaded first" };
    if (action === "swap") return { slots: ["prior", "current"], why: "the two slots were swapped first" };
    if (action === "parts") return { slots: ["list"], why: "a schedule was removed from the Timeline first" };
    return null;
  }
  function hold(m) {
    if (!m) return;
    dropQueued(m.slots, m.why);
    m.slots.forEach(function (x) { var h = view.moving[x] || (view.moving[x] = { n: 0, why: "" }); h.n += 1; h.why = m.why; });
  }
  function letGo(m) {
    if (!m) return;
    m.slots.forEach(function (x) { var h = view.moving[x]; if (h && (h.n -= 1) <= 0) delete view.moving[x]; });
  }
  function movingWhy(slots) {
    for (var i = 0; i < slots.length; i++) if (view.moving[slots[i]]) return view.moving[slots[i]].why;
    return "";
  }
  function flushQueue() {
    setTimeout(function () {
      if (view.busy || !view.queue.length) return;
      var e = view.queue.shift();
      if (e.page !== view.page) { notSent([e], "the page was left"); flushQueue(); return; }
      run(e.seg, e.fields);
    }, 0);
  }
  function run(seg, fields) {
    return act(seg, fields).then(function (st) { if (seg === "example" || seg === "mapping") maybeAutoTour(st); return st; });
  }
  // a data date set while another request is in flight is never dropped: the LATEST one waits
  // and is sent the moment the server answers (an arrow key held on the scrubber, a quick drag)
  function commitToday(iso) {
    if (view.busy) { view.pendingToday = iso; return; }
    act("today", { today: iso, action: "apply" });
  }
  function flushPendingToday() {
    var next = view.pendingToday;
    if (!next) return;
    view.pendingToday = null;
    setTimeout(function () { commitToday(next); }, 0);
  }
  function upload(form, file) {
    var fd = new FormData(form);
    if (file) fd.set("file", file, file.name);
    // a choice waiting for this slot would land on the file that replaces its schedule: dropped
    var to = form.getAttribute("action") || "", slot = to === "/onepager/upload" ? "list" : "";
    if (to === "/onepager-compare/upload") { var sv = fd.get("slot"); slot = sv === "prior" || sv === "current" ? sv : ""; }
    var m = slot ? { slots: [slot], why: "a file was loaded into its slot" } : null;
    hold(m);
    form.classList.add("is-busy");
    return fetch(form.getAttribute("action"), {
      method: "POST", credentials: "same-origin", headers: { Accept: "application/json" }, body: fd,
    }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, data: j }; }); })
      .then(function (res) {
        form.classList.remove("is-busy");
        letGo(m);
        if (!res.ok) { toast(res.data && res.data.error ? res.data.error : "The file was not loaded.", "warn"); return; }
        var moved = res.data && res.data.page && res.data.page !== view.page;
        view.at = 0;
        apply(res.data);
        if (moved) { stopDemo(); try { history.pushState({ page: res.data.page }, "", res.data.path); } catch (e) { /* file: */ } }
        maybeAutoTour(res.data);
      }, function () { form.classList.remove("is-busy"); letGo(m); toast("The upload did not reach Marco.", "fail"); });
  }
  function loadPage(page, push) {
    return fetch(CFG.api + "state?page=" + encodeURIComponent(page), { credentials: "same-origin", headers: { Accept: "application/json" } })
      .then(function (r) { return r.json(); })
      .then(function (st) {
        stopDemo();
        view.pick = { from: "", to: "", kind: view.pick.kind };
        view.at = 0;
        apply(st);
        if (push) try { history.pushState({ page: page }, "", st.path); } catch (e) { /* file: */ }
      });
  }

  // ── applying a state: swap the regions, repaint the slide, refresh the frame ───────────────
  // A swap keeps what the analyst left, by element id: the open / closed state of every
  // details[data-ls-keep]; the typed, unsent value of every input[data-ls-keep] whose server value
  // did not change; and the keyboard — on the same id, else on the first id that stands of the
  // ones the focused control named in data-ls-focus-next (read BEFORE the swap), else unchanged.
  function each(host, sel, fn) { Array.prototype.forEach.call(host.querySelectorAll(sel), fn); }
  function swap(id, html) {
    var host = $(id);
    if (!host || typeof html !== "string") return;
    var active = D.activeElement, inside = !!active && host.contains(active);
    // the data-date box being TYPED into is never rebuilt under the analyst (item 6: a new box
    // takes the caret back to its month): the region's latest swap waits until the keyboard
    // leaves the box (flushDeferred)
    if (inside && active.id === "lsToday" && todayKeyed) { deferred[id] = html; return; }
    delete deferred[id];
    var keep = inside && active.id ? active.id : "";
    var next = inside && active.getAttribute ? (active.getAttribute("data-ls-focus-next") || "").split(" ") : [];
    var opened = {}, typed = {};
    each(host, "details[data-ls-keep][id]", function (d) { opened[d.id] = d.open; });
    each(host, "input[data-ls-keep][id]", function (i) { typed[i.id] = { value: i.value, server: i.defaultValue }; });
    var scroll = host.scrollTop, scale = scaleOf(host);
    host.innerHTML = html;
    keepScale(host, scale);
    each(host, "details[data-ls-keep][id]", function (d) { if (Object.prototype.hasOwnProperty.call(opened, d.id)) d.open = opened[d.id]; });
    each(host, "input[data-ls-keep][id]", function (i) {
      var t = Object.prototype.hasOwnProperty.call(typed, i.id) ? typed[i.id] : null;
      if (t && i.defaultValue === t.server && t.value !== t.server && t.value !== view.sent[i.id]) i.value = t.value;
    });
    host.scrollTop = scroll;
    if (id === "lsBar") keepPane(); // the open pane shows again BEFORE the keyboard goes back into it
    var to = keep && $(keep) ? $(keep) : null;
    for (var n = 0; !to && n < next.length; n++) to = next[n] ? $(next[n]) : null;
    if (to && to.focus) try { to.focus({ preventScroll: true }); } catch (e) { to.focus(); }
  }
  // The Timescale box: its lists are sent by Apply alone (R-A195-32), and each carries what the
  // slide holds (data-ls-held). Choices that differ from that wait: a swap for ANY other reason
  // puts them back; the answer to Apply, or to the way back, shows the server's own lists (the
  // rows as they stand, or a refused choice as it was set), but for a list changed after sending.
  function scaleOf(host) {
    var f = host.querySelector("#lsTimescale"), got = { now: [], held: [], url: "" };
    if (!f) return null;
    got.url = f.getAttribute("action");
    each(f, "select[data-ls-held]", function (s) { got.now.push(s.value); got.held.push(s.getAttribute("data-ls-held")); });
    return got;
  }
  function keepScale(host, was) {
    var now = scaleOf(host);
    if (!now) return;
    if (was && was.url === now.url && was.now.join() !== was.held.join() && was.now.join() !== view.scaleSent)
      each(host, "select[data-ls-held]", function (s, i) { s.value = was.now[i]; });
    markScale();
  }
  // ...and what the box says follows its lists: that they are not applied, and nothing about a row
  // (its sentence, "This is the usual timeline.") that is on the slide but no longer in its list
  function markScale() {
    var got = scaleOf(D), waiting = !!got && got.now.join() !== got.held.join();
    if (!got) return;
    if ($("lsTimescaleUnsent")) $("lsTimescaleUnsent").hidden = !waiting;
    if ($("lsTimescaleUsual")) $("lsTimescaleUsual").hidden = waiting;
    each($("lsTimescale"), "select[data-ls-held]", function (s) {
      var note = $(s.id + "Note"), off = s.value !== s.getAttribute("data-ls-held");
      if (!note) return;
      note.hidden = off;
      if (off) s.removeAttribute("aria-describedby"); else s.setAttribute("aria-describedby", note.id);
    });
  }
  function isHeld(t) { return !!t && !!t.hasAttribute && t.hasAttribute("data-ls-held"); }
  ["input", "change"].forEach(function (kind) {
    D.addEventListener(kind, function (ev) { if (isHeld(ev.target)) markScale(); });
  });
  // Enter in one of them applies, as the browser lets it in a date of the Date window
  D.addEventListener("keydown", function (ev) {
    if (ev.key !== "Enter" || !isHeld(ev.target)) return;
    ev.preventDefault();
    ev.target.form.requestSubmit($("lsTimescaleApply"));
  });
  function flushDeferred() {
    Object.keys(deferred).forEach(function (id) { var html = deferred[id]; delete deferred[id]; swap(id, html); });
  }
  function apply(st) {
    if (!st) return;
    if (st.page !== view.page) view.at = 0;
    S = st;
    view.page = st.page;
    if (st.regions) {
      // the menu bar and its panes (LODESTAR 2.8, item 12) are a region too: every menu closes,
      // and a pane that was open stays open on the new HTML
      var had = D.activeElement, hadId = had && had.id ? had.id : "";
      var hadIn = !!had && ["lsBar", "lsMain", "lsRail"].some(function (r) { return $(r) && $(r).contains(had); });
      if (typeof st.regions.bar === "string") swap("lsBar", st.regions.bar);
      swap("lsMain", st.regions.main); swap("lsRail", st.regions.rail);
      if (hadIn) landFocus(hadId);
    }
    D.body.setAttribute("data-page", st.page);
    D.title = (CFG.pages[st.page] ? CFG.pages[st.page].label : "Timeline") + " — " + CFG.tab;
    frame(st);
    restoreRail();
    paintSlide(st.reveal);
    if (st.toast) toast(st.toast.text, st.toast.status);
    // the inline banner is the page's one-shot message; the toast says the same — keep one
    if (st.toast && st.banner && st.toast.text === st.banner.text) { var b = $("lsBanner"); if (b) b.parentNode.removeChild(b); }
    if (view.tour) placeTour();
  }
  function frame(st) {
    // the page tabs
    Array.prototype.forEach.call(D.querySelectorAll("[data-ls-tab]"), function (a) {
      var on = a.getAttribute("data-ls-tab") === st.page;
      a.classList.toggle("aismat-tab--active", on);
      if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    Array.prototype.forEach.call(D.querySelectorAll("[data-ls-next]"), function (i) { i.value = st.path; });
    // undo / redo
    var u = $("lsUndo"), r = $("lsRedo");
    if (u) { u.disabled = !st.canUndo; u.title = st.canUndo ? "Undo — " + st.undoLabel : "Nothing to undo"; u.setAttribute("aria-label", u.title); }
    if (r) { r.disabled = !st.canRedo; r.title = st.canRedo ? "Redo — " + st.redoLabel : "Nothing to redo"; r.setAttribute("aria-label", r.title); }
    // the marking: both bars, the print bars, the switch
    var m = st.marking;
    Array.prototype.forEach.call(D.querySelectorAll("[data-ls-mark]"), function (bar) {
      bar.textContent = m.text;
      bar.style.background = m.bg;
      bar.style.color = m.fg;
    });
    var mb = $("lsMarking");
    if (mb) { var sp = mb.querySelector("span"); if (sp) sp.textContent = m.flipLabel; }
    Array.prototype.forEach.call(D.querySelectorAll("[data-ls-flip]"), function (i) { i.value = m.flip; });
    // the change history (the header's history button)
    var hp = $("lsHistory");
    if (hp) hp.hidden = !view.historyOpen;
    var hb = D.querySelector("[data-ls-history]");
    if (hb) { hb.classList.toggle("aismat-iconbtn--active", view.historyOpen); hb.setAttribute("aria-pressed", view.historyOpen ? "true" : "false"); }
  }
  function restoreRail() {
    // the DATA drawer and the link type survive a swap
    var data = $("lsData"), db = D.querySelector("[data-ls-data]");
    if (data) data.hidden = !view.dataOpen;
    if (db) { db.classList.toggle("aismat-iconbtn--active", view.dataOpen); db.setAttribute("aria-pressed", view.dataOpen ? "true" : "false"); }
    var radios = D.querySelectorAll("#lsKind input[name=kind]");
    Array.prototype.forEach.call(radios, function (r) { r.checked = r.value === view.pick.kind; });
    markKind();
    // a pick survives a swap when both its items are still linkable
    var ok = {};
    (S.linkable || []).forEach(function (x) { ok[x.key] = true; });
    if (view.pick.from && !ok[view.pick.from]) view.pick.from = "";
    if (view.pick.to && !ok[view.pick.to]) view.pick.to = "";
    syncPick();
  }

  // ── the slide ──────────────────────────────────────────────────────────────────────────────
  function linkableSet() {
    var m = {};
    (S.linkable || []).forEach(function (x) { m[x.key] = x.label; });
    return m;
  }
  // ── the deck: one slide at a time (LODESTAR 2.5, stage P) ──────────────────────────────────
  // ``pages`` is null for a list that fits one slide: then nothing here adds an element, a class
  // or an attribute — the studio is the one-slide studio it always was.
  function pages() { return S.pages && S.pages.length >= 2 ? S.pages : null; }
  function pageOf(data) {
    // the page the studio shows, out of a state or a preview: its ``pages`` when it has them
    var P = data && data.pages && data.pages.length >= 2 ? data.pages : null;
    return P ? P[Math.min(view.at, P.length - 1)] : (data ? data.layout : null);
  }
  function shown() { return pageOf(S); }
  // A slide a PREVIEW answered (the scrubber, a Show-me demo) is remembered with that answer's
  // own source line: printed while the slide box shows it, its page says the line of what it
  // shows — never the committed state's (LAW 1: the line counts the document the slide draws).
  var previewSource = new WeakMap();
  function previewed(data) {
    var L = pageOf(data);
    if (L) previewSource.set(L, data.source || null);
    return L;
  }
  function pagerButton(id, label, step, glyph) {
    var b = D.createElement("button");
    b.type = "button"; b.id = id; b.className = "aismat-iconbtn aismat-iconbtn--sm ls-pager-btn";
    b.setAttribute("aria-label", label); b.title = label; b.setAttribute("data-ls-page", step);
    b.textContent = glyph;
    return b;
  }
  function pager() {
    var box = $("lsSlideBox"), P = pages(), bar = $("lsPager");
    if (!box || !P) {
      if (bar) bar.parentNode.removeChild(bar);
      if (box) box.removeAttribute("tabindex");
      return;
    }
    if (view.at > P.length - 1) view.at = P.length - 1;
    if (!bar) {
      bar = D.createElement("div");
      bar.id = "lsPager"; bar.className = "ls-pager";
      bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Slides");
      var of = D.createElement("span");
      of.id = "lsPageOf"; of.className = "ls-pager-of"; of.setAttribute("aria-live", "polite");
      bar.appendChild(pagerButton("lsPagePrev", "Previous slide", "-1", "\u2039"));
      bar.appendChild(of);
      bar.appendChild(pagerButton("lsPageNext", "Next slide", "1", "\u203a"));
      box.parentNode.insertBefore(bar, box.nextSibling);
    }
    box.setAttribute("tabindex", "0");
    $("lsPageOf").textContent = "Slide " + (view.at + 1) + " of " + P.length;
    $("lsPagePrev").disabled = view.at === 0;
    $("lsPageNext").disabled = view.at === P.length - 1;
  }
  function goPage(to) {
    var P = pages();
    if (!P) return false;
    var n = Math.max(0, Math.min(P.length - 1, to));
    if (n === view.at) return false;
    view.at = n;
    paintSlide(false);
    return true;
  }
  function paintSlide(reveal, layout) {
    pager();
    var host = $("lsSlide");
    var L = layout || shown();
    if (!host || !L || !window.LSSlide) { view.slide = null; return; }
    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    view.slide = LSSlide.paint(host, L, { reveal: !!reveal && !reduced, linkable: linkableSet() });
    rings();
    paintMarks();
    if (!$("lsFull").hidden) openFull();
  }
  function rings() {
    if (!view.slide) return;
    var d = view.demo;
    LSSlide.setRings(view.slide, {
      from: view.pick.from, to: view.pick.to, hover: view.hover,
      demo: d && d.keys ? d.keys : [], demoTag: d && d.tag ? d.tag : null,
    });
    LSSlide.setLead(view.slide, view.drag && view.drag.moved ? view.drag : (d && d.drag ? d.drag : null));
  }
  function paintMarks() {
    var m = S.marking;
    Array.prototype.forEach.call(D.querySelectorAll(".ls-print-mark"), function (bar) {
      bar.textContent = m.text; bar.style.background = m.bg; bar.style.color = m.fg;
    });
  }

  // ── picking two items, and dragging one onto the other ─────────────────────────────────────
  function labelOf(key) { var m = linkableSet(); return m[key] || ""; }
  function syncPick() {
    var f = $("lsFrom"), t = $("lsTo"), add = $("lsAddLink");
    if (f) f.value = view.pick.from;
    if (t) t.value = view.pick.to;
    if (add) add.disabled = !(view.pick.from && view.pick.to);
    var hint = $("lsHintText");
    if (hint) {
      if (view.pick.from && view.pick.to) hint.textContent = "From " + labelOf(view.pick.from) + " to " + labelOf(view.pick.to) + " — choose the type and press Add logic link.";
      else if (view.pick.from) hint.textContent = "From " + labelOf(view.pick.from) + " — now pick the successor on the slide or in the list.";
      else hint.textContent = CFG.hintNone;
    }
    rings();
  }
  function markKind() {
    Array.prototype.forEach.call(D.querySelectorAll("#lsKind label"), function (lab) {
      var r = lab.querySelector("input");
      lab.classList.toggle("aismat-tab--active", !!(r && r.checked));
    });
    var nm = $("lsKindName");
    if (nm) nm.textContent = CFG.linkNames[view.pick.kind] || view.pick.kind;
  }
  function pickItem(key) {
    var p = view.pick;
    if (!linkableSet()[key]) return;
    if (key === p.from && !p.to) p.from = "";
    else if (!p.from || p.to) { p.from = key; p.to = ""; }
    else p.to = key;
    syncPick();
  }
  function itemKey(target) {
    var g = target && target.closest ? target.closest("[data-key]") : null;
    var k = g ? g.getAttribute("data-key") : "";
    return k && linkableSet()[k] ? k : "";
  }
  function addLink(pred, succ, kind) {
    return act("links", { action: "add", pred: pred, succ: succ, kind: kind || view.pick.kind }).then(function (st) {
      if (st && st.label) view.pick = { from: "", to: "", kind: view.pick.kind };
      syncPick();
    });
  }
  D.addEventListener("pointerdown", function (ev) {
    if (view.demo || ev.button !== 0) return;
    var svg = ev.target.closest ? ev.target.closest("#lsSlide svg") : null;
    if (!svg) return;
    var key = itemKey(ev.target);
    if (!key) return;
    var pt = LSSlide.point(svg, ev);
    view.drag = { from: key, sx: pt ? pt.x : 0, sy: pt ? pt.y : 0, x: null, y: null, moved: false, over: false, kind: view.pick.kind };
    ev.preventDefault();
  });
  D.addEventListener("pointermove", function (ev) {
    var svg = D.querySelector("#lsSlide svg");
    if (view.drag && svg) {
      var pt = LSSlide.point(svg, ev);
      if (!pt) return;
      if (!view.drag.moved && Math.hypot(pt.x - view.drag.sx, pt.y - view.drag.sy) <= 3) return;
      var under = D.elementFromPoint(ev.clientX, ev.clientY), over = itemKey(under);
      view.drag.moved = true; view.drag.x = pt.x; view.drag.y = pt.y;
      view.drag.over = !!over && over !== view.drag.from;
      view.drag.target = view.drag.over ? over : "";
      view.hover = view.drag.target;
      rings();
      return;
    }
    if (!svg || view.demo) return;
    var k = ev.target.closest && ev.target.closest("#lsSlide svg") ? itemKey(ev.target) : "";
    if (k !== view.hover) { view.hover = k; rings(); }
  });
  D.addEventListener("pointerup", function (ev) {
    var d = view.drag;
    if (!d) return;
    view.drag = null;
    if (d.moved) {
      view.hover = "";
      if (d.over && d.target) addLink(d.from, d.target, view.pick.kind).then(function () {
        if (S && S.toast === null) return;
      });
      rings();
      return;
    }
    var key = itemKey(ev.target);
    if (key === d.from) pickItem(key);
    rings();
  });
  D.addEventListener("pointercancel", function () { view.drag = null; rings(); });

  // ── forms: every submit becomes a live call (scripting off, they post as they are) ──────────
  var API = { title: 1, window: 1, today: 1, clear: 1, links: 1, swap: 1, example: 1, risks: 1, mapping: 1, target: 1, slack: 1, parts: 1, colours: 1, grounds: 1, manual: 1, push: 1, timescale: 1, percent: 1 };
  D.addEventListener("submit", function (ev) {
    var form = ev.target, url = form.getAttribute("action") || "";
    if (url === "/quit") { stopDemo(); return; } // the stopped page is a real navigation
    var path = url.split("#")[0], seg = path.split("/").pop();
    var fd = new FormData(form);
    if (ev.submitter && ev.submitter.name) fd.set(ev.submitter.name, ev.submitter.value);
    var fields = {};
    // a name the form carries twice posts its FIRST value, as the form door keeps it (v[0])
    fd.forEach(function (v, k) { if (typeof v === "string" && k !== "next" && !Object.prototype.hasOwnProperty.call(fields, k)) fields[k] = v; });
    if (seg === "upload") {
      ev.preventDefault();
      var input = form.querySelector("input[type=file]");
      if (input && input.files && input.files.length) upload(form);
      else if (input) input.click();
      return;
    }
    if (path === "/marking") { ev.preventDefault(); act("marking", fields); return; }
    if (seg === "undo" || seg === "redo") { ev.preventDefault(); act(seg, {}); return; }
    if (!API[seg]) return;
    ev.preventDefault();
    if (form.id === "lsScrub") todayKeyed = false; // Enter commits what was typed; leaving does not again
    fields.page = path.indexOf("/onepager-compare") === 0 ? "compare" : "timeline";
    if (seg === "links" && fields.action === "add") {
      fields.pred = fields.pred || view.pick.from; fields.succ = fields.succ || view.pick.to;
      addLink(fields.pred, fields.succ, fields.kind || view.pick.kind);
      return;
    }
    var held = slotsOf(seg, fields), why = movingWhy(held);
    if (why) { notSent([{ slots: held }], why); return; }
    // a typed value sent is no longer unsent text: a swap does not put it back
    each(form, "input[data-ls-keep][id]", function (i) { view.sent[i.id] = i.value; });
    if (view.busy && form.id) { enqueue(form.id, seg, fields); return; }
    run(seg, fields);
  });
  // An auto select (data-ls-auto) commits its form without its button: a POINTER choice at once;
  // a KEYBOARD change on blur or Enter, ONCE, and only if it differs from the value the server
  // rendered (three ArrowDown are one step, not three).
  function isAuto(t) { return !!t && t.tagName === "SELECT" && t.hasAttribute("data-ls-auto") && !!t.form; }
  function rendered(sel) {
    for (var i = 0; i < sel.options.length; i++) if (sel.options[i].defaultSelected) return sel.options[i].value;
    return sel.options.length ? sel.options[0].value : "";
  }
  function commitAuto(sel) {
    var v = sel.value;
    if (v === rendered(sel) || v === sel.getAttribute("data-ls-sent") || (sel.name === "add" && !v)) return;
    sel.setAttribute("data-ls-sent", v);
    sel.form.requestSubmit();
  }
  var autoByKey = false;
  D.addEventListener("keydown", function (ev) {
    if (!isAuto(ev.target)) return;
    if (ev.key === "Enter") { ev.preventDefault(); commitAuto(ev.target); return; }
    if (ev.key !== "Tab" && ev.key !== "Shift") autoByKey = true;
  }, true);
  D.addEventListener("pointerdown", function (ev) { if (isAuto(ev.target)) autoByKey = false; }, true);
  D.addEventListener("focusin", function (ev) { if (isAuto(ev.target)) autoByKey = false; });
  D.addEventListener("focusout", function (ev) { if (isAuto(ev.target)) commitAuto(ev.target); });
  // The DATA DATE box (the operator's request of 2026-12-18, item 6): Chromium fires `change`
  // whenever its segments hold a complete date — mid-typing too — and a commit there redrew the
  // box under the next digit (0 3 1 4 2 0 2 5 from 12/18/2026 sent six dates, committing
  // 2026-05-18). So a date TYPED (a key pressed since the box took focus) commits ONCE: on Enter
  // (the form submits) or when focus leaves the box holding a date other than the one in force.
  // A pick from the calendar — a `change` with no key pressed — still commits at once.
  D.addEventListener("keydown", function (ev) {
    if (!ev.target || ev.target.id !== "lsToday") return;
    if (ev.key !== "Tab" && ev.key !== "Shift" && ev.key !== "Enter" && ev.key !== "Escape") todayKeyed = true;
  }, true);
  D.addEventListener("focusin", function (ev) { if (ev.target && ev.target.id === "lsToday") todayKeyed = false; });
  D.addEventListener("focusout", function (ev) {
    var t = ev.target;
    if (!t || t.id !== "lsToday" || !todayKeyed) return;
    todayKeyed = false;
    if (t.value && t.value !== S.dataDate && t.form) t.form.requestSubmit();
    // a swap held while typing lands once the keyboard has settled on its next stop (which then
    // keeps the focus, by id); a commit's own answer replaces it in turn
    setTimeout(flushDeferred, 0);
  });
  // the title commits on blur / Enter; a date input commits when it changes (a typed one: above)
  D.addEventListener("change", function (ev) {
    var t = ev.target;
    if (t.id === "lsTitle" && t.form) { t.form.requestSubmit(); return; }
    if (t.id === "lsToday" && t.form && t.value) { if (!todayKeyed) t.form.requestSubmit(); return; }
    if (t.id === "lsFrom") { view.pick.from = t.value; syncPick(); return; }
    if (t.id === "lsTo") { view.pick.to = t.value; syncPick(); return; }
    if (t.name === "kind" && t.closest && t.closest("#lsKind")) { view.pick.kind = t.value; markKind(); rings(); return; }
    if (t.type === "file" && t.form && t.files && t.files.length) { upload(t.form); return; }
    if (isAuto(t)) { if (!autoByKey) commitAuto(t); return; }
  });
  D.addEventListener("keydown", function (ev) {
    if (ev.key === "Enter" && ev.target && ev.target.id === "lsTitle") { ev.preventDefault(); ev.target.blur(); }
  });

  // ── drop zones ─────────────────────────────────────────────────────────────────────────────
  // a schedule's card is no drop zone itself (upload() takes a FORM): a drop on it goes to its
  // slot's form, found by this FIXED table — never by a selector built from the attribute's text
  var CARD_ZONE = { list: "lsDrop", prior: "lsSlotPrior", current: "lsSlotCurrent" };
  function zoneOf(target) {
    if (!target || !target.closest) return null;
    var z = target.closest("[data-ls-drop]");
    if (z) return z;
    var card = target.closest(".ls-sched[data-ls-slot]"), slot = card ? card.getAttribute("data-ls-slot") : "";
    return slot && Object.prototype.hasOwnProperty.call(CARD_ZONE, slot) ? $(CARD_ZONE[slot]) : null;
  }
  ["dragenter", "dragover"].forEach(function (name) {
    D.addEventListener(name, function (ev) {
      ev.preventDefault();
      var z = zoneOf(ev.target);
      Array.prototype.forEach.call(D.querySelectorAll("[data-ls-drop]"), function (n) { n.classList.toggle("is-over", n === z); });
    });
  });
  D.addEventListener("dragleave", function (ev) {
    var z = zoneOf(ev.target);
    if (z && !z.contains(ev.relatedTarget)) z.classList.remove("is-over");
  });
  D.addEventListener("drop", function (ev) {
    ev.preventDefault();
    Array.prototype.forEach.call(D.querySelectorAll("[data-ls-drop]"), function (n) { n.classList.remove("is-over"); });
    var files = ev.dataTransfer && ev.dataTransfer.files;
    if (!files || !files.length) return;
    var z = zoneOf(ev.target);
    if (!z && view.page === "timeline") z = $("lsDrop"); // the Timeline takes a drop anywhere
    if (!z) {
      var hint = $("lsDropHint");
      var msg = "Drop the file onto the PRIOR or the CURRENT slot — the page never guesses which is which.";
      if (hint) { hint.textContent = msg; hint.hidden = false; }
      toast(msg, "warn");
      return;
    }
    upload(z, files[0]);
  });
  D.addEventListener("click", function (ev) {
    var t = ev.target.closest ? ev.target : null;
    if (!t) return;
    var pick = t.closest("[data-ls-pick]");
    if (pick) {
      var which = pick.getAttribute("data-ls-pick");
      var input = $({ prior: "lsFilePrior", current: "lsFileCurrent", risks: "lsFileRisks", restore: "lsFileRestore" }[which] || "lsFile");
      if (input) input.click();
      return;
    }
    var paneLink = t.closest("[data-ls-pane]");
    if (paneLink) { ev.preventDefault(); openPane(paneLink.getAttribute("data-ls-pane")); return; }
    if (t.closest("[data-ls-pane-close]")) { ev.preventDefault(); closePane(true); return; }
    var sv = t.closest("[data-ls-setview]");
    if (sv) { if (window.LSView) LSView.set(sv.getAttribute("data-ls-setview")); closeMenus(); return; }
    var cmd = t.closest("[data-ls-cmd]");
    if (cmd) {
      closeMenus();
      var to = D.querySelector(cmd.getAttribute("data-ls-cmd") === "full" ? "[data-ls-full]" : "[data-ls-data]");
      if (to) to.click(); else toast("Load a list or a schedule first — there is no slide yet.", "warn");
      return;
    }
    if (t.closest("[data-ls-drawer]")) {
      ev.preventDefault(); closeMenus();
      var dr = $("complianceDrawer");
      if (dr) { dr.open = true; var ds = dr.querySelector("summary"); if (ds) ds.focus(); }
      return;
    }
    var pg = t.closest("[data-ls-page]");
    if (pg) { goPage(view.at + (+pg.getAttribute("data-ls-page"))); return; }
    if (t.closest("[data-ls-dismiss]")) { var tst = t.closest(".aismat-toast"); if (tst) (tst.closest(".ls-banner") || tst).remove(); return; }
    if (t.closest("[data-ls-data]")) { view.dataOpen = !view.dataOpen; restoreRail(); return; }
    if (t.closest("[data-ls-history]")) { view.historyOpen = !view.historyOpen; frame(S); return; }
    if (t.closest("[data-ls-full]")) { openFull(); return; }
    if (t.closest("[data-ls-print]")) { printSlide(); return; }
    if (t.closest("[data-ls-palette]")) { togglePalette(); return; }
    if (t.closest("[data-ls-tour]")) { startTour(0); return; }
    if (t.closest("[data-ls-tour-end]")) { endTour(); return; }
    if (t.closest("[data-ls-tour-next]")) { nextTour(1); return; }
    if (t.closest("[data-ls-tour-back]")) { nextTour(-1); return; }
    if (t.closest("[data-ls-demo-stop]")) { stopDemo(); return; }
    var dm = t.closest("[data-ls-demo]");
    if (dm) { runDemo(dm.getAttribute("data-ls-demo")); return; }
    if (t.closest("[data-ls-explain]")) { runDemo(view.page === "compare" ? "compare" : "links"); return; }
    var tab = t.closest("[data-ls-tab]");
    if (tab && !ev.metaKey && !ev.ctrlKey && !ev.shiftKey) {
      ev.preventDefault();
      var page = tab.getAttribute("data-ls-tab");
      if (page !== view.page) loadPage(page, true);
      return;
    }
    if (t.id === "lsFull" ) closeFull();
    var pal = $("lsPalette");
    if (pal && !pal.hidden && t === pal) closePalette();
    var item = t.closest(".ls-palette-item");
    if (item) { runCommand(+item.getAttribute("data-i")); return; }
  });
  window.addEventListener("popstate", function (ev) {
    var page = ev.state && ev.state.page ? ev.state.page : (location.pathname.indexOf("/onepager-compare") === 0 ? "compare" : "timeline");
    if (page !== view.page) loadPage(page, false);
  });

  // ── the data-date scrubber ─────────────────────────────────────────────────────────────────
  function addDays(iso, n) {
    // setUTCFullYear, never Date.UTC: Date.UTC reads a year below 100 as 1900 + it (R34-V2 P2)
    var p = iso.split("-"), d = new Date(0);
    d.setUTCFullYear(+p[0], +p[1] - 1, +p[2] + n);
    return d.toISOString().slice(0, 10);
  }
  var previewTimer = null;
  function previewToday(iso) {
    var seq = ++view.previewSeq;
    clearTimeout(previewTimer);
    previewTimer = setTimeout(function () {
      post(CFG.api + "preview", { page: view.page, today: iso }).then(function (res) {
        if (!res.ok || seq !== view.previewSeq || !view.scrubbing) return;
        var L = previewed(res.data);
        if (L) paintSlide(false, L);
      });
    }, 90);
  }
  D.addEventListener("input", function (ev) {
    var t = ev.target;
    if (t.id === "lsPaletteQ") { renderPalette(); return; }
    if (t.id !== "lsScrubRange") return;
    view.scrubbing = true;
    var iso = addDays(t.getAttribute("data-first"), +t.value), box = $("lsToday");
    if (box) box.value = iso;
    if (view.slide) LSSlide.moveDataDate(view.slide, iso);
    previewToday(iso);
  });
  // A pointer drag commits once, on release. The keyboard fires input AND change on EVERY arrow
  // key, so its nudges are gathered into ONE commit — 700 ms after the last key, or at once when
  // the slider loses focus — one step in the session log, however many keys were pressed.
  var commitTimer = null, scrubByKey = false;
  D.addEventListener("keydown", function (ev) { if (ev.target && ev.target.id === "lsScrubRange") scrubByKey = true; }, true);
  D.addEventListener("pointerdown", function (ev) { if (ev.target && ev.target.id === "lsScrubRange") scrubByKey = false; }, true);
  function flushScrub() {
    clearTimeout(commitTimer);
    commitTimer = null;
    var t = $("lsScrubRange");
    if (!t || !view.scrubbing) return;
    view.scrubbing = false;
    view.previewSeq++;
    commitToday(addDays(t.getAttribute("data-first"), +t.value));
  }
  function commitScrub(ev) {
    var t = ev.target;
    if (!t || t.id !== "lsScrubRange" || !view.scrubbing) return;
    clearTimeout(commitTimer);
    if (scrubByKey) commitTimer = setTimeout(flushScrub, 700);
    else flushScrub();
  }
  D.addEventListener("change", commitScrub);
  D.addEventListener("focusout", function (ev) { if (ev.target && ev.target.id === "lsScrubRange" && commitTimer) flushScrub(); });

  // ── keyboard ───────────────────────────────────────────────────────────────────────────────
  D.addEventListener("keydown", function (ev) {
    if (ev.defaultPrevented) return;
    var tag = (ev.target && ev.target.tagName || "").toLowerCase();
    var typing = tag === "input" || tag === "select" || tag === "textarea";
    var mod = ev.metaKey || ev.ctrlKey;
    if (ev.key === "Escape") {
      if (!$("lsPalette").hidden) { closePalette(); return; }
      if (view.tour) { endTour(); return; } // first: it may hold a menu or a pane open for its step
      if (view.pane) { closePane(true); return; }
      var menu = openMenu();
      if (menu) { closeMenus(); var sm = menu.querySelector("summary"); if (sm) sm.focus(); return; }
      if (!$("lsFull").hidden) { closeFull(); return; }
      if (view.demo) { stopDemo(); return; }
      if (view.pick.from || view.pick.to) { view.pick.from = view.pick.to = ""; syncPick(); }
      return;
    }
    if (mod && ev.key.toLowerCase() === "k") { ev.preventDefault(); togglePalette(); return; }
    if (!$("lsPalette").hidden) { paletteKeys(ev); return; }
    if (typing) return;
    // a deck: ← / → walk its slides; PageUp / PageDown only on the slide, the pager or full
    // screen (elsewhere they scroll the page, as always). Never with a modifier, a tour or a demo.
    if (pages() && !mod && !ev.altKey && !ev.shiftKey && !view.tour && !view.demo) {
      var step = ev.key === "ArrowRight" ? 1 : ev.key === "ArrowLeft" ? -1 : 0;
      if (!step && (ev.key === "PageDown" || ev.key === "PageUp")) {
        var on = ev.target && ev.target.closest ? ev.target.closest("#lsSlideBox, #lsPager") : null;
        if (on || !$("lsFull").hidden) step = ev.key === "PageDown" ? 1 : -1;
      }
      // past the last slide there is nothing to do: the key is the browser's, and scrolls
      if (step) { if (goPage(view.at + step)) ev.preventDefault(); return; }
    }
    if (mod && ev.key.toLowerCase() === "z") { ev.preventDefault(); act(ev.shiftKey ? "redo" : "undo", {}); return; }
    if (mod && ev.key.toLowerCase() === "y") { ev.preventDefault(); act("redo", {}); }
  });

  // ── toasts ─────────────────────────────────────────────────────────────────────────────────
  var ICON = { pass: "circle-check", warn: "triangle-alert", fail: "circle-alert", info: "info" };
  function svgIcon(name, size) {
    return '<svg class="aismat-icon" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-' + name + '"/></svg>';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function toast(text, status) {
    if (!text) return;
    var box = $("lsToasts");
    if (!box) return;
    status = ICON[status] ? status : "info";
    var n = D.createElement("div");
    n.className = "aismat-toast aismat-toast--" + status;
    n.setAttribute("role", status === "warn" || status === "fail" ? "alert" : "status");
    n.innerHTML = '<span class="aismat-toast__icon">' + svgIcon(ICON[status], 16) + '</span><div class="aismat-toast__body"><div class="aismat-toast__msg">' + esc(text) +
      '</div></div><button type="button" class="aismat-iconbtn aismat-iconbtn--sm" aria-label="Dismiss" title="Dismiss" data-ls-dismiss>' + svgIcon("x", 15) + "</button>";
    box.appendChild(n);
    while (box.children.length > 3) box.removeChild(box.firstChild);
    setTimeout(function () { if (n.parentNode) n.parentNode.removeChild(n); }, 4200);
  }

  // ── print: the slide alone, landscape, on a white ground ───────────────────────────────────
  function printSlide() {
    if (!view.slide) { toast("There is no slide to print yet — load a list or a schedule first.", "warn"); return; }
    var go = function () {
      paintMarks();
      printPages();
      try { window.print(); } catch (e) { /* the browser has no print */ }
    };
    // a deck whose slides are not held asks for them once more, and prints when the answer is in
    // (R-199): the deck's sheets, or — the answer lost again — the guard's not-loaded sheet
    var asking = askPages();
    if (asking) asking.then(go); else go();
  }
  // A deck prints EVERY slide, each on a sheet of its own between its two marking strips: the
  // sheets are built for the print (outside the studio, which leaves the print) and removed
  // after it. ONE builder: it removes any sheets already built, so building twice prints once.
  // EVERY printed sheet — one slide's too — says the exports' SOURCE LINE above its second strip
  // (LAW 1): the state's ``source``, read when the print is built and written as text; with ONE
  // slide what prints is the slide box itself, and a preview shown there prints its own line.
  function printedSource() {
    var L = !pages() && view.slide ? view.slide.L : null;
    return L && previewSource.has(L) ? previewSource.get(L) : S.source;
  }
  function sourceLine(text) {
    var line = D.createElement("div");
    line.className = "ls-print-source";
    line.textContent = text;
    return line;
  }
  function noPrintPages() {
    var old = $("lsPrintPages");
    if (old) old.parentNode.removeChild(old);
    Array.prototype.forEach.call(D.querySelectorAll(".ls-print-source, .ls-guard-unloaded"), function (n) { n.parentNode.removeChild(n); });
    D.body.classList.remove("ls-paged");
    D.body.classList.remove("ls-unloaded");
  }
  // A deck whose slides are not held yet (the page asks for them after boot, and the answer can be
  // slow or lost) prints the print guard's ONE marked sheet with this sentence between its two
  // bars — never slide 1 alone, as a short print (R-199). Default words, the operator's to change.
  var NOT_LOADED = "Marco has not finished loading this deck's slides. Nothing of the deck was printed. Wait a moment, or reload the page, and print again.";
  function unloaded() { return !!(S.continued && S.continued.length >= 2 && !S.pages); }
  function printPages() {
    noPrintPages();
    var guard = D.querySelector(".ls-print-guard"), bars = guard ? guard.querySelectorAll(".ls-guard-mark") : [];
    if (unloaded() && bars.length === 2) {
      var say = D.createElement("p");
      say.className = "ls-guard-empty ls-guard-unloaded";
      say.textContent = NOT_LOADED;
      guard.insertBefore(say, bars[1]);
      D.body.classList.add("ls-unloaded");
      return;
    }
    var P = pages(), text = printedSource();
    if (!P) {
      var zone = D.querySelector(".ls-print-zone"), marks = zone ? zone.querySelectorAll(".ls-print-mark") : [];
      if (text && marks.length === 2) zone.insertBefore(sourceLine(text), marks[1]);
      return;
    }
    if (!window.LSSlide) return;
    var all = D.createElement("div");
    all.id = "lsPrintPages";
    D.body.appendChild(all);
    P.forEach(function (L) {
      var sheet = D.createElement("div"), host = D.createElement("div");
      sheet.className = "ls-print-page";
      host.className = "ls-print-host";
      [0, 1].forEach(function (i) {
        var bar = D.createElement("div");
        bar.className = "ls-mark-bar ls-print-mark";
        if (i) { sheet.appendChild(host); if (text) sheet.appendChild(sourceLine(text)); }
        sheet.appendChild(bar);
      });
      all.appendChild(sheet);
      LSSlide.paint(host, L, { linkable: {} });
    });
    D.body.classList.add("ls-paged");
    paintMarks();
  }
  window.addEventListener("beforeprint", printPages);
  window.addEventListener("afterprint", noPrintPages);

  // ── full-screen slide ──────────────────────────────────────────────────────────────────────
  function openFull() {
    var L = shown(), box = $("lsFullBox"), f = $("lsFull");
    if (!L || !box) return;
    LSSlide.paint(box, L, { linkable: {} });
    f.hidden = false;
  }
  function closeFull() { var f = $("lsFull"); if (f) f.hidden = true; }
  $("lsFull").addEventListener("click", function (ev) { if (ev.target === $("lsFull")) closeFull(); });

  // ── the command palette ────────────────────────────────────────────────────────────────────
  var paletteSel = 0, paletteList = [];
  function exportLink(id) { var a = $(id); if (a) a.click(); else toast("Load a list or a schedule first — there is nothing to export yet.", "warn"); }
  function commands() {
    var c = [
      { label: S.loaded.timeline ? "Replace the list" : "Load a list", hint: "Timeline", run: function () { goThen("timeline", function () { var i = $("lsFile"); if (i) i.click(); }); } },
      { label: "Load the PRIOR list", hint: "Compare", run: function () { goThen("compare", function () { var i = $("lsFilePrior"); if (i) i.click(); }); } },
      { label: "Load the CURRENT list", hint: "Compare", run: function () { goThen("compare", function () { var i = $("lsFileCurrent"); if (i) i.click(); }); } },
      { label: "Load the example list", hint: "Timeline", run: function () { goThen("timeline", function () { act("example", { page: "timeline" }).then(maybeAutoTour); }); } },
      { label: "Load the example pair (PRIOR and CURRENT)", hint: "Compare", run: function () { goThen("compare", function () { act("example", { page: "compare" }); }); } },
      { label: "Go to Timeline", hint: "page", run: function () { if (view.page !== "timeline") loadPage("timeline", true); } },
      { label: "Go to Compare", hint: "page", run: function () { if (view.page !== "compare") loadPage("compare", true); } },
      { label: "Export PowerPoint", hint: "⤓ .pptx", run: function () { exportLink("lsPptx"); } },
      { label: "Export Excel", hint: "⤓ .xlsx", run: function () { exportLink("lsXlsx"); } },
      { label: "Export PDF", hint: "⤓ .pdf", run: function () { exportLink("lsPdf"); } },
      { label: S.loaded.risks ? "Replace the risk register" : "Load a risk register", hint: "risks", run: function () { var i = $("lsFileRisks"); if (i) i.click(); } },
      { label: "Restore a slide from an export", hint: "restore", run: function () { var i = $("lsFileRestore"); if (i) i.click(); } },
      { label: "Print every slide (Edge or Chrome)", hint: "print", run: printSlide },
      { label: "Show all dates", hint: "window", run: function () { act("window", { action: "clear" }); } },
      { label: S.dataDateStatus ? "Use the file's status date" : "Use the computer's date", hint: "data date", run: function () { act("today", { action: "clear" }); } },
      { label: "Remove all logic links", hint: "links", run: function () { act("links", { action: "clear" }); } },
      { label: "Add a task or milestone by hand", hint: "Timeline · Edit", run: function () { goThen("timeline", function () { openPane("lsPaneHand"); }); } },
      { label: "Remove the items added by hand", hint: "Timeline · Edit", run: function () { goThen("timeline", function () { act("manual", { action: "clear" }); }); } },
      { label: "Timescale…", hint: "Format", run: function () { if ($("lsPaneTimescale")) openPane("lsPaneTimescale"); else toast("There is no slide on this page yet, so it has no timeline to change.", "warn"); } },
      { label: "Back to the usual timeline", hint: "Format", run: function () { act("timescale", { action: "default" }); } },
      { label: "Swimlane background colour…", hint: "Format", run: function () { if ($("lsPaneGrounds")) openPane("lsPaneGrounds"); else toast("Load a list or a schedule first — there is no swimlane yet.", "warn"); } },
      { label: "Default background colours", hint: "Format", run: function () { act("grounds", { action: "default" }); } },
      { label: "Bar and milestone colour…", hint: "Format", run: function () { if ($("lsPaneColours")) openPane("lsPaneColours"); else toast("Load a list or a schedule first — there is no swimlane yet.", "warn"); } },
      { label: "Default bar and milestone colours", hint: "Format", run: function () { act("colours", { action: "default" }); } },
      { label: "Clear the risks", hint: "risks", run: function () { if (S.loaded.risks) act("risks", { action: "clear" }); else toast("No risk register is loaded.", "info"); } },
      { label: S.marking.flipLabel, hint: "marking", own: true, run: function () { act("marking", { marking: S.marking.flip }); } },
      { label: "Start the guided tour", hint: "help", run: function () { startTour(0); } },
      { label: "Undo — " + (S.canUndo ? S.undoLabel : "nothing to undo"), hint: "⌘Z", run: function () { act("undo", {}); } },
      { label: "Redo — " + (S.canRedo ? S.redoLabel : "nothing to redo"), hint: "⇧⌘Z", run: function () { act("redo", {}); } },
      { label: "Quit Marco", hint: "stops the program", own: true, run: function () { var q = D.querySelector('form[action="/quit"]'); if (q) q.requestSubmit(); } },
    ];
    // the marking switch and Quit are the program's own: a program Marco is a part of has neither here
    if (!CFG.standsAlone) {
      c = c.filter(function (x) { return !x.own; });
      c.push({ label: CFG.home.label, hint: "leaves this page", run: function () { location.assign(CFG.home.path); } });
    }
    CFG.views.forEach(function (v) { c.push({ label: "View: " + v.label, hint: "appearance", run: function () { if (window.LSView) LSView.set(v.value); } }); });
    CFG.demos.forEach(function (d) { c.push({ label: "Show me: " + d.label, hint: "demo", run: function () { runDemo(d.id); } }); });
    return c;
  }
  function goThen(page, fn) {
    closePalette();
    if (page === view.page) { fn(); return; }
    loadPage(page, true).then(function () { setTimeout(fn, 30); });
  }
  function renderPalette() {
    var q = ($("lsPaletteQ").value || "").toLowerCase(), list = $("lsPaletteList");
    paletteList = commands().filter(function (c) { return !q || (c.label + " " + c.hint).toLowerCase().indexOf(q) >= 0; }).slice(0, 12);
    if (paletteSel >= paletteList.length) paletteSel = 0;
    list.innerHTML = paletteList.length ? paletteList.map(function (c, i) {
      return '<li role="option" aria-selected="' + (i === paletteSel) + '"><button type="button" class="ls-palette-item' + (i === paletteSel ? " is-sel" : "") + '" data-i="' + i + '"><span>' + esc(c.label) + '</span><span class="ls-palette-hint">' + esc(c.hint) + "</span></button></li>";
    }).join("") : '<li class="ls-palette-none">No command matches.</li>';
  }
  function togglePalette() { if ($("lsPalette").hidden) openPalette(); else closePalette(); }
  function openPalette() {
    var p = $("lsPalette"), q = $("lsPaletteQ");
    p.hidden = false; q.value = ""; paletteSel = 0; renderPalette();
    setTimeout(function () { q.focus(); }, 0);
  }
  function closePalette() { $("lsPalette").hidden = true; }
  function runCommand(i) { var c = paletteList[i]; if (!c) return; closePalette(); c.run(); }
  function paletteKeys(ev) {
    if (ev.key === "ArrowDown") { ev.preventDefault(); paletteSel = Math.min(paletteList.length - 1, paletteSel + 1); renderPalette(); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); paletteSel = Math.max(0, paletteSel - 1); renderPalette(); }
    else if (ev.key === "Enter") { ev.preventDefault(); runCommand(paletteSel); }
  }
  $("lsPalette").addEventListener("click", function (ev) { if (ev.target === $("lsPalette")) closePalette(); });

  // ── the guided tour ────────────────────────────────────────────────────────────────────────
  function startTour(step) {
    stopDemo();
    closePalette();
    view.tour = { step: step || 0 };
    try { sessionStorage.setItem("lodestar-tour-seen", "1"); } catch (e) { /* none */ }
    view.autoTourDone = true;
    $("lsTour").hidden = false;
    placeTour();
  }
  function endTour() { tourShut(); view.tour = null; $("lsTour").hidden = true; }
  function nextTour(d) {
    if (!view.tour) return;
    var n = view.tour.step + d;
    if (n < 0) return;
    if (n >= CFG.tour.length) { endTour(); return; }
    tourShut();
    view.tour.step = n;
    placeTour();
  }
  // a step whose control sits in a closed menu or a pane (LODESTAR 2.8, item 12) opens that menu
  // or pane for the step, and the next step (or the end) puts it back as it was
  // (visibleNow: a control in a CLOSED <details> still has boxes in Chromium — its content is only
  // content-visibility: hidden — so getClientRects alone calls it visible: measured)
  function visibleNow(n) { return n.checkVisibility ? n.checkVisibility() : n.getClientRects().length > 0; }
  function tourReveal(target) {
    if (!target || visibleNow(target)) return;
    var host = target.closest("#lsBar .ls-pane") || target.closest("#lsBar details.ls-menu");
    if (!host || !host.id) return;
    if (host.tagName === "DETAILS") { closeMenus(host); host.open = true; } else markPane(host, true);
    view.tour.opened = host.id;
  }
  function tourShut() {
    var id = view.tour && view.tour.opened, n = id ? $(id) : null;
    if (view.tour) view.tour.opened = null;
    if (!n) return;
    if (n.tagName === "DETAILS") n.open = false; else if (view.pane !== id) markPane(n, false);
  }
  function placeTour() {
    if (!view.tour) return;
    var step = CFG.tour[view.tour.step], root = $("lsRoot"), tour = $("lsTour");
    var target = D.querySelector('[data-tour="' + step.target + '"]');
    tourReveal(target);
    if (target && target.scrollIntoView) target.scrollIntoView({ block: "nearest" });
    var rr = root.getBoundingClientRect(), spot = $("lsTourSpot"), card = $("lsTourCard");
    var missing = !target || !visibleNow(target);
    tour.classList.toggle("is-missing", missing);
    var cardW = 320, cardH = card.offsetHeight || 170, x, y;
    if (missing) {
      x = rr.width / 2 - cardW / 2; y = rr.height / 2 - cardH / 2;
    } else {
      var tr = target.getBoundingClientRect();
      var r = { x: tr.left - rr.left, y: tr.top - rr.top, w: tr.width, h: tr.height };
      spot.style.left = (r.x - 6) + "px"; spot.style.top = (r.y - 6) + "px";
      spot.style.width = (r.w + 12) + "px"; spot.style.height = (r.h + 12) + "px";
      x = Math.max(12, Math.min(rr.width - cardW - 12, r.x + r.w / 2 - cardW / 2));
      var below = r.y + r.h + 14;
      y = below + cardH < rr.height ? below : Math.max(12, r.y - cardH - 14);
    }
    card.style.left = x + "px"; card.style.top = y + "px";
    $("lsTourStep").textContent = "STEP " + (view.tour.step + 1) + " OF " + CFG.tour.length;
    $("lsTourTitle").textContent = step.title;
    $("lsTourBody").textContent = step.body;
    $("lsTourNext").textContent = view.tour.step === CFG.tour.length - 1 ? "Finish" : "Next";
    var back = D.querySelector("[data-ls-tour-back]");
    if (back) back.disabled = view.tour.step === 0;
    var dots = $("lsTourDots");
    Array.prototype.forEach.call(dots.querySelectorAll(".ls-tour-dot"), function (n) { n.parentNode.removeChild(n); });
    CFG.tour.forEach(function (_t, i) {
      var dot = D.createElement("span");
      dot.className = "ls-tour-dot" + (i === view.tour.step ? " is-active" : i < view.tour.step ? " is-done" : "");
      dots.insertBefore(dot, dots.firstChild ? dots.querySelector(".ls-spacer") : null);
    });
  }
  window.addEventListener("resize", function () { if (view.tour) placeTour(); });
  function maybeAutoTour(st) {
    // the tour starts by itself over the session's FIRST slide on the Timeline, from step 2 —
    // never over a schedule whose fields are not chosen yet (it draws no slide)
    if (!st || st.kind !== "slide" || view.autoTourDone || st.page !== "timeline") return;
    setTimeout(function () { startTour(1); }, 650);
  }

  // ── the Show-me demos: each runs on /api/preview, so nothing is committed or logged ────────
  function later(ms, fn) { view.timers.push(setTimeout(fn, ms)); }
  function say(text) {
    var n = $("lsDemoNote"), t = $("lsDemoText");
    if (!n || !t) return;
    t.textContent = text; n.hidden = !text;
  }
  function stopDemo() {
    view.timers.forEach(clearTimeout);
    view.timers = [];
    if (!view.demo) return;
    view.demo = null;
    say("");
    D.querySelectorAll("[data-ls-demo]").forEach(function (b) { b.classList.remove("is-active"); });
    var box = $("lsDemoBox");
    if (box && !S.layout) { box.hidden = true; var anim = D.querySelector(".ls-empty-anim"); if (anim) anim.hidden = false; }
    paintSlide(false);
  }
  function preview(body) {
    return post(CFG.api + "preview", Object.assign({ page: view.page }, body)).then(function (res) { return res.ok ? previewed(res.data) : null; });
  }
  function keysOf(L) { return L ? L.items.filter(function (p) { return p.key && p.x0 !== null; }).map(function (p) { return p.key; }) : []; }
  function longDate(iso) {
    var M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], p = iso.split("-");
    return M[+p[1] - 1] + " " + (+p[2]) + ", " + p[0];
  }
  function monthYear(iso) { var M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], p = iso.split("-"); return M[+p[1] - 1] + " " + p[0]; }
  function runDemo(id) {
    stopDemo();
    endTour();
    var btn = D.querySelector('[data-ls-demo="' + id + '"]');
    if (id === "compare" && view.page !== "compare") { loadPage("compare", true).then(function () { runDemo("compare"); }); return; }
    if (id !== "compare" && view.page !== "timeline") { loadPage("timeline", true).then(function () { runDemo(id); }); return; }
    view.demo = { id: id, keys: [] };
    if (btn) btn.classList.add("is-active");
    // an empty page runs the demo on the example list (or pair) — shown, never loaded
    var base = S.layout ? Promise.resolve(shown()) : preview({ example: true });
    base.then(function (L) {
      if (!view.demo || view.demo.id !== id) return;
      if (!L) { stopDemo(); toast("There is nothing to demonstrate on yet.", "warn"); return; }
      // the empty studio shows the example slide in its demo box, in place of the animation
      var box = $("lsDemoBox");
      if (!S.layout && box) { box.hidden = false; var anim = D.querySelector(".ls-empty-anim"); if (anim) anim.hidden = true; }
      if (!$("lsSlide")) { stopDemo(); return; }
      paintSlide(false, L);
      var example = !S.layout;
      demoScripts[id](L, example);
    });
  }
  function demoPaint(L) { paintSlide(false, L); }
  var demoScripts = {
    links: function (L, example) {
      var k = keysOf(L), pred = k[1] || k[0], succ = k[3] || k[2] || k[0];
      if (!pred || !succ || pred === succ) { stopDemo(); toast("The slide needs two items to link.", "info"); return; }
      later(100, function () { view.demo.keys = [pred]; view.demo.tag = "FROM"; rings(); say("1 · Click the predecessor — the item the logic starts from."); });
      later(1400, function () { view.demo.keys = [succ]; view.demo.tag = "TO"; view.pick = { from: pred, to: "", kind: view.pick.kind }; rings(); say("2 · Click the successor. Both are ringed and tagged FROM and TO."); });
      later(2600, function () { view.demo.keys = []; view.pick.to = succ; rings(); say("3 · Choose the type (Finish-to-Start by default) and press Add logic link."); });
      later(3900, function () {
        preview({ pred: pred, succ: succ, kind: view.pick.kind, example: example }).then(function (L2) {
          if (!view.demo) return;
          view.pick = { from: "", to: "", kind: view.pick.kind };
          if (L2) demoPaint(L2);
          say("4 · The arrow is routed on the slide and carried into PowerPoint. Only the links you add are drawn.");
        });
      });
      later(6900, stopDemo);
    },
    drag: function (L, example) {
      var k = keysOf(L), pred = k[1] || k[0], succ = k[3] || k[2] || k[0];
      var P = L.items.filter(function (p) { return p.key === pred; })[0], Q = L.items.filter(function (p) { return p.key === succ; })[0];
      if (!P || !Q || pred === succ) { stopDemo(); toast("The slide needs two items to link.", "info"); return; }
      later(100, function () { view.demo.keys = [pred]; view.demo.tag = null; rings(); say("1 · Press on the predecessor and start dragging."); });
      var steps = 18, x0 = P.milestone ? P.x0 + (P.ms || L.ms) / 2 : P.x1, x1 = Q.milestone ? Q.x0 - (Q.ms || L.ms) / 2 : Q.x0;
      for (var i = 0; i <= steps; i++) (function (i) {
        later(900 + i * 60, function () {
          var t = i / steps;
          view.demo.drag = { from: pred, x: x0 + (x1 - x0) * t, y: P.y + (Q.y - P.y) * t, over: t > 0.9, kind: view.pick.kind };
          rings(); say("2 · A dashed lead follows the pointer — drop it on the successor.");
        });
      })(i);
      later(2300, function () {
        preview({ pred: pred, succ: succ, kind: view.pick.kind, example: example }).then(function (L2) {
          if (!view.demo) return;
          view.demo.drag = null; view.demo.keys = [];
          if (L2) demoPaint(L2);
          say("3 · Released on the successor: the link is added with the type in the selector — undo it with ⌘Z.");
        });
      });
      later(5300, stopDemo);
    },
    datadate: function (L, example) {
      var total = LSSlide.days(L.t0, L.t1), dates = [];
      for (var i = 1; i <= 5; i++) dates.push(addDays(L.t0, Math.round(total * i / 6)));
      later(100, function () { say((S.dataDateStatus ? "The data date is the file's status date until you set one." : "The data date is the computer's date until you set one.") + " Watch the red line, its caption and the legend move together."); });
      dates.forEach(function (iso, i) {
        later(900 + i * 700, function () {
          preview({ today: iso, example: example }).then(function (L2) {
            if (!view.demo) return;
            if (L2) demoPaint(L2);
            say("Data date " + longDate(iso) + " — one setting for both pages and every PowerPoint.");
          });
        });
      });
      later(900 + dates.length * 700 + 700, stopDemo);
    },
    window: function (L, example) {
      var total = LSSlide.days(L.t0, L.t1);
      var a0 = addDays(L.t0, Math.round(total * 0.15)), a1 = addDays(L.t0, Math.round(total * 0.6));
      var b0 = addDays(L.t0, Math.round(total * 0.3)), b1 = addDays(b0, 90);
      later(100, function () { say("Two dates scope the slide. Items wholly outside the window are named below the slide, never dropped silently."); });
      later(1200, function () {
        preview({ window: [a0, a1], example: example }).then(function (L2) {
          if (!view.demo) return;
          if (L2) demoPaint(L2);
          say("Window " + monthYear(a0) + " – " + monthYear(a1) + ": the slide re-scales to fill the page; every item left off is named below it.");
        });
      });
      later(3600, function () {
        preview({ window: [b0, b1], example: example }).then(function (L2) {
          if (!view.demo) return;
          if (L2) demoPaint(L2);
          say("Window " + longDate(b0) + " – " + longDate(b1) + ": three months fill the slide — every label grows to use the room.");
        });
      });
      later(6000, function () { if (!view.demo) return; demoPaint(shown() || L); say("Show all dates restores the whole list."); });
      later(7200, stopDemo);
    },
    compare: function (L) {
      later(100, function () { say("Compare takes a PRIOR and a CURRENT list. Solid is current; a ghost is where a moved item was; the arrow shows which way its finish moved, and the CHANGE SUMMARY beside each swimlane says how far, in calendar days."); });
      var steps = [["slipped", "Red arrows point right: these finishes slipped. The days are in the CHANGE SUMMARY and the change log, not beside the item."], ["pulled in", "A green arrow pointing left is a pull-in."], ["new", "NEW is tagged: no task in the prior list has its Unique ID — or, without that column, its swimlane and name."], ["removed", "A ghost with no solid shape is REMOVED."]];
      var t = 1800;
      steps.forEach(function (s) {
        var keys = L.items.filter(function (p) { return p.status === s[0]; }).map(function (p) { return p.key || ""; }).filter(Boolean);
        var removed = s[0] === "removed" ? L.items.filter(function (p) { return p.status === "removed"; }) : [];
        if (!keys.length && !removed.length) return;
        later(t, function () {
          if (!view.demo) return;
          view.demo.keys = keys; view.demo.tag = null; rings();
          if (removed.length && view.slide) removed.forEach(function (p) { ringRemoved(p); });
          say(s[1]);
        });
        t += 1500;
      });
      later(t + 400, stopDemo);
    },
  };
  function ringRemoved(p) {
    // a REMOVED row has no key (it cannot be linked) — ring its ghost directly
    var L = view.slide.L, h = (p.ghost_milestone ? (p.ghost_ms || L.ms) : L.bar_h) / 2;
    var x0 = p.ghost_milestone ? p.ghost_x0 - h : p.ghost_x0, x1 = p.ghost_milestone ? p.ghost_x0 + h : p.ghost_x1;
    var r = D.createElementNS("http://www.w3.org/2000/svg", "rect");
    r.setAttribute("x", x0 - 1.8); r.setAttribute("y", p.y - Math.max(L.bar_h, L.ms) / 2 - 1.8);
    r.setAttribute("width", x1 - x0 + 3.6); r.setAttribute("height", Math.max(L.bar_h, L.ms) + 3.6);
    r.setAttribute("rx", 1.5); r.setAttribute("class", "lss-ring is-demo");
    view.slide.rings.appendChild(r);
  }

  // ── the menu bar (LODESTAR 2.8, item 12) ──────────────────────────────────────────────────
  // Each menu is a <details> that works with scripting off (Enter or Space opens it). With the
  // script: one menu open at a time, a click outside or Esc closes it, the arrow keys move in it
  // (and ← → to the next menu), and choosing an entry closes it. A pane opens as a dialog under
  // the bar: Esc or its close link shuts it and the keyboard goes back to its menu entry.
  function menus() { return D.querySelectorAll("#lsBar details.ls-menu"); }
  function openMenu() { return D.querySelector("#lsBar details.ls-menu[open]"); }
  function closeMenus(except) { Array.prototype.forEach.call(menus(), function (m) { if (m !== except) m.open = false; }); }
  function menuItems(menu) {
    return Array.prototype.filter.call(menu.querySelectorAll(".ls-menu-item"), function (n) { return !n.disabled && n.getClientRects().length; });
  }
  D.addEventListener("toggle", function (ev) {
    var m = ev.target;
    if (m && m.matches && m.matches("#lsBar details.ls-menu") && m.open) closeMenus(m);
  }, true);
  D.addEventListener("click", function (ev) {
    var t = ev.target && ev.target.closest ? ev.target : null;
    var inMenu = t ? t.closest("#lsBar details.ls-menu") : null;
    if (!inMenu) { if (!t || !t.closest("#lsTour")) closeMenus(); return; } // the tour's own buttons keep its menu
    if (t.closest("summary")) { closeMenus(inMenu); return; } // the one menu being opened
    // an entry chosen: its menu closes once the click has done its work (a form still submits)
    if (t.closest(".ls-menu-item")) setTimeout(function () { closeMenus(view.tour && view.tour.opened ? $(view.tour.opened) : null); }, 0);
  });
  D.addEventListener("keydown", function (ev) {
    var t = ev.target, menu = t && t.closest ? t.closest("#lsBar details.ls-menu") : null;
    if (!menu || ev.metaKey || ev.ctrlKey || ev.altKey) return;
    var keys = { ArrowDown: 1, ArrowUp: -1, Home: "first", End: "last", ArrowRight: "next", ArrowLeft: "prev" };
    var k = keys[ev.key];
    if (!k) return;
    ev.preventDefault(); ev.stopPropagation();
    if (k === "next" || k === "prev") {
      var all = Array.prototype.slice.call(menus()), at = all.indexOf(menu);
      var to = all[(at + (k === "next" ? 1 : all.length - 1)) % all.length];
      closeMenus(); to.open = true;
      var first = menuItems(to)[0];
      (first || to.querySelector("summary")).focus();
      return;
    }
    if (!menu.open) menu.open = true;
    var items = menuItems(menu), i = items.indexOf(t);
    if (!items.length) return;
    var n = k === "first" ? 0 : k === "last" ? items.length - 1 : i < 0 ? (k > 0 ? 0 : items.length - 1) : Math.max(0, Math.min(items.length - 1, i + k));
    items[n].focus();
  }, true);
  function paneEntry(id) { return D.querySelector('#lsBar .ls-menubar [data-ls-pane="' + id + '"]'); }
  function markPane(p, on) {
    p.classList.toggle("is-open", on);
    if (on) { p.setAttribute("role", "dialog"); p.setAttribute("aria-modal", "false"); }
    else { p.setAttribute("role", "region"); p.removeAttribute("aria-modal"); }
  }
  function openPane(id) {
    var p = $(id);
    if (!p) return;
    closeMenus();
    if (view.pane && view.pane !== id && $(view.pane)) markPane($(view.pane), false);
    view.pane = id;
    markPane(p, true);
    var first = Array.prototype.filter.call(p.querySelectorAll("input:not([type=hidden]), select, textarea, button, a[href]"), function (n) {
      return !n.disabled && !n.hasAttribute("data-ls-pane-close") && n.getClientRects().length;
    })[0];
    (first || p.querySelector("[data-ls-pane-close]") || p).focus();
  }
  function closePane(back) {
    var id = view.pane, p = id ? $(id) : null;
    view.pane = null;
    if (p) markPane(p, false);
    if (!back || !id) return;
    var entry = paneEntry(id), menu = entry ? entry.closest("details.ls-menu") : null;
    if (menu) { closeMenus(menu); menu.open = true; entry.focus(); }
  }
  // a REQUIRED card satisfied by the control that had the keyboard leaves the side panel for a
  // shut pane (Data ▸ Excel columns…): the keyboard is never dropped on the BODY — it goes to
  // the side panel's next required field, else to the head of the menu whose entry opens the
  // pane the control now sits in
  function landFocus(id) {
    var a = D.activeElement;
    if (a && a !== D.body && visibleNow(a)) return;
    var rail = $("lsRail"), next = rail ? Array.prototype.filter.call(
      rail.querySelectorAll("summary, select, input:not([type=hidden]), button, a[href], textarea"),
      function (n) { return !n.disabled && visibleNow(n); })[0] : null;
    if (next) { next.focus(); return; }
    var n = id ? $(id) : null, pane = n && n.closest ? n.closest("#lsBar .ls-pane") : null;
    var entry = pane ? paneEntry(pane.id) : null, menu = entry ? entry.closest("details.ls-menu") : null;
    var head = menu ? menu.querySelector("summary") : null;
    if (head) head.focus();
  }
  function keepPane() {
    if (!view.pane) return;
    var p = $(view.pane);
    if (p) markPane(p, true); else view.pane = null;
  }

  // ── boot ───────────────────────────────────────────────────────────────────────────────────
  // a fragment that shows a pane (a 303 with scripting off, a link) is taken over by the script:
  // the pane opens as its dialog and the fragment is dropped, so Esc can close it
  var landed = location.hash.length > 1 ? D.getElementById(location.hash.slice(1)) : null;
  var landedPane = landed && landed.closest ? landed.closest("#lsBar .ls-pane") : null;
  try { history.replaceState({ page: S.page }, "", location.pathname + (landedPane ? "" : location.hash)); } catch (e) { /* file: */ }
  if (landedPane) { view.pane = landedPane.id; markPane(landedPane, true); }
  frame(S);
  restoreRail();
  window.addEventListener("pageshow", markScale); // the browser's Back sets the lists as they were left
  paintSlide(false);
  // the page itself carries no ``pages`` (its weight bound): a deck asks the state for them and
  // takes nothing else from the answer — never a swap, so the page's banner stays. An ask that
  // FAILS is asked again (R-199): BOOT_RETRIES times — 1 s, 2 s, then 3 s after a failure — and
  // once more on every press of Print; until an answer is in, a print is the guard's not-loaded
  // sheet
  var bootPages = null, bootTries = 0, BOOT_RETRIES = 3;
  function askPages() {
    if (bootPages || !unloaded()) return bootPages;
    var asked = S.page, tries = ++bootTries, failed = false;
    bootPages = fetch(CFG.api + "state?page=" + encodeURIComponent(asked), { credentials: "same-origin", headers: { Accept: "application/json" } })
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (r) {
        if (r && r.pages && !S.pages && S.page === asked && JSON.stringify(r.continued) === JSON.stringify(S.continued)) { S.pages = r.pages; pager(); }
      }, function () { failed = true; })
      .then(function () {
        bootPages = null;
        if (failed && unloaded() && tries <= BOOT_RETRIES) setTimeout(askPages, 1000 * tries);
      });
    return bootPages;
  }
  askPages();
  // the marking changed outside this page (marking.js, where Marco is part of a program): what the
  // next sheet is printed with is what the bars say now
  function mark(m) { S.marking = Object.assign({}, S.marking, m); paintMarks(); }
  window.LSStudio = { state: function () { return S; }, view: view, act: act, runDemo: runDemo, startTour: startTour, mark: mark };
})();
