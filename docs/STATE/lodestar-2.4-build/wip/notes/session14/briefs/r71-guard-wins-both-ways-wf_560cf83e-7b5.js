export const meta = {
  name: 'r71-guard-wins-both-ways',
  description: 'R-71: the ADR-0566 guard hide rule also wins over page print CSS (layer + id-boosted copy) on #757, then an independent LAW 1 re-verify of R-70 + R-71 incl. the #738 deck case',
  phases: [
    { title: 'Fix', detail: 'Opus builder continues in wt757fix: hide rule hardened, hostile force-show tests red-first, docs, wheel/installers' },
    { title: 'Re-verify', detail: 'independent Opus verifier over R-70 + R-71: teeth, deck case, Chromium unchanged, screen, docs true' },
  ],
}

const S = '/tmp/claude-0/s/911154978035/scratchpad'
const W = S + '/wt757fix'

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['DONE', 'STOP'] },
    changed_files: { type: 'array', items: { type: 'string' } },
    mechanism: { type: 'string' },
    red_first: { type: 'string' },
    green: { type: 'string' },
    gate: { type: 'string' },
    wheel_and_installers: { type: 'string' },
    docs: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['status', 'changed_files', 'mechanism', 'red_first', 'green', 'gate', 'wheel_and_installers', 'docs', 'unverified', 'lead_ruling_needed'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'FAIL'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          kind: { type: 'string', enum: ['PRODUCT', 'TEETH', 'TEXT'] },
          what: { type: 'string' },
          evidence: { type: 'string' },
        },
        required: ['kind', 'what', 'evidence'],
      },
    },
    deck_case: { type: 'string' },
    chromium_unchanged: { type: 'string' },
    teeth: { type: 'string' },
    screen: { type: 'string' },
    docs_true: { type: 'string' },
    gate_rerun: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['verdict', 'findings', 'deck_case', 'chromium_unchanged', 'teeth', 'screen', 'docs_true', 'gate_rerun', 'unverified', 'lead_ruling_needed'],
}

const COMMON = `REPO RULES: CLAUDE.md binds you, above all QC-1 (red before green, mutation teeth, never mutate the instrument), QC-2, QC-3 and LAW 1 (CUI). Times in notes: UTC.
ENVIRONMENT: venv ${S}/venv (Python 3.13, Playwright 1.63.0, Chromium 158, 'build'). Its editable install points at another tree, so ALWAYS run with PYTHONPATH=<tree you measure>/src and print schedule_forensics.__file__ once per run. Browser tests launch Chromium through tests/web/browser_chrome.py chrome_kwargs(). No tool call may block longer than about 4 minutes: long suites run in the background with output on disk, polled. Never commit, push or touch GitHub.

WHERE THINGS STAND:
- Pull request #757 (branch claude/polaris-print-guard-non-chromium, pushed head d54ec39e, ADR-0566, v1.0.318, NOT merged): static/printguard.js sets html.sf-print-marks only for a "Chromium" brand >= 131 in navigator.userAgentData.brands; base.css's ADR-0566 @media print block, without that class, hides every body child but the two .cui-banner bars and the .sf-print-guard notice (html:not(.sf-print-marks) body>*:not(.cui-banner):not(.sf-print-guard){display:none!important}, specificity 0,2,2) so a browser not shown to be Chromium prints ONE sheet: both bars and the notice.
- R-70 (lead ruling, DONE by the first fixer, UNCOMMITTED in W = ${W}; its notes: ${S}/fix757/FIX-NOTES.md): the guard FORCES the bars and the notice: an unlayered rule with an id inside :not() (html:not(.sf-print-marks):not(#sf-print-guard) body>.cui-banner / body>.sf-print-guard {display:block!important}, specificity 1,2,2) PLUS the same rule without the id inside @layer sf-print-guard{...} (an !important declaration in a layer beats every unlayered !important one, whatever its specificity; a browser that does not parse @layer drops that block, so the unlayered copy stays). Found by a verifier: on a trial merge with pull request #738, #738's deck rule @media print{ body.op-paged>:not(.op-print-pages){display:none!important} } hid both bars, so a non-Chromium print of the One-Pager deck was ONE sheet holding only the notice — unmarked in a browser without @page margin boxes. Module tests 40 -> 66; red 18/18 by name on d54ec39e's base.css.
- THE CONVERSE (measured by the first fixer, latent: no shipped stylesheet has such a rule, on main or in #738): a page print rule that FORCES a body child displayed beats the guard's hide rule when its specificity is higher — :root:not(#sf-a) body>main{display:block!important} under NOT_CHROMIUM ("delete Navigator.prototype.userAgentData;") printed /help as 21 sheets ("prints 21 sheets, not one"): the middle sheets unmarked where margin boxes are not painted.
- R-71 (the lead's ruling): (a) the first fixer's re-aim of the twin helper _bars_hidden_too (it now also removes the force rules; its assert unchanged) is ACCEPTED — the old mutant became equivalent under the fixed CSS (the force rule re-displays the bars), and a twin must mutate what the product relies on. (b) The converse is closed in #757 NOW, by the same mechanism: the guard's hide rule gets an id-boosted unlayered copy and the same hide rule inside @layer sf-print-guard. OUTSIDE the class, disclosed and NOT to be fixed: a page hiding the bars by visibility / opacity / an inline style="...!important" / an !important rule in an earlier-declared page cascade layer (no @layer exists in src/ apart from the guard's).`

