/* R-69 / ADR-0566 (Law 1) — the print guard.
 *
 * Every printed sheet of a POLARIS page carries the session's marking because base.css draws it
 * in the @page margin boxes (ADR-0565) — and only Chromium paints margin boxes (from Chromium
 * 131). A browser that does not paints the two in-flow marking bars on the FIRST and LAST sheet
 * only, the sheets between them unmarked. So base.css prints ONE sheet instead of the page — the
 * two bars and a notice to print from Microsoft Edge or Google Chrome — UNLESS <html> carries the
 * class this script sets.
 *
 * FAIL CLOSED: the guard is lifted only where the browser SHOWS it is Chromium-based, at 131 or
 * later — a "Chromium" entry in navigator.userAgentData.brands (Edge, Chrome; Firefox and Safari
 * have no userAgentData). No userAgentData, no Chromium brand, an older Chromium, an exception,
 * scripting off, or this file not loaded: the class is never set and the guard stays.
 *
 * Loaded first in <head>, synchronously, so the class is on <html> before anything can print.
 * It reads nothing of the page and sends nothing anywhere. */
(function () {
  "use strict";
  var FIRST_WITH_MARGIN_BOXES = 131;
  try {
    var data = navigator.userAgentData;
    var brands = data && data.brands;
    if (!brands || typeof brands.length !== "number") return;
    for (var i = 0; i < brands.length; i++) {
      var entry = brands[i];
      if (entry && entry.brand === "Chromium" &&
          parseInt(entry.version, 10) >= FIRST_WITH_MARGIN_BOXES) {
        document.documentElement.classList.add("sf-print-marks");
        return;
      }
    }
  } catch (e) {
    /* fail closed: the guard stays */
  }
})();
