# C-M2 — Law 1: the loopback surface (facts for the lead's ruling on the GET routes)

Mapper C-M2, session 7 (A173), 2026-12-04 from 18:27Z. READ-ONLY: no tree edited. Worktree read and run: `$B/wt/Cmaps`
(detached `0fa9be0a`). Probes and their raw output: `$B/scratch/C-M2/probes/` and `$B/scratch/C-M2/out/`
(B = `/tmp/claude-0/s/145695053445/scratchpad/build`; S = `$B/scratch/C-M2`). Notes: `$B/notes/C-M2.md`.
Every claim below carries file:line (paths relative to `$B/wt/Cmaps`) or the command that produced it.

STATUS: COMPLETE (see section 10 for what is UNVERIFIED). The lead's summary is section 9.

## 0. What was run, on what

| target | what | how |
|---|---|---|
| rel240 | the RELEASED LODESTAR 2.4.0 archive, `git show bb33bd23:lodestar/LODESTAR.pyz` (1,275,244 bytes, sha256 `5dd622eb…81ff95f`, 54 members) | `python3.10 -I LODESTAR.pyz --no-browser --no-shortcut --port 48240` in `$S/rel240` (CPython 3.10.20) |
| tree | this tree's archive `wt/Cmaps/lodestar/LODESTAR.pyz` (1,608,523 bytes, sha256 `fc1e758c…d419ae73`), `tools/lodestar/build_lodestar.py --check`: "is current" | the same command, port 48250, in `$S/tree` (its banner still says 2.4.0: `VERSION` moves at stage F) |

Both with `HOME=$S/home TMPDIR=$S/tmp` (so `mpp_bridge.sweep()` at start, `lodestar/__main__.py:147`, looks only in my folder).
"The analyst" = requests sent with a browser's headers (`Sec-Fetch-Site: same-origin`, `Origin: http://127.0.0.1:<port>`).
"The other process" = a raw socket that sends the request line and `Host` and NOTHING else, or `urllib` as it comes.

## 1. What the other process can READ (executed; `probes/p1_matrix.py rel240|tree` → `out/p1-rel240.txt`, `out/p1-tree.txt`)

A client that sends ONLY the request line and `Host: 127.0.0.1:<port>` (and, separately, `urllib` as it comes: Host,
`User-Agent: Python-urllib`, `Accept-Encoding`, `Connection`; no `Origin`, no `Sec-Fetch-Site`) gets, on BOTH targets:

| GET | status | Cache-Control | carries the loaded content? |
|---|---|---|---|
| `/` | 303 → `/onepager` | no-store | — |
| `/launch` | 200 | no-store | no (20,547 bytes, no sentinel) |
| `/onepager`, `/onepager-compare` | 200 | no-store | YES: every task name on the slide, the swimlanes, the slide title, the upload's file name |
| `/api/state`, `/api/state?page=compare` | 200 | no-store | YES, the same (the regions' HTML rides in it: `web/lodestar_studio.py:1841-1845`) |
| `/export/pptx/onepager`, `…/onepager-compare` | 200 | no-store | YES |
| `/export/pdf/onepager`, `…/onepager-compare` | 200 | no-store | YES |
| `/export/xlsx/onepager`, `…/onepager-compare` | 200 | no-store | YES |
| `/export/xlsx/onepager-template`, `…/risks-template` | 200 | no-store | no (fixed templates) |
| `/static/<allowlisted>`, `/favicon.ico` | 200 | **no-cache** | no (program files: `lodestar/server.py:573`) |
| `/static/../server.py`, `/nope`, `/export/docx/onepager` | 404 | no-store | — |
| `HEAD /onepager` | 200, no body | no-store | Content-Length only |

- rel240 (Excel lists; sentinels in the task names, the swimlane, the title, the file name): all five sentinels in
  every row marked YES. tree (a hand-built MS Project XML, two tasks drawn of five, a Compare pair with a target and
  both switches on): the two DRAWN names, the slide title and the file name in every row marked YES — and NONE of:
  the unflagged task's name, the left-out task's name, the schedule's Title, its Author, an unselected text field's
  value or alias, a task's Notes. So with GET alone, today, the other process reads exactly what is on the slide.
- **No route asks for anything a browser alone would hold**: no cookie, token or secret exists in LODESTAR
  (`grep -n "cookie\|Cookie\|token\|secret"` over `lodestar/server.py`, `lodestar/__main__.py`, `web/lodestar_*.py`:
  only `lodestar_tokens.css` and a `# nosec` comment).
- Every response carried the four security headers and a Cache-Control: the handler adds them in `end_headers`
  (`lodestar/server.py:386-391`) and `_send` (`:903-916`); the standard library's own error pages too (501 for
  `BREW`, 505 for `HTTP/2.0`, 414 for a 70,000-character path: each `no-store`, CSP present — executed).

### The Host gate (`lodestar/server.py:459-462`; `origin_hosts` `:346-348`)

