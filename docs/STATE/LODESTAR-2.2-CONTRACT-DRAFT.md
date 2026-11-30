# LODESTAR 2.2 — the lead's contract (DRAFT, durable copy; the close-out folds this into ADR-0545 and deletes this file)

> Session 2026-11-30. Recon and attack reports lived in the session scratchpad; the decisive findings are in the AMENDMENTS below.


Operator request 2026-11-30 (Compare template attached: A Swimlane Name, B Task, C Start, D Finish, E Complete):
(1) swimlane names NEVER abbreviated; (2) every task shows BOTH start and finish of the most recent schedule,
variance prior→current goes in the Change Summary; (3) template gains "Unique ID" after column A, lists are
matched by Unique ID regardless of row order, a differing name draws the CURRENT name and the change is noted in
the change log; (4) nothing flows off the page, nothing overlaps.
Recon (full reader reports, file:line evidence): <scratchpad>/recon/R1-intake.md, R2-compare.md, R3-layout.md,
R4-painters.md, R5-session.md, R6-pins.md. One layout, five painters (lodestar_slide.js, onepager.js,
onepager_compare.js, reports/pptx.py, reports/pdf.py); Polaris² shares every module.

## D1 — template and reader
- TEMPLATE_HEADER = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"); TEMPLATE_ROWS and
  EXAMPLE_PRIOR_ROWS carry Unique IDs (same task = same ID in the example pair). _TEMPLATE_HEAD follows.
  ONEPAGER_COLUMNS 5 → 6.
- A Unique-ID column is read when (a) row 1 is a header whose column-B cell, folded to letters/digits, is one of
  uniqueid | uid | id | taskid | activityid, or (b) there is no such header and for every content row column C does
  not read as a date while column D does (the legacy read would fail on every row). Then every legacy column sits one
  to the right (works for both START_FINISH and DATE_STATUS). Legacy 5-column lists read exactly as today.
- OnePagerItem gains `uid: str = ""` AFTER `key`. A UID is the cell's text, trimmed; a whole number prints without
  ".0"; it is compared casefolded with whitespace collapsed. A UID repeated inside one list: the first row keeps it,
  later rows lose it (matched by name) and a problem names both rows. Rows with a blank UID in a UID list are named in
  one note. OnePagerDoc gains `uid_column: str = ""` (the letter, "B", when read).
- Link keys: an item WITH a uid gets key = sha256("uid\x1f" + folded uid)[:16]; items without keep today's key.
  item_ident stays the 4-tuple (arity unchanged). A 2.1 record (5-wide rows) must restore byte-equal as today.
- Session record: rows are stored as read (6 wide for a UID list) and restore must yield a doc EQUAL to the exported
  one for a UID list with and without its header row. FORMAT → 2; the reader accepts 1 and 2; the Excel carrier goes
  through the same format check.

## D2 — matching
- Both lists carry a UID column: items pair by UID whatever their swimlane, name or row. Items WITH a uid and no
  partner are NEW / REMOVED (never name-matched). Items without a uid (both sides) go through today's name rule among
  themselves. Exactly one list carries UIDs: today's name rule for everything + a note saying so.
- CompareRow gains, after `key`: `uid=""`, `prior_name=""` (set when a UID pair's names differ beyond
  case/spacing/twins), `prior_lane=""` (set when the swimlane keys differ; the row is drawn in the CURRENT swimlane).
  Matched rows carry the CURRENT name and lane. Date statuses are unchanged. LaneSummary gains `renamed`, `rehomed`.
  _collapse groups on uid too. The "spelling twin" note must not fire for a rename; the swimlane-move note states the
  move for a UID pair instead of REMOVED + NEW.

## D3 — change log, and where variance is written
- `change_log(doc)` → one entry per row that is not plain unchanged: uid, swimlane, name, and sentences:
  `finish +48 cal d (3/28/28 to 5/15/28)`, `start −5 cal d (…)`, `moved +46 cal d (…)` for a milestone,
  `renamed (was “Old name”)`, `swimlane was “Old”`, `new`, `removed`. No arrow glyphs (not in the mono subset).
- The per-item delta run leaves the slide's labels (PlacedCompare.delta = "" for schedule rows; risks keep theirs).
  The ghost and move connector stay. Legend wording follows.
- CHANGE SUMMARY box per swimlane = the counts line + one line per change-log entry of that swimlane, largest
  |finish delta| first, e.g. `Boots 2: finish +48 cal d`, `CDR: moved +46 cal d`, `New name (was “Old”)`.
  Lines wrap at the box width (never cut); sizes 6.0 down to SUMMARY_MIN 3.2; when not every line fits at 3.2 the box
  shows the lines that fit and a last line `+N more in the change log` — never an ellipsis.
