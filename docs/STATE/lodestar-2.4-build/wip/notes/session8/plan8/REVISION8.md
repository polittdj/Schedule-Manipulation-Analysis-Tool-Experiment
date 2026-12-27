# REVISION8 — the rulings on the attacks of plan8 (Crest-law1, Crest-arch)

Reviser `Crest-revise`, 2026-12-05, from 05:28Z (date -u). Tree: `89e70076` as `$B/scratch/Crest-revise/tree` (git archive; import proven:
`…/Crest-revise/tree/src/schedule_forensics/__init__.py`). Every attack probe named below was RE-RUN on that copy; outputs beside it
(`p_law1.out`, `a1.out`, `a2.out`) or quoted. Counts: **13 findings — 12 ACCEPTED, 1 ACCEPTED IN PART, 0 REFUTED** (+1 not-reached item
of Crest-law1 taken on by reading).

| finding | ruling | what changed | the reviser's evidence line |
|---|---|---|---|
| SK8L-01 a foreign navigation still takes the sentence / starts exports | ACCEPTED | D item 1: a foreign navigation answered on PAGE paths only (`/`, `/launch`, `/onepager`, `/onepager-compare`, one table); `/api/*`, `/export/*`, `/static/*`, favicon 403; new tests `…_to_anything_but_a_page_is_refused[…]`, navigate params; a SECOND named limit pinned; plan row C1a-4, QC-3 row 21, L-j | `p_law1.py` re-run: "E1 cross-site NAVIGATE+document GET /api/state -> 200 \| takes sentence: True \| analyst's next page shows it: False"; "E1b cross-site NAVIGATE /export/pdf/onepager-compare -> 200 attachment"; `p_nav.py`: "N1 cross-site NAVIGATE page /onepager-compare -> 200 \| page shows sentence: True \| analyst's next page shows it: False" |
| SK8L-02 D's Windows fix closes only the other-account case | ACCEPTED IN PART — the change (SO_EXCLUSIVEADDRUSE on nt) is taken; the claim "only the other-account case" is REFUTED for LODESTAR's specific-address bind by the page's own tables | D item 3: `_bind_options(os_name)`; nt = no SO_REUSEADDR + SO_EXCLUSIVEADDRUSE; UNVERIFIED; L-i | Microsoft Learn "Using SO_REUSEADDR and SO_EXCLUSIVEADDRUSE" (searched by the reviser): same-account AND other-account tables, first bind "Default / Specific" row = "SO_EXCLUSIVEADDRUSE / Specific" row = "Success \| INUSE \| Success \| ACCESS \| INUSE \| INUSE" (second SO_REUSEADDR on the same specific address → ACCESS); first "SO_REUSEADDR / Specific" → "… Success \| Success …". `__main__.py:148-151` falls back to `serve(0)` on OSError |
| SK8L-03 D's bind test cannot fail on Linux | ACCEPTED | D: the executed second bind is a named LINUX CONTROL; the red is the pure function + a monkeypatched-`nt` socket | `p_law1.py` re-run: "E6 second bind on Linux (flag ON, unchanged tree) -> OSError: 98", "E6' second bind with flag OFF -> OSError: 98" |
| SK8L-04 the repeated-key refusal protects nothing a browser can reach; JS keeps last, form keeps first | ACCEPTED (note) | D item 2 re-described as consistency vs a header-less client; S item 1: the listener keeps the FIRST value; S test added | `p_opt.py` re-run: "preflight OPTIONS /api/slack -> 405", "cross-site JSON POST -> 403", "no Sec-Fetch-Site, foreign loopback Origin JSON POST -> 403"; READ js:295 `fields[k] = v`; server `_form` `v[0]` |
| SK8L-05 no state with one empty slot and a switch on | ACCEPTED | P2 item 7 and Z item 1: one empty slot holds NO target; the case asserts the refusal | `p_empty.py`: "X1 CURRENT only: target -> 303 slack -> 303 \| docs: [False, True] \| slack: [None, (None, False)]"; `p_law1` "E4 clear current -> 303 docs: [False, False] … 'Both lists cleared'"; undo linear (X2) |
| SK8A-01 `left_off_notice` (web/onepager.py) is a fourth caller, plan said "touched by NOBODY" | ACCEPTED (blocking) | W owns `web/onepager.py` for `left_off_notice` / `LEFT_OFF_LEAD` only; recognise the note in either wording; `LEFT_OFF_LEAD` in V3; P2 7a passes W's keyword in the studio; L-k | the reviser's mutant `mutW` (`left_off_note(gone, True)` at `reports/onepager.py:3648` and `reports/onepager_compare.py:1955`): `pytest tests/lodestar/test_lodestar_surface_uid.py -k left_off` → "2 failed, 1 passed, 23 deselected", "AssertionError: ['left off the slide (the selected tasks do not fit one page; …" |
| SK8A-02 five dead controls with scripting off, not four | ACCEPTED | P1 item 3: Dismiss the fifth; test renamed `…_five_…`; mutant | `a1_nojs_dead.py` re-run: "/onepager visible dead controls: 5", "BUTTON data-ls-dismiss \"Dismiss\"" |
| SK8A-03 D's bind test green before; mutant survives | ACCEPTED (merged with SK8L-03) | D: decide at `server_bind` from `os.name`; test with `server.os.name="nt"` → `getsockopt(SO_REUSEADDR)==0`; mutant re-aimed | `a3_bind.py` re-run: "os.name posix \| allow_reuse_address 1 \| SO_REUSEADDR on first socket 1"; "second bind on the UNCHANGED tree raises OSError: 98" |
| SK8A-04 `_panel`'s "the parsed rows" missing from V3 | ACCEPTED | P1 item 11 (`_panel` labels, incl. "Export the rows to Excel"); census param `panel-labels` | `a2_sched_words.py` re-run: "'the parsed rows' 2"; `lodestar_studio.py:941`; census `"web.lodestar_studio._panel": SLIDE_ROWS` (:1075) |
| SK8A-05 P2's new forms have no id; S's queue keys on id | ACCEPTED | P2: `lsTakeForm<Sfx>`, `lsTargetPickForm`; S: a form with no id is never queued under `undefined`; P2 MUST HOLD S's id test | READ P2 items 1, 4 (no form id); S item 3 keys on `id` |
| SK8A-06 the census reads the script; W owns it while S edits the script | ACCEPTED (note) | S gate note: no census word in a new script sentence, STOP if a `TABLE` entry is needed; W must leave the script pins | READ `test_lodestar_schedule_words.py:1797-1803` (`hits(canon(script)) == []`) |
| SK8A-07 every worktree rebuilds the tracked LODESTAR.pyz | ACCEPTED (note) | common block of all 7 briefs: the `.pyz` is a test artifact, never carried in; plan's owner table + HOW TO RUN | READ `build_lodestar.py:32-34` `OUT = ROOT / "lodestar" / "LODESTAR.pyz"`, ROOT = the worktree |
| SK8A-08 :1203 is the workbook's Notes, not the deck fallback | ACCEPTED | W item 3 and test param `workbook-notes`; plan V3 row | READ `onepager_actions._left_off_notes` docstring: "What the workbook's Notes table says…" |
| (Crest-law1 not reached) S's queue vs an upload | TAKEN ON by reading | S item 3: a slot's queued choices dropped with a toast on upload / clear / undo / redo; test | READ js `upload()` :70-84: `form.classList.add("is-busy")`, no `view.busy` |

