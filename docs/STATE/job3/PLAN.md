# Plan: Marco takes the One-Pager's place inside POLARIS, and stays a program of its own (Job 3)

Measured on `main` @ `836cf021` (v1.0.356, Marco 3.1.1). Its CI run #2457 is **green**, all 25 jobs. Nothing has been changed. This is the plan **after** the attack; what fell is at the end.

## Context
POLARIS's two One-Pager pages and Marco already draw the **same slide**. I ran one list through both: 19 parts each, and only the program's name differs. What differs is the page around the slide, and there Marco is far ahead. You want Marco's page in POLARIS, one CUI marking for both, and Marco still shipped as its own file.

## Your five calls
Your OK means **yes to all five**, unless you name a number and say no.

1. **Marco fills the whole window, with a "Back to POLARIS²" link.** POLARIS's menu is not on these two pages. In return the slide is bigger: 1,360 px wide instead of 1,118 on a 1440 × 900 screen, 1,840 instead of 1,400 on 1920 × 1080 (48 to 73 % more area).
2. **Inside POLARIS, Marco has no marking switch.** The marking is set in one place, AI Settings, for all of POLARIS. Opening a CUI slide turns the whole session to CUI, never the other way (your own rule R-105). Marco on its own keeps its switch.
3. **You accept the losses listed below.**
4. **I wait for your PASS before the swap goes into `main`.** You get pictures first, then a test install. You allowed me to merge without this; I advise against it, because this is the one step you will see.
5. **Marco on its own becomes 3.1.2, 3.1.3 and 3.1.4,** because it shares files with POLARIS. You need not install those. Moving tasks by hand stays 3.2.0 and waits until this job is done.

## What you gain in POLARIS
- Drop a **`.mpp` or MS Project XML**, not only an Excel list (a 9 MB, 2,125-task file took 3.3 seconds here). Choose which fields draw the slide.
- **Several schedules** on one Timeline; **risks**; tasks **added by hand**.
- **Driving slack** and **"Pushed by / Why"** on Compare; % complete, work stoppages, split tasks.
- Your own timeline rows, **fiscal years**, swimlane and bar colours.
- **PDF export.** **Undo and redo**, 60 steps.
- **Open a slide again** from an export, including PowerPoints that today's POLARIS makes (tried: it works).
- No page reload at each change, a data-date slider, drag to link, a command box, a tour, a high-contrast view.

## What you lose on today's page

| Today | After |
|---|---|
| POLARIS's menu, Measure-to target, project switch, source-file banner, Wipe, Reset view, Quit | One link back; they are all still on every other page |
| Ask-the-AI box (when a schedule is loaded) | Not on these two pages |
| Spanish, French, German, Portuguese | **English only** |
| Console, Daylight, Apollo, Jarvis | Marco's Bright, Dark, High contrast, Console. It opens in the nearest one the first time |
| Page size 90 to 175 %, chart zoom | The browser's own zoom (Ctrl and +) |
| Real full screen; instant hover box | Fills the window; the browser's slower hover text, same facts |
| Title, dates, links and column guide on the page | In Marco's menus; the data date stays on the page |
| Compare's change log always in view | Opens with "DATA table" |
| Separate Excel buttons for the log and the summary | One Excel export with everything |
| Axis captions on the slide's preview | None |
| Excel list up to 500 MB | 20 MB; a schedule 64 MB, also once converted |

**Not in this job:** Marco does not see schedules you already loaded in POLARIS; you drop the file again. POLARIS keeps the numbers it read, not the file. That would be its own job.

## How it is built: three pull requests, one after another

### 1. One brain for both programs (v1.0.357, Marco 3.1.2). Nothing you can see changes.
- What Marco does **after** a request is read moves from `lodestar/server.py` to a new `web/lodestar_desk.py` (standard library, Python 3.10). Socket, size checks and headers stay in the server.
- A small `Host` object says what differs between the programs: name, marking, sentences, addresses, which converter.
- **Proof:** the released Marco 3.1.1 against the new one, same script of requests, equal answers except the version. What that cannot show (order of refusals, locks, slow clients, Quit in mid-conversion) stays held by Marco's own tests; every test I must re-aim is listed.

### 2. The swap (v1.0.358, Marco 3.1.3). Waits for your PASS.
- `/onepager` and `/onepager-compare` keep their addresses. `web/routes_onepager.py` is rewritten: 20 addresses become about 50, all under `/onepager…`, `/onepager-compare…` and `/export/…`.
- **Marking:** one source, `chrome._cui_marking`.
  - Marco's code may raise it, never lower it, whether by undo, redo or an opened file.
  - Each export checks it again before it is sent.
  - A Marco tab left open repaints when it changes elsewhere. An old AI Settings tab can no longer lower it by accident.