const FIX_BRIEF = `${COMMON}

YOU ARE THE FIXER for R-71 (b). Continue in W = ${W} on top of the first fixer's uncommitted R-70 change (read ${S}/fix757/FIX-NOTES.md and git -C ${W} diff first). Leave everything UNCOMMITTED in W. Notes: append an "R-71" section to ${S}/fix757/FIX-NOTES.md as you go.
1. RED FIRST on W as it stands now: a hostile FORCE-SHOW print stylesheet added after every page stylesheet (the module's _hostile() / adoptedStyleSheets helper style) of two shapes — a class-only one (e.g. body>main{display:block!important} plus a body-child-generic one such as body>:not(.sf-print-guard):not(.cui-banner){display:block!important}) and a two-id one (e.g. :root:not(#sf-a):not(#sf-b) body>main{display:block!important}) — on /help, /launch and /onepager (no slides on main), Letter and A4, under NOT_CHROMIUM: judge with the module's _guard_faults; record which shapes are red BY NAME now (the two-id shape is expected red: "prints N sheets, not one"; say what the class-only shapes give). Each hostile rule must be shown to APPLY (the helper's own check that it changes a computed display under print media) so an unapplied rule cannot pass.
2. The change, in base.css's ADR-0566 block only: an id-boosted unlayered copy of the hide rule and the hide rule inside @layer sf-print-guard (one layer block holding the force rules and the hide rule is fine). Keep the screen, printguard.js and Chromium's print with the guard lifted untouched; keep the module's "2 top-level sf-print rules" style census true or re-derive it with a dated reason if it changes (a pin that fires on a legitimate change is re-derived, never deleted).
3. Tests in tests/web/test_print_guard_non_chromium_browser.py (never delete or weaken an existing assert): the force-show class test (pages x shapes x Letter/A4) green; mutation twins red by name in the suite: the layered hide rule removed (two-id shape red), the unlayered id-boosted hide copy removed with @layer stripped (two-id... state precisely which shape each twin turns red). Count the module before and after.
4. Gate on W: ruff check . ; ruff format --check . ; python -m mypy src/ ; bandit -q -r src ; node --check on every static/*.js ; the whole module ; tests/web/test_cui_marking_every_sheet_browser.py ; tests/test_state_docs.py tests/test_standing_rules.py tests/guards/test_intake_manifest.py tests/web/test_axis_titles.py tests/web/test_i18n.py tests/web/test_monolith_split_contract.py tests/lodestar/test_lodestar_pyz.py ; python tools/lodestar/build_lodestar.py --check.
5. Documents (version STAYS 1.0.318; HANDOFF.md is updated in place, never rotated): extend ADR-0566's "Amended 2026-12-09 (R-70)" section (or add "R-71" beneath it) with the converse, the fix, red/green; make HANDOFF.md's current section, SESSION-LOG.md's ADR-0566 entry, LESSONS-LEARNED's R-70 entry and NEXT-SESSION-PROMPT's ADR-0566 block TRUE of the final tree (the test count, the latent converse is now CLOSED, the out-of-class limits disclosed). No "@@" markers; write only what you measured.
6. LAST, after the last src/ edit: python -m build --wheel --outdir ${S}/fix757/dist71 ; SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a python tools/installer/build_installers.py ${S}/fix757/dist71/schedule_forensics-1.0.318-py3-none-any.whl (from W) ; then tests/installer/ (the lockstep). Leave nothing untracked in W (build/ and *.egg-info are ignored).
STOP RULE: anything beyond R-71 (b) — return status STOP and name it in lead_ruling_needed; otherwise leave lead_ruling_needed EMPTY.`

