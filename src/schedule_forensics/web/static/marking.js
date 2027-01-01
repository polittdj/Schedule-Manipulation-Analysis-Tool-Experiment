/* ADR-0612 (Law 1) — a page never goes on showing a marking the session no longer has.
 *
 * A page is marked as it is served. But a page can outlive its marking: another tab changes it in
 * AI Settings, or Marco raises it when a CUI slide is opened; and a browser keeps the page you
 * leave alive, so its Back button shows it as it was left, whatever "no-store" says (measured in
 * Chromium with its page cache on). So:
 *
 *   * every heartbeat (heartbeat.js, every 3 s) is answered with the session's marking, and a page
 *     that says another one is repainted;
 *   * a page the browser brings back is painted CUI at once, before anything is asked — too strict
 *     for a moment, never too loose — and then as the program answers;
 *   * a tab that comes into view asks at once.
 *
 * No answer leaves the page as strict as it was. The words are the page's own data: this file holds
 * only the CUI ones, and a test holds them equal to htmlkit's. */
(function () {
  "use strict";
  var CUI = { cls: "cui", text: "Controlled Unclassified Information • CUI", bg: "#502b85", fg: "#fff" };
  function paint(m) {
    if (!m || (m.cls !== "cui" && m.cls !== "unclassified") || !m.text) return;
    Array.prototype.forEach.call(document.querySelectorAll(".cui-banner,[data-ls-mark]"), function (bar) {
      if (bar.classList.contains("cui-banner")) {
        bar.classList.remove("cui", "unclassified");
        bar.classList.add(m.cls);
      }
      if (bar.textContent !== m.text) bar.textContent = m.text;
      if (bar.hasAttribute("data-ls-mark") && m.bg) { bar.style.background = m.bg; bar.style.color = m.fg; }
    });
    // Marco paints his printed sheets from what he holds
    if (window.LSStudio && window.LSStudio.mark) window.LSStudio.mark(m);
  }
  function ask() {
    fetch("/api/heartbeat", { method: "POST" })
      .then(function (r) { return r.json(); })
      .then(function (j) { paint(j.marking); })
      .catch(function () { /* nothing answered: the page stays as strict as it is */ });
  }
  window.addEventListener("sf-marking", function (ev) { paint(ev.detail); });
  window.addEventListener("pageshow", function (ev) {
    if (!ev.persisted) return;
    paint(CUI);
    ask();
  });
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "visible") ask();
  });
})();
