# ADR-0562 — The upload page names the settings the Java lookup passed over: ADR-0556's naming began at character 445 of a 686-character reason and the row showed 160; it is now shown whole, once per upload, every cut row is marked `…` and carries its whole reason behind a closed "Show the full reason", and a long setting can no longer widen the page

**Status:** Accepted · **Date:** 2026-12-04 · **Completes:** ADR-0556 decision 5 (the follow-up it scoped: "surfacing
it there is a UI change under the design system") · **Depends on:** pull request #746 (ADR-0556, v1.0.312) — the naming
exists only from it on, so this pull request was red until #746 was on `main`, on purpose (#746 merged 2026-12-04
17:38:05Z as `34fdf5a4`; this branch merged `main` there) · **Relates:** ADR-0293 (the
`.mpp` capability is a property of the machine, probed once per ingest), ADR-0195 (the design system),
ADR-0304/0305 (the measured-box proof) · **Ships:** v1.0.342 (landed on 2026-12-28, last section; first numbered v1.0.314) · **Amended the same day** at the operator's rulings
(below): the whole reason behind a closed disclosure; no grouping; session A172 merges

## Context — the testimony, re-proved

ADR-0556 decision 5 (on #746's branch; **not on `main`** when this work began — the brief that started it said
"branch fresh from `origin/main`" and assumed it was) says the no-Java reason ends with `Passed over: JAVA_HOME (jdk);
PATH (bin, an empty entry, .); LOCALAPPDATA (appdata) — each names a folder by a path that is not a full path on this
system, which would be read from whatever folder the tool was started in. Give the full path.` whenever a setting
names a folder by a relative path, and that the upload page keeps only the first 160 characters of the reason's
first line, so the operator never reads it. Testimony; re-measured before anything changed, on `main` @ `5b907599`
merged locally with #746 @ `81bef00b` (a scratch tree, never pushed), with the Java-less machine of #746's own tests
(`tests/importers/test_java_search_roots.py::machine`) and `JAVA_HOME=jdk`, `LOCALAPPDATA=appdata`,
`PATH=bin:<absolute>::.:bin`:

| | `main` + #746 | `main` |
| --- | --- | --- |
| the reason (`mpp_capability().reason`) | 686 characters, ONE line; `Passed over:` at index **445** | 444 characters (`_NO_JAVA_REASON`), no naming |
| the error row on `/` after `POST /upload` | 187 characters: `Could not import Plan.mpp: ` + the reason's first 160 — ending `No admin rights? Extra` | the same |
| `Passed over` anywhere on the page | **absent** | absent |

The seam, read and then run: the only `except … ImporterError` outside `importers/` is the `/upload` loop
(`web/app.py`), which stored `str(exc).splitlines()[0][:160]`; `chrome._flash_html` renders it as
`<div class="notice err">Could not import …</div>` on the next dashboard view; `home.js` posts with `X-SF-Ajax` and
navigates to the redirect, so that flash is what the operator reads. The capability is probed once per ingest
(`mpxj_batch_session`, ADR-0293), so every `.mpp` of one upload carries the identical reason.

## Decision

1. **Each refused file keeps its row:** the reason's first line up to the naming, at most 160 characters of it — the
   same characters the row showed before — and `…` when that text was cut. **A cut is marked, never silent**, for
   every reason, not only this one: the old row ended `No admin rights? Extra` with nothing to say it was cut. A
   reason that fits is shown verbatim and unmarked.
2. **The naming is shown whole, in a `.notice.err` row of its own, once per distinct naming per upload**, after the
   file rows. It describes the machine, not the file (ADR-0293), so a folder of N `.mpp` files does not repeat it N
   times. `web/app.py::_refusal_parts` splits one reason into (row, naming); `_Flash.passed_over` carries the
   naming; `chrome._flash_html` renders it escaped, and its guard names every field it renders.