- **The session** (`web/state.py`) holds Marco's work as **one** object with its own lock. Wipe throws that object away whole, so an upload still running cannot put your data back.
- **`.mpp`:** read with the converter and Java that POLARIS's Import page uses (`importers/mpp_mpxj.py`), so the same installation opens it on both pages.
- **Staying alive:** the page loads `heartbeat.js`. Without it POLARIS would switch itself off seconds after you open Marco.
- **True sentences:** "NO AI", "Quit Marco", "beside Marco.pyz" and the like are wrong inside POLARIS. The host supplies the right ones, POLARIS's AI warning is shown, and a test refuses the old ones.
- **Doors:** Marco's stricter rules come along (size checked before the file is read, no temp copy of an upload beyond the private folder a `.mpp` conversion needs, `no-store`, its cross-site rule).
- Exports still say POLARIS². Excel and Word keep their addresses. Skipped-row warnings are announced to screen readers again, in both programs.
- **Tests:** 261 tests in `tests/web/test_onepager_*.py` and about 20 more files know the old page. A written list says for each: re-aimed, already held by a named Marco test, or its subject is gone. Two that say "POLARIS takes no schedule" are reversed by name in the ADR.
- README, user guide and design rules change here, so they are never wrong in between.

### 3. Clean-up (v1.0.359, Marco 3.1.4)
- The old page's code goes, function by function: `onepager.js`, `onepager_compare.js`, `onepager_links.js`, their styles, `_onepager_body`, `_onepager_compare_body`. Marco still uses much of `web/onepager.py` and `web/onepager_compare.py`; that stays.

**Every pull request:** draft, all checks green, a reviewer who did not write it (two for the swap), a short ADR (from 0611), HANDOFF, SESSION-LOG, LESSONS-LEARNED, `Marco.pyz` and the nine installers rebuilt (`SF_MPXJ_REF` as in the last series), then squash-merge.

## Before the first edit
FastAPI is not installed here, so these are still unproven. **If one fails, I stop and tell you.**
1. A real POLARIS server stops when a page without the heartbeat is open, and does not with it.
2. Marco's page works under POLARIS's security rules in Chromium, with no blocked script or style.
3. After a marking change, the browser's Back button does not bring up a page with the old marking.

## How it is checked
- **Broken on purpose, must go red by name:** no heartbeat; a marking that can be lowered by undo, redo, an opened file or an old tab; an upload that lands after a Wipe; a false sentence; an export with the old marking.
- **Real files through both programs:** the example list, the pair, Large Test File with Text4 and Flag13, several schedules. Slides equal except the program's name.
- **Every printed sheet marked,** for CUI and Unclassified, in the existing print job. Its floor of 496 checks is not lowered.
- **The whole suite in CI** on Python 3.11 and 3.13, and Marco on 3.10 on Windows, macOS and Linux.
- **You:** download the test install, open Marco from POLARIS's menu, drop your list and a `.mpp`, export, go back, quit.

## Cost
- CI on `main` took 60 to 79 minutes in each of the last six runs. Three pull requests, more than one round each, and `main` after each merge: my estimate is **6 to 12 hours, nearly all of it waiting**, plus your test.
- About 8 MB per pull request stays in the repository for good (the nine installers; the figure is from the last series), about 24 MB in all.
- `main` works after every merge. Before the clean-up, going back means undoing one pull request.

## What the attack changed
My own tests, then two independent attackers, then my re-run of their worst claims.

**Fell:**
- **My first marking rule.** I had kept the marking out of undo. Then a CUI list could come back under an UNCLASSIFIED bar, and opening a CUI file crashed half-way. The new rule passed the same tests and three more.
- **Marco's own switch inside POLARIS.** It would change a saved setting and re-mark every POLARIS page, and one Undo lowered it again.
- **Marco's own `.mpp` converter.** It accepts only its exact files, while POLARIS's installer keeps an older copy. Your file could open on Import and be refused on Marco's page. POLARIS's converter gave Marco the same tasks on two real files.
- **Marco's converter clean-up.** Once stopped, it refuses every later file until the program restarts.
- **"Marco's styles would wreck POLARIS's page."** False: 3 of 174 elements changed. Call 1 rests on the size of the slide, not on that.
- **Documents last, the new file outside `web/`, one Marco version for two different builds.** All three corrected above.

**Held:** the same slides; no address used twice; no second server needed; POLARIS's AI never reads the One-Pager's data.

**Still unproven:** real Windows and macOS (CI and your test settle it), and the three points under "Before the first edit".