const VERIFY_BRIEF = (fix) => `${COMMON}

YOU ARE THE INDEPENDENT LAW 1 RE-VERIFIER for R-70 + R-71 (ADR-0564: a fix that touches src/ or a LAW guard is re-verified on Opus). The fixers worked in W = ${W}; their change is UNCOMMITTED there (git -C ${W} diff against d54ec39e). NEVER WRITE INTO W, never into ${S}/wt738trial: copy any tree you mutate into ${S}/verify757/ (notes: ${S}/verify757/VERIFY-NOTES.md as you go).

The R-71 fixer's report (testimony, not evidence — re-measure what it claims):
${JSON.stringify(fix, null, 2)}

TRY TO REFUTE, each with an executable check:
1. THE DECK CASE (why R-70 exists): a scratch copy of the trial merge ${S}/wt738trial (commit f965d5e8 = #738 head 373495cb + #757 head d54ec39e; git -C ${S}/wt738trial worktree add --detach ${S}/verify757/T2 f965d5e8) with W's base.css copied in; re-run the deck probe of ${S}/pj-guard/ (probe.py, mech.py; pj-guard/NOTES.md says how): under NOT_CHROMIUM the One-Pager deck at K = 1, 2, 3, CUI and UNCLASSIFIED, console and jarvis, Letter and A4 prints ONE sheet with BOTH bars and the notice and nothing of the slides (#757's _guard_faults == []); the same probe on unfixed f965d5e8 is still red (bars missing) — red before green.
2. CHROMIUM UNCHANGED where the guard is lifted: main's pages (/help, /onepager, /launch at least) on W vs d54ec39e, and the deck on T2 vs f965d5e8 — same sheet count, sizes and per-sheet text (freeze /api/system as #757's module does).
3. TEETH: run the new tests against d54ec39e's base.css (red by name expected) and against W's base.css minus the R-71 change (the force-show two-id shape red by name expected); mutate the final CSS in a scratch copy — each force rule removed, each hide rule (unlayered id copy / layered) removed, !important dropped, the id dropped from the unlayered copies, the @layer block stripped — and report which mutants the SUITE turns red by name and which survive (a survivor that the product shows to be equivalent, e.g. the unlayered copy removed while @layer is parsed, is EQUIVALENT in Chromium: say so and say what twin covers it).
4. SCREEN unchanged in all four themes (console, daylight, apollo, jarvis): the notice never on screen, the bars as before.
5. DOCUMENTS TRUE: every number and claim in ADR-0566's amendment, HANDOFF.md, SESSION-LOG.md, LESSONS-LEARNED.md and NEXT-SESSION-PROMPT.md matches what you measure; the version is 1.0.318; no "@@" marker; the HANDOFF still has exactly one "# (prior)" heading and stays under 64 KB.
6. GATE re-run on W (PYTHONPATH=${W}/src): ruff check . / format --check . / mypy src/ / bandit / node --check; the module; ADR-0565's module; tests/installer/ (the nine installers must embed THIS tree: the lockstep pin); state docs; standing rules.
Class findings PRODUCT / TEETH / TEXT. Verdict FAIL on any PRODUCT finding or any LAW 1 TEETH survivor that is not shown equivalent; set lead_ruling_needed then (else leave it EMPTY).`

phase('Fix')
const fix = await agent(FIX_BRIEF, { label: 'R71-fix', phase: 'Fix', schema: FIX_SCHEMA, effort: 'high' })
if (!fix) return { error: 'fixer returned nothing' }
if (fix.status !== 'DONE' || (fix.lead_ruling_needed && fix.lead_ruling_needed.trim())) {
  return { stopped_at: 'Fix', fix }
}
phase('Re-verify')
const v = await agent(VERIFY_BRIEF(fix), { label: 'R70-71-verify', phase: 'Re-verify', schema: VERIFY_SCHEMA, effort: 'high' })
return { fix, verify: v }
