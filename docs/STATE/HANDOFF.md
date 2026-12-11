# Handoff — 2026-12-11 (LAW 1, the POLARIS print hotfix: at the print dialog's Margins "None" / "Minimum" sheets 2..n-1 of every multi-sheet POLARIS page printed with NO marking; now every sheet is marked at every margin — the bars are also fixed boxes in print with room on every sheet, the page prints from its top, a full-screen chart and the screen's Size stay off the paper, a selection is cleared · ADR-0568 · v1.0.319)

> **Next-session card (ADR-0564), for the next session on `main`:** model **Opus 5.5** (Fable 5.2's week is spent
> until 2026-12-17 05:00Z) · effort **high** · Ultracode **off** for a single fix, **on** for a build stage. Why:
> ADR-0564's routing; a LAW 1 or NUMBERS stage gets a Fable second verifier again only after the reset.

> Written by the close-out builder of session 17 (lead A183) in a worktree at `main` @ `a6e81648`; the lead commits
> on `claude/gallant-carson-8qzjsc` and opens the draft pull request. CI's result is read off that pull request's
> checks, never off this file. The archive's top section is ADR-0567's (verbatim).

STATUS (current) — Highest ADR on disk **ADR-0568**. Version **1.0.319** (the wheel and the nine installers rebuilt,
`SF_MPXJ_REF` = 163d1942…). Whether any of this is on `main` is read off `main`'s TREE, never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

## What landed (ADR-0568; amendments to ADR-0565 and ADR-0566)

- **The defect (measured, real dialog, Chromium 158):** at Margins **None** ADR-0565's margin boxes sit off the paper:
  `/help` printed sheets 2-22 of 23 (Letter) with no marking; at **Minimum + "Headers and footers"** the top marking
  was lost on sheets 2..24. Four more states printed unmarked sheets: the screen's **Size** above 100 % (the remedy
  without rule Z lost "CUI" at 175 %, guarded sheet included), a chart in **full screen** (every sheet at None, on
  `main` too), a page **scrolled down** at print time (Chromium clips the fixed layer's foot by a band that grows with
  the scroll offset: `/analysis` scrolled 1380 px lost the bottom line on 12 of 12 sheets), and **"Selection only"**.
- **The remedy:** `base.css` rules H (telemetry dock off the paper), F (a full-screen element not printed), Z
  (`html{zoom:1!important}`), B / T / U (the two bars fixed, 2vw, black on white, inset 2.6vw), R (7vw room on every
  sheet, `box-decoration-break:clone`, not on `body.op-paged`), G in ADR-0566's block (guarded: bars in the flow);
  `chartframe.js` leaves full screen on `beforeprint`; `printguard.js` scrolls to 0,0 on `beforeprint` (and back on
  `afterprint`) and clears the selection.
- **CI:** job `print-marking` runs ONLY the two print modules, in `check`'s needs; a skip fails it; it needs **211
  PASSED** (raise that floor — in `ci.yml` AND `MIN_PASSED` of `tests/guards/test_print_marking_ci_wiring.py` —
  whenever the modules gain tests). No `if:` on the job, its steps or `check` (R-128). **A red `print-marking` leaves
  `check` SKIPPED, and GitHub counts a skipped required check as passing: the merge waits on the lead reading every
  context** (ADR-0564), not on GitHub. The session-close skill's §8 lists twelve contexts (R-118).
- **Verified:** design and two attacks, builder, a Fable first verifier, an OPUS second verifier (Fable spent at
  ~13:01Z, R-128 — ADR-0564's routing not met on that one step), each loop fixed and re-verified (HOT-RV2: PASS).
  CI runs the injected-margin `page.pdf` simulation (faithful sheet for sheet in Chromium 158 for a page printed from
  its top); the headed real dialog ran on the build machine only; `page.pdf` never shows the scroll clip, so the
  scroll / selection / full-screen-exit witnesses read the event. The gate and the trial merge into #738: SESSION-LOG.

## The operator's workaround — KEEP until this pull request is merged

Print POLARIS pages with Margins **"Default"**, the page **Size at 100 %**, **no chart in full screen**, the page
**scrolled to the TOP**, and **never "Selection only"**.

## Disclosed / UNVERIFIED (ADR-0568 "Deliberately NOT done")

- Rule Z's cost: what a script drew at the screen's Size keeps it (timeline tick labels at 175 %); a page wider than
  the sheet at 100 % (`/standards`' "Source" column, `/sra`'s header) needs the dialog's **Scale**, not the Size menu.
- Q7: `position:fixed!important` holds one shape only (an unlayered type-only `position` rule); the list of shapes it
  does not hold is in ADR-0568; none is shipped.
- Scripting off + "Selection only" (expected to stand); the scroll clip's trigger; a horizontal scroll; the `.cf-max`
  frame's first line under the top bar; the half-cut margin-box line at None (pre-existing); Chromium other than 158
  (CI installed 159 on 2026-12-10, playwright unpinned); Firefox / Safari / Edge; a physical printer; a live runner.

## Carried forward

- After this merges: **#738 merges `main`** (the trial merge is in SESSION-LOG), then the operator's workaround can go.
- LODESTAR #738's own owed items stand in its rulings (R-132 / R-135 first: name the converter used and never shade
  silently on a conversion with no work blocks).

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