Ownership re-checked from the briefs' own "You OWN" sections: `$B/scratch/Crest-revise/p_owners.py $B/plan8/briefs <tree>` → "problems: 0";
planted clash → "CLASH group 2 src/schedule_forensics/web/onepager.py S W".

## What the lead must decide (default first)
- **L-i** Windows bind: unset SO_REUSEADDR AND set SO_EXCLUSIVEADDRUSE (default) | unset only.
- **L-j** A foreign navigation to a PAGE path stays answered and shows the sentence in that window, a named limit (default) | keep the
  sentence for the analyst's own tab (per-request marker; not planned).
- **L-k** W touches POLARIS²'s `web/onepager.py` for `left_off_notice` / `LEFT_OFF_LEAD` only, Excel bytes pinned (default) | leave the
  reports' left-off sentences for stage D2 and list them.
- L-a … L-h as in the plan (unchanged by the attacks).

## What the operator must answer (plain words)
- **O-a (the flag)** — unchanged from the plan: how do your schedules mark the tasks for the One-Pager? (a) a Flag field (b) another
  Yes / No field (c) a Text field (d) not marked yet. Default (a).
- **O-b (the test build)** — now three checks: 1. Start LODESTAR twice: does the second window open on a DIFFERENT port number? (If it
  opens on the SAME one, tell us: the Windows fix did not work.) 2. Does a "Translate this page?" bar appear, and does Ctrl+F offer
  "related matches"? 3. Click a link to `http://127.0.0.1:<port>/onepager` from an e-mail or a document: does LODESTAR open? (It
  must; a link to anything else of LODESTAR's should now be refused.)

## UNVERIFIED after the revision
Windows (the bind; SO_EXCLUSIVEADDRUSE's constant there); a real foreign page's `window.open` headers (probes forge them); the S
upload/queue race (read only); the picker on the SSI pair; A1 against `test_lodestar_bounds.py`; the print checks in a browser; that the
lead's carry-in of G1 merges clean (no file shared, but S/P2 re-edit P1's studio file in later groups).