Accepted (GET 200 and POST 200): `127.0.0.1:<port>`, `localhost:<port>`, upper case, padded with spaces or a tab
(`.strip().lower()`). Refused 400 `invalid host header` (GET and POST alike): no Host, empty, `127.0.0.1` or
`localhost` without the port, another loopback port, `[::1]:<port>`, `evil.example[:<port>]`, the suffix and
userinfo tricks, `127.1`, `2130706433`, `0.0.0.0`, `localhost.`, a leading zero in the port. Two Host lines: the
FIRST is read (good-then-evil 200, evil-then-good 400); an absolute-URI request line naming `evil.example` with a
good Host header is served (no browser sends either). **What it stops: a browser that reached the port under
another NAME (DNS rebinding). What it does not: any client that types the right string** — "a forged Host" is
simply the right Host, and every non-browser client can send it.
The gate code is byte-identical in the released 2.2.1 (`78685917`), 2.2.2 (`92d64277`), 2.4.0 (`bb33bd23`) and this
tree: `diff` of `_gate`, `_same_origin`, `end_headers` and the whole of `web/security.py` from each unpacked archive
against `wt/Cmaps/src` — no difference. Executed on 2.4.0 and the tree only; 2.2.x by that diff.

## 2. What the other process can DO (executed; `probes/p2_posts.py rel240|tree` → `out/p2-rel240.txt`, `out/p2-tree.txt`)

### The cross-site gate (`lodestar/server.py:467-473`, `web/security.py:59-91`, `server.py:934-940`)

| a POST that carries | `/api/title` (JSON) | `/onepager/title` (form) |
|---|---|---|
| NO `Origin`, NO `Sec-Fetch-Site` (the header-less local client) | **200** | **303** |
| `Origin` = this server (127.0.0.1 or localhost, http or https) | 200 | 303 |
| `Origin` = another loopback port / `http://evil.example` / `null` | 403 | 403 |
| `Sec-Fetch-Site: cross-site` or `same-site` (with or without a good Origin) | 403 | 403 |
| `Sec-Fetch-Site: same-origin` + `Origin: http://evil.example` (a lie only a non-browser can tell) | 200 | 303 |
| `Sec-Fetch-Site: none`; `same-origin` + `Origin: null`; no Origin + a foreign `Referer` | 200 | 303 |

Identical on both targets. The pass for a header-less client is by DESIGN and written down:
`web/security.py:60-63` — "An ABSENT Origin is a non-browser local client (curl, tests, the launcher's probes), not
the CSRF vector, so it passes". **What the gate stops: a web page in the analyst's browser** (another site, or
another local web server's page — that is `same-site`, refused). **What it does not: any program that is not a
browser.**

### Every POST route, sent header-less — all of them work