3. **The reason's middle is not dumped, and not lost.** The row shows the opening; the generic advice (a portable JDK
   zip, `winget`, "or set JAVA_HOME") is not on the page as the operator reads it ("without dumping the whole
   reason"). Each row that shows less than its reason — cut, or with lines after the first — carries the whole of it
   behind a **closed "Show the full reason" disclosure**: the importer's text, every line, escaped, at most 4,000
   characters and the count of the rest (the longest refusal measured is 686 characters; the bound is for a message
   nothing else bounds). It is the house `.explainer` (`<details>`, token-styled, `summary` already wearing the
   `--focus` ring): no new mechanism, no new token. A row that shows all of its reason carries none.
4. **`.notice` gains `overflow-wrap:break-word`** (`static/base.css`). The naming carries the settings as written, and
   one word wider than the row — measured with a 240-character `JAVA_HOME` — ran out of its box and widened the
   page. `break-word`, not the `anywhere` that `app.css` gives `.op-links .notice`: it wraps only a word that cannot
   fit and leaves min-content sizing alone, so no flex or grid that holds a notice can shift (measured: every
   ordinary row's box is identical with and without the line).
5. **What opens a naming:** `Passed over: ` — that case, that colon, after some text. Other reasons say "never passed
   over" (an `SF_JAVA` that is not used); a reason that is nothing but a naming is the row itself.
6. **Unchanged:** the JSON answer to `X-SF-Ajax` (counts only), the redirect, the log line (no reason is logged),
   the importers, `engine/`. No token, color or font was added; the row uses `.notice.err` as every error row does.

## Amendment — the operator's rulings of 2026-12-04, asked in this session

1. **"Is A172 the one merge coordinator?" — "YES".** Session A172 squash-merges every pull request in order; this one
   says `READY FOR A172 TO MERGE` on its description's first line only once it is finished (CI green on a head with the
   latest `main` merged in), and nothing is pushed after that.
2. **"Should the reason's middle be reachable?" — "Do what you recommend and follow best practices."** Recommended
   and done: progressive disclosure, closed by default (decision 3) — the summary on the page, the whole reason one
   keypress away, nothing logged (the log line names no reason, by design).
3. **"Group identical refusals?"** — the operator's machine has Java, so it never shows N identical no-Java rows; the
   question only arises on a machine without one. Nothing changed: each file keeps its own row (the upload's manifest),
   the machine's naming is said once.

## QC-3 — the plan's assumptions, attacked before the first edit

| # | Assumption | How it was attacked | Result |
| --- | --- | --- | --- |
| A1 | One door shows an import refusal | every `ImporterError` catch outside `importers/` | held — the `/upload` loop only |
| A2 | The naming is on the first line, after the cut, to its end | the real reason on the scratch union | held — 1 line, index 445, length 686 |
| A3 | Nothing clips a `.notice` | rendered, measured (below) | **fell for a long word** → decision 4 |
| A4 | `Passed over: ` appears in no other reason | case-insensitive grep of `src/` | held only case- and colon-sensitively ("never passed over" exists) → decision 5 |
| A5 | The 160-character opening is what other tests read | XER/MSPDI refusal tests assert causes inside it | held — the opening is unchanged |
| A6 | The naming belongs in the file's row | the class beside the case: a folder of `.mpp` files | **fell** — N rows would repeat it N times → decision 2 |
| A7 | The flash on `/` is what the operator reads | `home.js` read; a real browser upload | held |
| A8 | CI can build a Java-less machine on `main` too | the fixture's names on both trees | held — so `main` fails by assertion, not by `AttributeError` |
| A9 | The marker couples to #746's wording safely | the end-to-end tests transcribe ADR-0556 decision 5's text | held — a reworded naming turns them red |

## Verification

**Red first** — whole module, unfiltered, each tree's `src` pinned on `PYTHONPATH` and confirmed by `__file__` (the
editable install otherwise imports the checkout's `src` — a first run measured `main` twice, and was discarded):

| `tests/web/test_upload_passed_over.py` (16 tests then) | result |
| --- | --- |
| `main` + #746, before | **15 failed, 1 passed** — the short-reason twin, rightly |
| `main`, before | **15 failed, 1 passed** |
| `main` + #746, after (17 tests, the renderer test added) | **17 passed** |
| `main`, after | **14 passed, 3 failed** — exactly the three that need a naming, each saying "merge #746 first" |

**The measured-box proof** (`tests/web/test_upload_passed_over_browser.py`, real chromium through `web.browser_chrome`,
a live loopback server, the upload through `#fileInput`, `JAVA_HOME` of 240 characters, viewport 1,280 px):

| tree | console · daylight · apollo · jarvis |
| --- | --- |
| `main` + #746, before | 4 failed — no naming row |
| after, without the CSS line | 4 failed **by name** — ink 279–2128 px in a 264–1252 px box (daylight 43–1892; apollo 279–2327); the document 1,892–2,327 px wide |
| after | **4 passed** |
| `main` (no #746), after | 4 failed — no naming row |

Scratch measurements beside it (not committed): one file and three files at 1,440 px — the naming once (three files:
3 rows + 1), exactly ADR-0556's text, 0 clipped, 0 off-screen, the document no wider than the viewport, the row's
color the resolved `var(--bad)`, 0 page errors, in all four themes; ordinary rows' boxes identical with and without
the CSS line (64/43 px tall, 1,148/1,384 px wide); the same at UI scale 90 % and 125 % (CSS `zoom`, `sf-scale`), 24
of 24. No density control reaches a dashboard notice (the product's only "density" is the Gantt/activity-grid pass).

**The disclosure round** (after the operator's rulings), on a fresh union with #746's latest head `d81a1732` (it now
merges into `main` with no conflict): red first against this branch's committed code (`7fa01aea`) — **25 failed, 2
passed** (the short-reason twin and the renderer guard) — then **27 passed**. One oracle fell on the way: "closed means
no box" — this chromium keeps a closed disclosure's text laid out (840 × 139 px, measured) while painting none of it;
the measure is `checkVisibility()` (false closed, true open) and the disclosure's own height (39 px closed, 191 px open;
209 in apollo). Opened from the keyboard (focus, Enter), the whole reason is inside its row in all four themes and the
page is no wider than the viewport. Mutants: **22 of 22 killed** — the twelve below, re-aimed at the new call, plus the
disclosure not rendered (12), rendered open (11), unescaped (3), unbounded (2), on every row (8), its lines joined (2),
on the wrong row (11), later lines ignored (2), blank lines counted (1), and the CSS line (4, the browser module).

**Mutants** — on `main` + #746, the whole module, each restored from a scratch copy: **12 of 12 killed**, each by a
narrow named set — M1 the caller back to `[:160]` (5) · M2 no `…` (5) · M3a the naming left in each row (3) · M3b no
de-duplication (1) · M4 the renderer skips the naming (4) · M5 the naming unescaped (1) · M6 a lower-case marker (7) ·
M7 a naming at the start (1) · M8 every line read (1) · M9 the cut off by one (2) · M10 the guard without the new field
(1 — the renderer test; through the route it was equivalent, since a naming never arrives without its row) · M11 every
row marked (8, the short-reason twin among them). The CSS line is the browser module's mutant (above).

**Full gate** on the code-final tree (`c4bdefdd`): ruff (0.16.9 and 0.16.10), ruff format (1,478 files),
mypy --strict (190 source files), bandit and `node --check` exit 0. pytest, measured before the documents were
written: 8,943 passed, 20 skipped, 108 xfailed, 14 failed, exit 1 — the 7 that need #746 (by design), the 2
state-document guards this commit satisfies (`test_handoff_top_section_pins_the_current_pyproject_version`,
DOC-014), and 5 that fail identically on pristine `main` @ `5b907599` in this container (the `pdfdetach` pair — a
wrapper that quotes names and refuses `-saveall`; `test_onepager_caption_browser` [3]/[40] — a box 0.52 px over
its band; `test_r10_performance_contract` [jarvis] — 2 tiles for 1), the three browser ones green in CI's
`browser` job. Parity (`pytest -m parity`): 280 passed, exit 0. CI on `c4bdefdd`: `floor` and `test (3.13)` 5
failed / 8,236 passed (the 3 + the 2; coverage 96.06 %), `browser` 4 failed / 804 passed / 0 skipped (the 4),
`cui-guard`, `linux`, `windows` and LODESTAR on 3.10 ×3 green.

## Deliberately NOT done

* **No tooltip, no log line** for the whole reason: a tooltip is out of reach of a keyboard and a touch screen, and the
  log names no reason on purpose. The disclosure is the one place.
* **Identical refusals are not grouped** (the operator's answer, above): N `.mpp` files on a Java-less machine give N
  file rows, each with its own closed disclosure; only the machine's naming is said once.
* **No structured field** on `ImporterError` carries the naming: it would edit `importers/mpp_mpxj.py`, #746's file;
  the string seam is guarded end to end instead (A9).
* **The fixed CPU/RAM HUD** overlaps page content at the viewport's corner (seen in a daylight screenshot) — every page,
  before this change.

## UNVERIFIED

* **CI on the union of #746 and this.** Measured locally on a scratch merge only; this pull request's own CI is red by
  design until #746 merges (the seven tests above). Merge `main` after #746 and read CI before merging this.
* **Windows' and macOS' font metrics** — measured in headless chromium on Linux only.

## Consequences

* **After #746 (done):** #746 merged as `34fdf5a4`; this branch merged `main` there, took the numbers the coordinator
  assigned (ADR-0562 and v1.0.314 — #748 holds v1.0.313, #752 ADR-0560, #753 ADR-0561 / v1.0.315), rebuilt the wheel and
  the nine installers, and opens its description with `READY FOR A172 TO MERGE` once CI is green.
* If ADR-0556's naming is reworded, `test_upload_passed_over*.py` go red: they transcribe decision 5's text.
* Every refusal longer than 160 characters now ends in `…` on the upload page.

## At the landing (2026-12-28)

Held back while LODESTAR was built, then landed as **v1.0.342**. Before that the claim was run again on `main` @ `6e46af4c`:
22 of the 23 server tests were red there. The code merged without a conflict, and the four browser tests pass on it.
