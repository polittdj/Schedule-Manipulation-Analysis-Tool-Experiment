# E-07-v2 RETURN — second verifier, E-07-F1 (head c664873, 2026-12-10)

**E-07-F1: CONFIRMED**, on my own probes (`scratch/E-07-v2/w1 … w6`; none of v1's re-run).

- **Wire (my own socket):** Chromium 158.0.8127.88, foreign page: image and fetch carry `Sec-Fetch-Site: cross-site`; the WebSocket handshake carries `Origin` + `Upgrade` and NO `Sec-Fetch-*`.
- **End to end** (built `LODESTAR.pyz`, python3.10 -I, list pair compare-001 through the page's forms, a refused date window): nothing / image / fetch -> "analyst's next page shows the refusal: True"; foreign WebSocket to `/api/state` or `/onepager-compare` -> **False**. Replay of the captured handshake: 200, 108,983 bytes, 24 of 24 task names; with `Sec-Fetch-Site: cross-site` added -> 403.
- **Oracle:** v1's is right and independent (the rule's own words; the controls differ).
- **Ruling:** none makes it intended: brief D's limit is "an old browser; a client that is no browser".

**New (reach):**
- The foreign script reads nothing (error, close 1006). An export answered this way takes no sentence.
- On the analyst's natural no-script flow (POST -> 303 -> page) a looping foreign tab took the sentence **0 of 60** times (12 handshakes in 9.6 s). The take needs a sentence still waiting.
- A non-loopback page reaches LODESTAR only when it is https AND holds the browser's local-network permission (then: image refused, WebSocket answered). A loopback-origin page needs no prompt.

**Smallest fix:** in `_may_get`, with no `Sec-Fetch-Site`, refuse a GET whose `Origin` is present and not this server's own. In memory (`w6`): foreign handshake 200 -> 403; a header-less program still 200; a link to a page still 200.

**Same class:** `_may_get` is the only site; the POST door reads Origin already; `_FOREIGN_GETS` has no Origin-only case; POLARIS² gates no GET (frozen).

**UNVERIFIED:** Edge, Firefox, Safari; a headed prompt; v1's timing signal.