- Excel export: "Compared items" gains Unique ID, Prior name, Prior swimlane; a new "Change log" table follows it.
  Studio DATA drawer and the Polaris² compare page list the change log on screen.

## D4 — labels
- Activity (start ≠ finish): `Name (m/d/yy – m/d/yy)`; milestone: `Name (m/d/yy)`. CURRENT dates; a REMOVED row
  shows its prior dates. Both slides (Timeline and Compare) use the rule.

## D5 — swimlane names whole (invariant L1)
For every lane: the lines joined by spaces ARE the full name (no "…", nothing dropped); every line's painted width ≤
the gutter's text width; lines × name_pt × 1.2 ≤ the band's height. Ladder: (1) largest size 12 → 6.0 in 0.5 steps,
any number of lines; (2) widen the gutter (today 14–108) in steps up to 210 pt — chart and everything right of it
shift, painters read the layout's fields; (3) size down to 4.5; (4) give the lane blank rows so its band is tall
enough; (5) break a word that is longer than a line (no mark added). Lane names are set in a heavier face: a width
factor measured for that face (not 0.52). Painters hold each line to its cell exactly as a backstop.

## D6 — page space (invariant P1: zero faults)
An INDEPENDENT oracle (tests only, not written by the layout's author): every text box inside the slide; no
text-on-text intersection; no label on a foreign glyph; lane names inside gutter and band; lanes above the legend.
Exempt by operator ruling (ADR-0543): logic-link shafts/heads/tags. Advisory, not a fault: the data-date line behind
a haloed label (labels prefer the side that does not cross it).
- Item/risk labels are never `clipped`: the slide's label size is capped so each label fits inside, right or left;
  if a label fits no side at 3.4 pt it wraps on word boundaries within the roomier side and takes the rows it needs.
- Capacity: rows that cannot be drawn at the emergency floor are NOT drawn; the layout names them (`left_off`), the
  subtitle counts them, the notices list them. Bands never pass the legend.
- Title steps down in size to fit one line; the subtitle wraps to two lines then steps down; the legend takes the
  rows it needs (zone grows upward, lanes shrink), its returned size is the size used; caption clears the legend.
- Proof: a seeded population (operator's template, long swimlane names, one-word names, dense lists, many lanes,
  renames, long file names) through the oracle on the model AND measured boxes in Chromium on LODESTAR's slide, with
  mutation twins (the 2-line cap restored; the label cap removed) red by name; poppler for the PDF.

## D7 — close-out
LODESTAR 2.2.0, pyproject 1.0.300, ADR-0545, README / USER-GUIDE 12c / DESIGN-SYSTEM 7c / studio copy / COLUMNS_HELP
/ _RULES; pyz rebuilt; wheel + nine installers rebuilt LAST; state docs rotated; three digests re-derived on purpose.

## Assumptions to attack (A1–A12) — see the attack workflow.

# AMENDMENTS after the QC-3 attack (these OVERRIDE the text above; full verdicts: recon/attack-A1.json, attack-A2.json, …)
- [A1 partly refuted] Blank the variance in `_label_for` (onepager_compare.py ~:753), not on PlacedCompare; risk rows
  keep their run and pptx.py ~:1353 must read `p.impact or p.delta` as pdf.py ~:1144 does. Legend labels, the two
  read-me literals (pptx.py ~:1490, pdf.py ~:1237 — they also say "col. D" where the slide says column E: fix the
  letter for both layouts) and the Polaris² explainer copy change; the test guard that asserts `.opc-delta` /
  `.lss-delta` texts is re-aimed at the CHANGE SUMMARY lines with a non-zero count assert.
- [A5 partly refuted] The painters carry no gutter literal, but ~28 layout sites use module constants: thread a
  per-layout chart-left / gutter edge through them and choose the gutter BEFORE packing (or in a re-pack loop), not
  after fit_rows. Width model for swimlane names and item labels: a per-glyph advance table for IBM Plex Sans 600 and
  400 (as pdf.py has for Helvetica) × ~1.002 — a single constant is only safe near 0.95 em for names.
- [A12 held] A wrapped item label needs a new `lines` field read by every painter.
- [A2 partly refuted] Rule (a) ALSO requires that header C is not a date word and no content row's column C reads as a
  date. Rule (b) is DROPPED: a header-less sheet whose legacy read fails on every row gets a sentence naming the
  remedy (add the header row / download the template).
- [A3 partly refuted] The alt-text (stripped deck) fallback: add the uid to the item alt text and write six cells, or
  keep that fallback five-wide — decide on purpose and pin the stripped-deck restore of a UID list with a test.
- [A4 partly refuted] A uid-keyed item must ALSO answer to its 2.1 name key in rebind. The xlsx format check lives in
  restore_export (not payload_from_sheets). README says a 2.1 program opens a 2.2 Excel export as an empty slide.
- [A11 REFUTED → D2 rewritten] (1) exact duplicate rows collapse first; (2) a UID repeated inside one list identifies
  NONE of its rows (all of them fall to the name rule; a problem names the rows); (3) after the UID pass EVERY
  leftover goes through today's name rule, except that two rows that BOTH carry a usable id never pair by name;
  (4) "the list carries UIDs" means at least one id was read; (5) the uid is folded like names (typographic twins,
  case, whitespace), digits-only ids drop leading zeros, float artefacts print in shortest form; (6) a notice when
  most UID pairs changed name (the column probably holds something else).
- [A7 REFUTED → D6 labels rewritten] No slide-wide label cap. Placement order per item: right of the shape, left of
  it, INSIDE the bar (any bar, matched/complete/thin included — verify the inside fit too), else a row of its own
  inside the chart directly under its shape (always fits: 113 chars at 3.4 pt = 200 pt < the chart). A label may carry
  wrapped `lines` (new field, read by every painter). `clipped` must never be set; delete the flag's last use.
- [A6 partly refuted → D5] Blank rows are zero-sum: grant one only while Σrows × 3.6 ≤ the lanes' height; otherwise
  the lane goes to capacity (name lines count as rows). Try 4.5 pt BEFORE widening the gutter to its cap.
- [A8 partly refuted → capacity] Capacity is ROWS (and legend rows are inside the sum). `left_off` is a sheet-order
  suffix, whole swimlanes included, found by a trial layout in ONE shared helper and passed through the window's
  (view, omitted) channel with its own reason; the subtitle counts it; names go to the notices AND into the exported
  deck's notes / the PDF's text; left-off rows always stay in the session record and in every table.
- [A10 partly refuted → summary box] A one-line form exists: counts and `+N in the change log` on the same line; a
  token longer than a line breaks. Box order: renames and swimlane moves FIRST, then by |finish delta|; a rename line
  is never among the lines dropped. The counts line keeps `worst slip`. The Change log table is the complete record.
- [critic 1d] ANY difference between a UID pair's two name cells is logged: `renamed (was “…”)`, or
  `respelled (was “…”)` when only case / spacing / dash-quote style differs.
- [critic 1f] The data-date line is painted OVER labels today. The layout returns `today_gaps` (y-spans where the line
  would cross a label); every painter breaks the line there; the oracle counts line-on-label as a FAULT.
- [critic 1h] D5 holds on every surface: web/onepager.py option_label (the link picker, used by both programs) never
  cuts the swimlane part. Widths come from committed per-glyph advance tables (Plex Sans 400/600; Helvetica(-Bold) for
  the PDF; the larger wins where one layout feeds several faces).
- [critic 3a] The PowerPoint alt-text record gains uid, prior_name, prior_lane; _payload_from_deck writes UID rows;
  the partial-restore sentence names what alt text cannot carry.
- [critic 3b] Proof covers ALL painters: LODESTAR's slide and both Polaris² pages measured in Chromium, the .pptx via
  LibreOffice → PDF → poppler boxes, the PDF via poppler. A <text> bbox is 1.25–1.45 em tall while line pitch is
  1.2/1.25 em: the oracle uses ink boxes (width measured, height = the em box), or it is red on the pristine slide for
  the wrong reason. New browser tests carry no skip branch; python playwright is installed before the gate.
- [critic 3c] FORMAT 2 is written only when a list carries uid_column, else 1; the wrong-format test moves to 3.
  D7 also covers web/i18n.py, LESSONS-LEARNED, NEXT-SESSION-PROMPT, and the stale "PowerPoint is unverified" copy
  (lodestar/README.md, lodestar_studio.py — the operator verified it 2026-10-02).
- [legend, title] The legend's returned size IS the size its positions used (bug at onepager.py ~:1497-1512,
  onepager_compare.py ~:1187-1202). The title (LODESTAR's default Compare title is built from two file names — 148
  chars measured, right edge x=1228) steps down and then wraps inside its zone; nothing is cut.
## D8 — what the operator will see change (say it in the ADR and the PR)
Column letters one to the right for a UID list (legend "Complete (column F)", subtitle, upload option, tour); the red
variance run gone from labels, legend rewording; labels with two dates; swimlane column possibly wider; long lists
leaving rows off by name; the data-date line broken behind labels; a Change log table; renames shown as one item.
## FLAGS for the operator (one constant each, cheap to reverse)
F1 variance run off the labels (LABEL_VARIANCE = False) · F2 a milestone shows one date (MILESTONE_BOTH_DATES =
False) · F3 the Timeline slide takes the two-date label too · F4 rows left off by name at capacity (vs refusing the
slide) · F5 logic-link shafts/heads/tags stay exempt from no-overlap pending confirmation (the oracle reports them).
