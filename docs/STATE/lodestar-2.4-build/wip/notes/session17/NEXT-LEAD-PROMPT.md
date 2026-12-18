# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 as the lead. FABLE IS SPENT until 2026-12-17 05:00Z: every agent Opus (Sonnet for chores) until then; ADR-0564's
  Fable verifier is said in each ADR as NOT met. After the reset, a Fable second verifier of lane CONV is worth buying (it ran
  on Opus only). EFFORT high. Ultracode ON.
- FIRST: `get_session` (max_tokens 1,000,000 on 2026-12-11, settled). The repo must be ATTACHED WITH PUSH (add_repo access "push":
  auto mode refuses it until the operator says yes in chat). The repo is PUBLIC again (R-155): while it was private GitHub refused
  CI jobs for billing (R-154).

# STATE AT 2026-12-12 (A183's final hand-off; #738 head after lane RS + the lessons entries) — THIS FILE WINS over session16's
READ, in order: this file · `session17/LEAD-RULINGS-A183.md` WHOLE (R-137 … ; it wins over every brief) · `session17/S17-lead.md`
from its last entry up · `session16/LEAD-RULINGS-A182.md` for R-101 … R-136. Everything is testimony; the tree and the API are the truth.

## Where each piece is
- MAIN ad6bfebe = the POLARIS print hotfix MERGED (#759, ADR-0568, v1.0.319; R-145 the operator's OK). Codex review: no findings (R-148).
  The operator's POLARIS print workaround is RETIRED.
- #738 (`claude/nice-fermi-vwsjau`) head 72f02dd — ALL 12 CHECKS GREEN, mergeable clean, main merged in (13054b3). Carries:
  lane CONV (ace4c94: LODESTAR converts a .mpp only with the converter it was built with — sha256 pin of the 25 files the JVM
  loads — and names it on the card / Compare slot / console; R-132 … R-147), the deck strips' print ink from rule B's one rule
  (3af3cf2, R-149 / R-151), a test helper's /proc race (a55f57e, R-150).
- THE SECOND TEST BUILD: `session17/test-build/LODESTAR-2.5.0-TEST-CONV.zip` (LODESTAR.pyz + mpxj/; zip sha256 4ab3f8db…e248) —
  HANDED to the operator ~20:40Z 2026-12-11 with PowerShell steps (Get-FileHash, Expand-Archive, `py -3 LODESTAR.pyz`). OWED BY
  THEM: screenshots (console, card naming the converter, the notice listing 6997 / 5541 / 5540 / 5543, the deck in REAL PowerPoint).
  Their Java: Temurin 11 first on PATH + Zulu 22 (R-138: the install-root scan should pick Zulu 22 — UNVERIFIED on Windows).
- The backup branch `claude/a183-backup` (no PR) mirrors the notes; it can be deleted once this card is read.

## OWED NEXT (in order)
1. DONE (R-158 / R-159): the operator ran the second TEST build on Windows — the converter named on the console and the card; on the
   Large Test File 6997 / 5541 / 5540 / 5543 unshaded, four bars shaded; the deck read in real PowerPoint. R-138 (Java 11 -> Zulu 22
   by the scan) NOT exercised: their SF_JAVA pins Zulu 22 (R-157).
2. DONE (lane RS, R-160 … R-162): a page-only sentence when a RESTORED record carries done parts (default words, the operator's to
   change at close-out). A THIRD TEST build is NOT made for it: the next TEST build carries it.
3. NOT STARTED (unchanged from session16): lane P (LODESTAR print sheets + guard: `session15/lanep/DESIGN-P-v2.md`, R-100; take
   ADR-0568's lessons: scroll offset, fullscreen, Size, Selection only), lane R (E-08-F2, E-11-F1/F2, E-20-F1, R-110's D1/D2/H1/N3),
   DD (`session15/dd/DESIGN-DD-v2.md`, R-88), the TEETH / TEXT backlog (stage E; R-152's "no positive test reads rule B's ink"),
   then stage F (R-48): README / ADR sentences of CONV (DESIGN-v2 §6, README :486's SF_MPXJ_HOME advice is now wrong), the named
   limits (R-121 N1-N3, R-102, R-110 X1/P1/H2, R-139 (c)(d)(f), MPP8/9/12 unmeasured — the operator has none to date).
4. POLARIS item from main AFTER 2.5.0 (R-142): its importer has the same converter hole (M5) and setup.sh builds a Java-21-only class
   (Q12); the operator's installed POLARIS (AppData\Local\ScheduleForensics) holds the July converter — their figures from it are
   suspect until measured. Not urgent: POLARIS is paused (their words).
5. THE OPERATOR (2026-12-12): "Polaris won't open native .mpp files now." Likely: POLARIS takes JAVA_HOME's Java 11 without
   asking its version; the converter is Java 17 bytecode (R-156; UNVERIFIED on their machine — get the error text). Workaround:
   SF_JAVA = their Zulu 22 java.exe. Fix with the POLARIS item (ask each Java its version, as LODESTAR's bridge does).
   R-157: the operator set SF_JAVA to Zulu 22 — POLARIS opens .mpp again (cause confirmed). LODESTAR now takes Zulu by that pin too.

## LESSONS (three 2026-12-12 entries are IN LESSONS-LEARNED Part VIII; the rest below are for stage F's ADR)
- A trial merge runs BOTH sides' print / browser test files (R-149). - Marking a PR ready starts Codex: wait ~5 min (R-148).
- A twin relaxed for a new browser keeps its exact claim where it was measured (R-144). - A flaky test has a mechanism: find it
  (R-140 bytecode cache; R-150 /proc ESRCH). - "No runner, no steps" on a private repo can be billing (R-154).
- Times are written from `date -u`, never memory (R-139's slip, again).

## The operator
- Talk to them: open with "YOU DO:", times in ET, numbered yes / no questions with a default; PowerShell one command per block.
- LODESTAR is the priority; POLARIS is paused. They keep TEST-build decks (cleanup prompt for their Claude Desktop given, R-142).
