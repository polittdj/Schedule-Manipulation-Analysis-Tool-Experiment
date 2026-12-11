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
 * It reads nothing of the page but where it is scrolled to, clears any text selection before a
 * print (both below), and sends nothing anywhere. */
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

/* R-122 / ADR-0568 (Law 1) — print from the top. At the print dialog's Margins "None", Chromium
 * clips the fixed marking bars (base.css) at the foot of EVERY sheet by a band that grows with how
 * far the page is scrolled when the print starts: measured in the real dialog, a page scrolled
 * 100 px down printed every sheet without its bottom bar, by window.print() and by Ctrl+P, while
 * the top bar and the page's own content were whole (the same page at the top: every sheet
 * marked). So the page is put at its top on "beforeprint" — before the print is laid out — and
 * given its place back on "afterprint". The bars in base.css stay the guarantee everywhere else;
 * scripting off, the guard above prints one sheet with the bars in the flow, where no scroll
 * reaches them. */
(function () {
  "use strict";
  var left = 0;
  var top = 0;
  var moved = false;
  try {
    window.addEventListener("beforeprint", function () {
      left = window.scrollX;
      top = window.scrollY;
      if (left || top) {
        moved = true;
        window.scrollTo({ left: 0, top: 0, behavior: "instant" });
      }
    });
    window.addEventListener("afterprint", function () {
      if (moved) {
        moved = false;
        window.scrollTo({ left: left, top: top, behavior: "instant" });
      }
    });
  } catch (e) {
    /* no print events: nothing to move */
  }
})();

/* R-128 / ADR-0568 (Law 1) — no "Selection only" print. With text selected on the page (or in a
 * text box), the print dialog opened by Ctrl+P or the browser's menu offers "Selection only",
 * and that prints the selection alone, with none of base.css's print rules: every sheet came out
 * with NO marking (measured in the real dialog, Margins None and Default). So the selection is
 * cleared on "beforeprint": the dialog then does not offer the box (measured), and the whole
 * page prints, marked. The selection is not given back after the print. */
(function () {
  "use strict";
  try {
    window.addEventListener("beforeprint", function () {
      var selection = window.getSelection();
      if (selection) selection.removeAllRanges();
    });
  } catch (e) {
    /* no print events or no selection: nothing to clear */
  }
})();