Both targets: `/api/title`, `/onepager/title` (the title changed: read back from `/api/state`); `/marking` with
`marking=unclassified` (**the page's marking AND the exported PowerPoint's went from "Controlled Unclassified
Information • CUI" to "Unclassified • no CUI controls asserted"** — `probes/p2b_marking.py` → `out/p2b-marking.txt`,
both targets; the analyst's log then reads "Marking switched to Unclassified"); `/onepager/window`, `/today`, `/links`; `/onepager/upload` with the other process's own
list (**the analyst's page then shows the planted task**); the risk register up and cleared; both Compare slots, swap;
`/api/preview` (a POST that READS: the slide's layout, 3,818 bytes, the planted name in it); `/onepager/clear`;
`/onepager/restore/upload`; `/undo`, `/redo`, `/api/undo`, `/api/redo`; the examples. Tree only: a SCHEDULE uploaded,
`/api/mapping`, `/api/target`, `/api/slack` (2.4.0 answers 404 "no studio action named 'mapping'").
**`POST /quit`: 200, the stopped page; the analyst's LODESTAR exited (code 0) 0.57 s later and the port refused
connections** — everything it held is gone (`lodestar/__main__.py:5-6`), with no confirmation and nothing to undo.
Every other change lands in the analyst's Session log under its ordinary label ("List loaded: planted.xlsx") — the
log does not say who made it.

One GET has a side effect: a page view or `/api/state` CONSUMES the page's one-shot banner
(`web/lodestar_studio.py:157-180`, called from `page_model` `:437`), so a process that reads `/api/state` between an
analyst's form post and the page view that follows takes the sentence the analyst was owed. (By reading; the race
itself was not run.)

## 3. THIS TREE: one POST turns "what is on the slide" into "every task of the schedule" (executed; `probes/p3_extract.py 200` → `out/p3-tree.txt`)

The analyst loads a schedule of 205 tasks and draws TWO (swimlane Text1, flag Flag1). The header-less process:

1. GET only — `/onepager`, `/api/state`, the three exports: the two drawn names; **0 of the 200 undrawn tasks**.
2. `POST /api/mapping {"lane": "std:Active", "include": "std:Active", "extra1": …, "extra6": …}` (answer: "Fields
   chosen for the schedule: 204 tasks drawn, 1 flagged task left out."), then GET `/api/state` (305,153 bytes),
   `/export/xlsx/onepager`, `/export/pptx/onepager`, `/export/pdf/onepager`: **each names all 200 undrawn tasks**,
   the unflagged task, the task the analyst's own mapping LEFT OUT, the value of a custom text field the analyst
   never selected and its alias. Then `POST /api/undo`. **1.23 s in all** (one run).
3. What the analyst's page keeps of it: the log, the title, the slide and the export are as before; ONE thing
   differs — Redo is now offered, labelled "Schedule fields changed" (`canRedo` false → true).

Why it works, by reading: `lane` may be ANY field key of the file and `include` any Yes/No field, standard ones
included (`web/lodestar_schedule.py:427-442`: `std:Active`, `std:Critical`, `std:Milestone`, `std:Summary`), an extra
any field (six at a time, `reports/schedule_read.py` `_CATALOGUE` `:317-356`: 38 standard fields plus the file's
custom ones) — and the action names a key the file lacks ("The swimlane field chosen is not a field of this
schedule."), so the fields can be found by asking. What it did NOT reach: the schedule's Title (task 0 is left out
by its Unique ID, G51), its Author, a task's Notes (not in the catalogue), and a task `select()` leaves out as
inactive, undated, nameless or reversed (their names are on no page today: `left_out_named`,
`web/lodestar_schedule.py:293`, has no caller in `web/lodestar_studio.py` — stage C's card will be the first).

**So the picker's list is not what first exposes "every task name of the CURRENT schedule" to a local process: stage B
already did, to any process willing to POST.** What the picker (or the card's left-out names) would ADD is a
route by GET alone — silent, with no Redo entry left behind.

### In a REAL browser the gates hold (executed; `probes/p6b_browser_gates.py` → `out/p6b-gates.txt`, Chromium 158.0.8127.36)

A page served by ANOTHER loopback port (`http://127.0.0.1:48292`: same site, another origin) and one served under
another host name (`http://localhost:48292`: cross-site), each trying LODESTAR at `127.0.0.1:48282`:
`fetch(/api/state)` → blocked (TypeError); `fetch(…, {mode: "no-cors"})` → opaque, 0 bytes; a `fetch` POST to
`/onepager/title` and to `/quit` → sent, and LODESTAR's title was unchanged and it kept running; a plain HTML form
posted to `/onepager/title` → the browser showed `{"error": "cross-site request refused"}`. CONTROL: the same POST
from LODESTAR's own page → 200 and the title changed. **So no web page — a site on the internet or the page of another
local program — reads or changes LODESTAR through the analyst's browser. What is left is programs that are not
browsers.**

## 4. The bind address, the port, a second launch (executed on Linux; `probes/p4_second.py`, `out/p4-*.txt`, `out/p4b-reuse.txt`)

- **Address:** `127.0.0.1` only (`lodestar/server.py:335`). Read from `/proc/net/tcp`: one listening socket,
  `127.0.0.1:<port>`; a connection to `127.0.0.2:<port>` is refused, and one to `[::1]:<port>` fails (an `OSError`: this
  container may have no IPv6 at all). Loopback is shared by
  EVERY account signed in to the computer: the address is no per-user boundary.
- **Port:** `PREFERRED_PORT = 47810` (`lodestar/__main__.py:40`), `--port` to change it; when the bind raises
  `OSError` / `OverflowError` the server takes any free port (`:148-151`) and prints it. Executed: `--port 70000`
  and `--port -1` each ran on a system-picked port. So the port is fixed in practice, and anyone can read which
  one in the program itself (`__main__.py:40`, `web/static/lodestar_view.js:7`).
- **A second launch (Linux, both archives):** the same command a second time does NOT fail and does NOT replace the
  first: it runs on another port (40263, 45075), with an EMPTY session, and prints its own address; the first keeps
  its list (40 of 40 connections to the first's port answered by the first); Quit on the second leaves the first.
  Nothing tells the analyst that two are running. (POLARIS² differs: its launcher CLAIMS the port and stands the
  predecessor down — `launcher.py:158-204`, ADR-0334, "a predecessor is REPLACED, never reused".)
- Surprise, seen once: a preferred port with NO listener answered "Address already in use" (48270, an outgoing
  connection's source port — 47810 lies inside Linux's ephemeral range, `ip_local_port_range` 32768–60999). LODESTAR
  fell back to another port as designed.
- **The listening socket carries `SO_REUSEADDR`** (measured in-process on this tree: `SO_REUSEADDR = 1`,
  `SO_REUSEPORT = 0`; `LodestarServer` inherits `HTTPServer.allow_reuse_address = 1` and sets nothing of its own,
  `lodestar/server.py:317-341`). On LINUX that lets nobody share the port: a second socket's bind to
  `127.0.0.1:<port>` and to `0.0.0.0:<port>` was refused under no option, `SO_REUSEADDR`, `SO_REUSEPORT` and both.
- **On WINDOWS — UNVERIFIED here, and it is the operator's platform.** Microsoft's own page ("Using SO_REUSEADDR and
  SO_EXCLUSIVEADDRUSE", learn.microsoft.com/en-us/windows/win32/winsock/using-so-reuseaddr-and-so-exclusiveaddruse,
  fetched today): "The SO_REUSEADDR socket option allows a socket to forcibly bind to a port in use by another
  socket … Once the second socket has successfully bound, the behavior for all sockets bound to that port is
  indeterminate … any incoming TCP connection requests over the port cannot be guaranteed to be handled by the
  correct socket". Its table for Windows Server 2003 and later: first bind `SO_REUSEADDR` / specific address, second
  bind `SO_REUSEADDR` / specific address → **Success**, under the same account AND under a different account; first
  bind with NO option → a second bind to the same address is refused (`INUSE` / `ACCESS`), though one to the
  wildcard address still succeeds; the page's own advice is "All server applications must set SO_EXCLUSIVEADDRUSE". If that holds for LODESTAR on the operator's
  laptop: (a) a second double-click puts TWO LODESTARs on 47810 (no `OSError`, so no fallback) and the analyst's tab
  may reach either — one with the schedule, one empty; (b) another account's program can bind LODESTAR's own
  address and be handed the analyst's browser's requests — an upload carries the .mpp itself — and no session key
  would help. **The product already knows this hazard**: `launcher.py:103-110` ("On Windows a second bind can
  *succeed* even while another process holds the port … a testimony tool must never be in that state") and
  `:137-146` (a connect probe, "deliberately NOT a bind probe"). LODESTAR's `__main__` binds blind. By reading, the option IS set on Windows:
  CPython's `socketserver.TCPServer.server_bind` has no platform test (read here in 3.10.20 and 3.13.18). What the
  repo records of the operator's own box (`launcher.py:70-76`, 2026-08-01: a second POLARIS² launch ended in
  "uvicorn's bind failure") was uvicorn's socket, not the standard library's, and says nothing for LODESTAR. The check on the operator's
  laptop takes two minutes: start LODESTAR twice — does the second window print 47810 again?

## 5. Cache-Control, and whether a page reaches the browser's disk (executed; `probes/p6_browser.py full` → `out/p6-full.txt`, `out/p6-full-hits.json`)

- **What each response says:** every LODESTAR page, `/api/state`, export, redirect, refusal and std-lib error page:
  `Cache-Control: no-store`; the 20 static program files: `no-cache` (section 1). It is the handler's default, not a
  per-route choice (`lodestar/server.py:909`, `:388`), so a route stage C adds is `no-store` unless it says otherwise.
  Pinned: `tests/lodestar/test_lodestar_server.py:529-538` (the exports) and `:633-642` (the hardening matrix).
- **RED FIRST (the instrument can see a cached page):** Chromium 158.0.8127.36 with a persistent profile in scratch
  visited three control pages of my own server, each with its own sentinel, then was closed and the profile
  (235 files) searched in UTF-8 and UTF-16: `Cache-Control: max-age=3600` → FOUND in `Default/Cache/Cache_Data`;
  NO Cache-Control header at all → FOUND there too; `Cache-Control: no-store` → not found.
- **LODESTAR (this tree, a schedule drawn, a slide title, pages, `/api/state` and the three exports visited):** the
  slide title and the file name — in every LODESTAR page — were found NOWHERE in the profile; the disk cache holds 16
  entries keyed on LODESTAR's port, all of them program files (fonts, css, js, the icon), no page, no `/api/state`,
  no export. **So no: a LODESTAR page with task names does not reach Chromium's disk cache.** A sentinel typed into
  the title box and not sent was not found either (the box carries `autocomplete=off`, `web/lodestar_studio.py:1380`).
- The three exports arrived as DOWNLOADS — files in the browser's download folder, by design. The PowerPoint and the
  PDF are NAMED by the slide title (`ZQXSLIDETITLEQZX.pptx`, `.pdf`); the Excel is `one-pager-list.xlsx`.
- Limits of this measurement: headless Chromium on Linux. Edge, Chrome on Windows, Firefox and Safari, a headed
  browser's session restore (tabs reopened after a crash) and its download history: UNVERIFIED.

## 6. What POLARIS² itself does (executed on this tree's `src`, v1.0.312; `probes/p5_polaris.py` → `out/p5-polaris.txt`, `p5b_polaris_launcher.py` → `out/p5b-polaris-launcher.txt`)

- **No per-session secret.** No cookie is set (`Set-Cookie`: none on the 48 responses the probe printed —
  all 44 among them; `grep -n "set_cookie\|Set-Cookie\|cookies" web/*.py`: nothing). The `launch_token` is "Not a secret — an opaque cache-scoping nonce" (`web/state.py:447-450`), printed in
  every page's `<meta name=sf-launch>` (`web/chrome.py:65`) and handed to anyone by `GET /api/whoami`
  (`web/app.py:1613-1634`: `{"app":"schedule-forensics","pid":…,"version":"1.0.312","launch_token":"…"}`).
- **A header-less client reads it:** after a header-less `POST /upload` of the sentinel schedule (303), of the 65
  GET routes without a path parameter (64 requested; `/sra/ssi/save` skipped) 44 carried a sentinel: 28 the
  upload's name only, 16 more than that, 9 a task's name — `/api/sra/grid` alone every task name, the Title, a
  custom field's value and alias, and a task's Notes. The per-schedule pages (`/analysis/{name}` and the like),
  which list every activity, take a path parameter and were NOT requested.
- **It can drive it:** header-less `POST /upload` loads a schedule; header-less `POST /api/shutdown` → 200 and the
  process exited (code 0, 0.3 s) — which is how its own launcher stands a predecessor down (`launcher.py:148-155`).
- **Its gates are LOOSER than LODESTAR's:** the Host gate ignores the port (`Host: 127.0.0.1:1`, `localhost`,
  `[::1]`, `testserver` → 200; `web/security.py:46-56`); an `Origin` of ANOTHER loopback port passes its POST gate
  (200) where LODESTAR answers 403.
- **Its pages say nothing about caching:** all 44 of those routes sent NO `Cache-Control` (only `/static/*`
  `no-cache`, `/api/whoami` and `/api/system` `no-store`: `web/app.py:1574-1579`, `:1633`, `:1644`). Measured in
  Chromium (section 5's run): `/briefing` and `/api/sra/grid` ARE in the browser's disk cache after it closed —
  task names the analyst never put on a slide, a custom field's value, a task's Notes and the schedule's Title, at
  rest in the browser's profile, where POLARIS²'s own quit does not reach. **A product finding, pre-existing, not
  this unit's: for the lead to report.**
- **It keeps content at rest on purpose while it runs:** `cache.sqlite3` under `$SF_CACHE_DIR` (default
  `~/.cache/schedule-forensics`) held the names, Title, custom value and Notes in clear during the session and was
  emptied at shutdown when run through `launcher.main` (36,864 → 28,672 bytes, no sentinel left; ADR-0335).
  (My first runner called `web.app.serve` directly, which never clears: that leftover was my artefact.)
- **Port:** the deployed shortcut's fixed 8321; a second launch replaces the first (section 4).

**So "POLARIS² and LODESTAR both serve their pages to any local process, and neither has a per-session secret" is
TRUE (executed). On every axis measured LODESTAR is the stricter of the two.** What is NOT a precedent: LODESTAR
2.2–2.4 held only an Excel list — content the analyst had already chosen for a slide. A held whole schedule behind
this surface is new to LODESTAR in 2.5; the precedent for THAT is POLARIS² alone.

## 7. The per-session key: what it would cost, what it would buy

### The cost in tests (AST census; `probes/p7_census.py` → `out/p7-census.txt`)

15 test files talk to a LODESTAR server (395 test functions in them).

| what | count | note |
|---|---|---|
| in-process server starts (`serve(…)`, `LodestarServer(…)`) | 17 | in 12 files; no shared fixture — each file has its own `_start` / `live` |
| in-process `main([...])` starts | 2 | `tests/lodestar/test_lodestar_mpp_bridge.py:3217`, `:3260` |
| subprocess launches of the archive that then take requests | 3 helpers | at least: `test_lodestar_pyz.py:302` (`_launch`), `test_lodestar_shortcut.py:164` (`_run_pyz`), `test_lodestar_mpp_bridge.py:2893` (`_lodestar`); each reads the port off the banner |
| requests through the ONE shared helper `lodestar_probe.request` (`tests/lodestar/lodestar_probe.py:67`) | 182 call sites | `request` 116 + `form` 38 + `upload` 28 (the last two call `request`); it takes the PORT only |
| requests written by hand | 14 | `raw_exchange` 7, raw `socket` 6, `http.client` 1 |
| browser navigations (`.goto`) | 33 | in 5 `*_browser.py` files, each with its own page helper |

So 47 call sites (14 + 33) send a request with no shared helper, and the 182 that share one share a function that
knows only a port: with a key "required on every route" each of the 22 or more start sites must hand its server's key to
its clients (or the helper must find it by port), each browser context must make the exchange before its first
page, and the hand-written 14 carry it by hand. Pins that MOVE by name: `_CSRF_CASES`' row `(None, None, True)`
(`test_lodestar_server.py:846`: "an absent one (a local non-browser client) passes") and the two tests built on it
(`test_cross_site_posts_are_refused_and_never_reach_the_route[form|api]`,
`test_mutation_csrf_matrix_goes_red_without_the_gate[form|api]`); every test that GETs a page or an export with no
credential (most of the 182).

### The cost in the program (by reading)

- **What the launcher does today:** the archive's own `__main__` (`lodestar/_pyz_main.py:81-89`) cuts the import
  path down to the archive and the standard library, then calls `main()` (`lodestar/__main__.py:143-184`): sweep old
  private folders (`:147`) → `serve(args.port)`, else `serve(0)` (`:148-151`) → print the banner with the Timeline's
  address (`:152-153`) → the Desktop shortcut on a first run (`:155`) → `webbrowser.open(".../launch")` (`:161`)
  → `serve_forever` until Ctrl+C, a signal or Quit (`:166`) → stop conversions, close, name what is left
  (`:177-183`). Nothing in it knows of another LODESTAR; no key, no probe, no lock file.
- `lodestar/__main__.py`: mint the key; hand it to `serve`; put it in the address the browser is opened on (`:161`).
  The banner prints "the address that stays useful once the browser is open" (`:152-153`, `:159-160`): with a key
  that address is useless without the cookie — a closed tab, another browser, a private window all need a way back
  in, which a ONE-time key does not give.
- `lodestar/server.py`: the check in `_gate` (`:459-473`), the exchange route, `Set-Cookie`; a plain page for a
  request without it (today's refusals are JSON).
- The key reaches the browser on a COMMAND LINE: `webbrowser.open` is `os.startfile(url)` on Windows and
  `xdg-open <url>` on Linux (std-lib source, read in 3.10.20) — on Linux every account can read another process's
  arguments (`/proc/<pid>/cmdline` is `-r--r--r--` here; macOS and Windows UNVERIFIED), so the exchange must be
  one-time and the loser of a race must be told.
- **A second launch** runs on another port (section 4) but **cookies are not kept apart by port** — EXECUTED
  (section 5's run): a cookie set by `127.0.0.1:48290` with `HttpOnly; SameSite=Strict; Path=/` was SENT by the
  browser to `127.0.0.1:48291` (`/echo :: lodestar-key=ZQXCOOKIEVALUEQZX`). So the cookie's NAME must carry the
  port, or the second LODESTAR's cookie replaces the first's and the first tab is locked out.
- README, USER-GUIDE, the launch page's words; the scripting-off path works unchanged (a cookie rides on a form).

### What it would buy — and what it would not

- It WOULD stop a non-browser program that does not hold the key: in practice **another ACCOUNT on the same
  computer** (a shared workstation, a remote-desktop server, a service account). That is the one adversary today's
  gates admit and a key refuses — provided section 4's port question is closed first: a program that shares the
  port is sent the cookie with the request.
- It would NOT stop **another program of the SAME account**: the same executed fact — the browser sent the cookie to
  another loopback port it visited (a cookie is kept by host, not by port) — means any local program that listens on
  a port and opens a tab on it receives the key (`HttpOnly` and `SameSite=Strict` do not prevent that: the cookie is SENT there). Nor could any design: the
  same account can read the browser's profile, LODESTAR's memory and the screen (the operating system's design;
  not executed here).
- It would not close section 4's Windows port question, and it does nothing about what a download, a print or the
  browser itself does with content (section 8).

## 8. Every other way schedule content sits on disk or leaves memory in 2.5.0

Census of the archive's own code (`out/p8-writes.txt`: every `open` / `write_*` / `mkdir` / `tempfile` /
`subprocess` / `print` / `webbrowser` call in the 37 Python modules the archive carries, by AST): 33 modules have
none. The four that do: `lodestar/mpp_bridge.py`, `lodestar/shortcut.py`, `desktop_icon.py`, `lodestar/__main__.py`
(+ `_pyz_main.py`: two sentences to stderr). The server, the intake, the readers, the actions, the session log and
the studio write no file.

| where | what | evidence |
|---|---|---|
| the bridge's private folder (KNOWN) | the uploaded `.mpp`, MPXJ's XML of the WHOLE schedule and MPXJ's own working copy, for the length of a conversion; mode 0700 in the system temp folder; deleted (not overwritten) on every path but a hard kill; swept after 300 s at the next start or conversion | `mpp_bridge.py:1234` (`TemporaryDirectory`), `:1418` (`-Djava.io.tmpdir`), `:1336` (`cwd=tmp`), `:1426` (`write_bytes`), `:189` (`SWEEP_AFTER_S`), `:1565-1605` |
| the session log | memory only (`web/lodestar_history.py` is one of the 33); 60 steps, each a reference to the documents, at most four schedules alive. Its LABELS are on the page and in `/api/state` — they carry upload file names and, for a logic link, the two items' names (`web/lodestar_actions.py:723-733`); a schedule action's label carries "never a field's alias, a task's name or a value" (`:17-19`) | section 2's log; read |
| the browser's cache | no LODESTAR page (measured, Chromium); the program's static files only | section 5 |
| a download | the PowerPoint and the PDF land in the browser's download folder under the slide title's name, the Excel as `one-pager-list.xlsx` — each with the record inside (the drawn rows, the selected fields, the slack values). Where that folder is, and whether it is synced to a cloud drive or indexed, is the computer's, not LODESTAR's: UNVERIFIED on the operator's laptop | section 5; `server.py:898-901` |
| the browser's print | `window.print()` (`static/lodestar_studio.js:493-498`): the slide goes to the printer's spool or to "Save as PDF" wherever the analyst saves it | read; README:55 already names the Print dialog |
| what the browser does with TYPED text | Microsoft's own page (learn.microsoft.com/legal/microsoft-edge/privacy#writing-assistance, fetched today): "By default, Microsoft Edge provides spelling and grammar checking by using Microsoft Editor. When using Microsoft Editor, Microsoft Edge sends your typed text and a service token to a Microsoft cloud service". The title box has `autocomplete=off` and NO `spellcheck` attribute (`web/lodestar_studio.py:1380`). Whether Edge treats a loopback page's text box as eligible, and what the operator's managed Edge is set to: UNVERIFIED. **Stage C adds boxes where a task's name or a Unique ID is typed: give each `autocomplete=off spellcheck=false`** | Microsoft Learn; read |
| browser extensions | any extension allowed on `127.0.0.1` reads the page as the analyst sees it; CSP does not bind extensions | by the browser's design; not executed |
| browser storage | `localStorage`: the view's name and a "skip the launch page" flag; `sessionStorage`: "tour seen". No content. The tab's title is "Timeline — LODESTAR" / "Compare — LODESTAR" (history holds that and the address) | `static/lodestar_view.js:17-28`, `lodestar_launch.js:13-20`, `lodestar_studio.js:36,575`; `web/lodestar_shell.py:281`; `document.title` read in the browser |
| the console | the banner, the shortcut's note, a folder left behind by name; no request is logged | `__main__.py:43-63`; `server.py:368-372`, `:343-344` |
| the Desktop shortcut and its record | the path of `LODESTAR.pyz` and of Python; no content | `shortcut.py`; README:137-147 |
| the JVM's own traces | a crash log lands in the private folder (its working folder); HotSpot's `hsperfdata_<user>` file names the JVM's arguments — paths, no content | `mpp_bridge.py:1336`; HotSpot's design, not executed |
| the operating system | swap, hibernation, a crash dump of Python or of the browser: memory written to disk by the system | inherent; not examined |
| another process on loopback | sections 1-3 | executed |

## 9. R-L1 attacked — what holds, what is wrong, the recommendation

**Holds (each executed):** POLARIS² and LODESTAR 2.4.0 (2.2.x by identical gate code) serve every page and export
to any local client that sends the right Host; neither has a per-session secret; limit (2) is already true of every
LODESTAR response that carries content (the static program files say `no-cache`), is pinned, and WORKS in Chromium; a web page in the analyst's browser can neither read nor change
LODESTAR.

**Wrong or missing:**

1. **"The product's ACCEPTED boundary" — no record shows the operator accepted it.** ADR-0264 took it under a
   standing "execute autonomously" directive ("trivially revertible if the operator wants a different posture",
   `docs/adr/0264-…:5-10`), names two BROWSER-borne vectors, and mentions the local client in one clause (`:42-43`).
   No ADR and no README names another program or account reaching the pages (`grep -rn -i` over `docs/adr/`,
   `lodestar/README.md`, `README.md`: the only hits are the converter's ADR-0550 / 0553 and two unrelated phrases). And the released README says the opposite:
   "It serves its pages only to this computer's own browser" (`lodestar/README.md:192`; in 2.2.1, 2.2.2, 2.4.0) —
   FALSE (section 1). Limit (3) is where acceptance would first be asked for: R-L1 is a default until then.
2. **It names READING only.** The same process loads its own list onto the analyst's slide, turns the marking from
   CUI to UNCLASSIFIED (every PowerPoint then carries it), clears, and Quits with nothing to undo (section 2). For
   an exhibit, that is the larger half.
3. **Limit (1) guards a door that stage B already opened.** On this tree one header-less `POST /api/mapping` and a
   GET of an export name every task of the held schedule and any field, six at a time, in 1.23 s, undone again
   (section 3). G7's "no unselected field of the schedule ever leaves the program" is kept to the letter — the
   field WAS selected — and emptied of its meaning: not by the analyst. The action cannot tell who is choosing. "Page-only"
   is a rule about the PASSIVE surface (what a GET shows, with no trace). Today that is exactly the slide. The
   picker's list — and the card's left-out names — would widen it to every task name; and since the regions ride
   in `/api/state` and in EVERY `/api/*` answer (`web/lodestar_studio.py:1841-1845`, `lodestar/server.py:715-725`),
   "the page's HTML" means all of those, on every click (305,153 bytes of state at 204 drawn tasks against 28,988
   at 2).
4. **"LODESTAR 2.2–2.4" is not a precedent for 2.5.** Until 2.4.0 it held a list the analyst had already chosen for a
   slide; 2.5 holds the whole schedule. The precedent is POLARIS² alone — which is weaker on every axis and leaves
   content in the browser's disk cache (section 6).
5. **The adversary is in the project's threat model elsewhere.** The bridge refuses a converter or a Java "another
   user could change" (CONTRACT G16, G22; ADR-0550, ADR-0553) — and the server hands that same account every page.
   The ruling should say why the two differ (running code as the operator, against reading what the operator
   loaded), or an auditor will.
6. **The offered remedy is described as more than it is.** A cookie key stops another ACCOUNT, not another PROGRAM
   (section 7, executed), needs its name tied to the port, and travels on a command line. "Another program or
   account" in limit (3) are two adversaries with two answers.
7. **The Windows port is not in it** (section 4): possibly the widest loopback exposure, cheap to narrow —
   `allow_reuse_address = False` where `os.name == "nt"` is one class attribute and no socket code (Microsoft's
   table then refuses a second bind to the same address); `SO_EXCLUSIVEADDRUSE`, Microsoft's own advice, is one
   `setsockopt` and so a site for the Law-1 transport census (`lodestar/server.py:54-55` says there is none today)
   — and untested on the only platform that matters.

**Recommendation: TIGHTEN — keep the direction (no session key in 2.5.0), change the words and the limits.**

- (a) Rule it as the lead's DEFAULT, put to the operator before 2.5.0 ships, with ONE question that decides the
  key's worth: "Is this computer ever used by a second signed-in person, or reached by remote desktop, while
  LODESTAR runs?" Only then does a key buy anything.
- (b) Say the exposure whole, in plain words: while LODESTAR runs, another program on this computer — or another
  person signed in to it — can read the page and every export, read any field of a loaded .mpp, change the slide
  and its marking, and stop LODESTAR. Nothing reaches the network; no web page can do any of it.
- (c) Restate limit (1) as the passive-surface rule and build the picker to it. The operator's words ask to
  "pick a target UID that exists in the schedule"; the standing LIST of every task is D5's reading, not theirs.
  One way that keeps both: the analyst types a Unique ID (the page then names that one task), and a search by
  name is answered by a POST — one answer, not kept in the page — never a standing list in the HTML. The GET
  surface then stays what it is today, every ordinary answer stays small, and a POSTing process learns little
  that `mapping` does not already give it (an inactive or undated task's name, if the search offers them). With
  scripting off, the typed Unique ID alone is a working form. The card's left-out names are the analyst's own
  flagged tasks, few, and G35 already rules them page-only: accept them by name, and say so.
- (d) Keep limit (2); add stage C's routes to the two pins.
- (e) Correct `lodestar/README.md:192` in 2.5.0 whatever else is ruled: it is false today. What IS true: LODESTAR
  listens only on this computer's own address (127.0.0.1), so nothing on a network can reach it; a program
  running on this computer can.
- (f) Put the Windows port to the operator's test build (start it twice); if a second LODESTAR prints 47810,
  2.5.0 stops setting `SO_REUSEADDR` on Windows — or sets `SO_EXCLUSIVEADDRUSE` — and the lead rules what a
  second launch should do (today: a second, empty LODESTAR on another port, unannounced).
- (g) Every text box stage C adds: `autocomplete=off spellcheck=false`.
- (h) The per-session key stays its own unit after 2.5.0, scoped to "another account", designed with section 7's
  four facts — and described to the operator as not stopping a program of their own account.

## 10. UNVERIFIED

- **Everything on Windows and macOS**: nothing here ran there. Above all section 4's port sharing (Microsoft's page
  and CPython's `server_bind`, read; not run) and who may read a process's command line there.
- Any browser but headless Chromium 158 on Linux: Edge, Chrome on Windows, Firefox, Safari; a headed browser's
  session restore, download history and "recent files"; Edge's writing assistance on a loopback page.
- LODESTAR 2.2.1 and 2.2.2 were not RUN against the probes: their gate code is byte-identical to 2.4.0's and this
  tree's (diff), and each archive answers `--version` under Python 3.10.
- The race in which another process's GET takes the analyst's one-shot banner: read (`lodestar_studio.py:157-180`),
  not run.
- Whether the operator's laptop is ever shared, its download folder synced, its Edge managed.
- A native `.mpp` through the bridge was not converted here (MS Project XML needs no converter): the private
  folder's facts are by reading and by the notes of stages A and B7.
- POLARIS²'s 21 parameter-less GET routes that showed no sentinel, and its routes WITH path parameters, were not
  examined one by one.

## 11. Probes (all in `$B/scratch/C-M2/probes/`, output in `$B/scratch/C-M2/out/`)

`c2lib.py` (raw-socket client, sentinels, hand-built MS Project XML) · `p1_matrix.py rel240|tree` · `p2_posts.py
rel240|tree` · `p3_extract.py 200` · `p4_second.py rel240|tree` · `p5_polaris.py` · `p5b_polaris_launcher.py` ·
`p6_browser.py full` · `p6b_browser_gates.py` · `p7_census.py <tree>`. Each LODESTAR ran as
`python3.10 -I LODESTAR.pyz --no-browser --no-shortcut --port <48240…48282>` with `HOME` and `TMPDIR` in scratch;
none was left running (`pgrep -af LODESTAR.pyz`: nothing).
