export const meta = {
  name: 'r70-guard-forces-bars',
  description: 'R-70: the ADR-0566 print guard forces its two marking bars and notice in guard mode (fix on #757), then an independent LAW 1 re-verify incl. the #738 deck case',
  phases: [
    { title: 'Fix', detail: 'Opus builder in wt757fix: CSS force rule + class-level red-first test + docs + wheel/installers' },
    { title: 'Re-verify', detail: 'independent Opus verifier: teeth, deck case, Chromium unchanged, docs true' },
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
    docs_true: { type: 'string' },
    gate_rerun: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['verdict', 'findings', 'deck_case', 'chromium_unchanged', 'teeth', 'docs_true', 'gate_rerun', 'unverified', 'lead_ruling_needed'],
}

const COMMON = `REPO RULES: CLAUDE.md binds you, above all QC-1 (red before green, mutation teeth, never mutate the instrument), QC-2 and QC-3, and LAW 1 (CUI). Times in notes: UTC.
ENVIRONMENT: venv ${S}/venv (Python 3.13, Playwright 1.63.0, Chromium 158, the 'build' module). Its editable install points at another tree, so ALWAYS run with PYTHONPATH=<the tree you measure>/src and print schedule_forensics.__file__ once per run to prove which tree you measured (PYTHONPATH wins over the editable path entry: verified by the lead). Browser tests launch Chromium through tests/web/browser_chrome.py chrome_kwargs(). No tool call may block longer than about 4 minutes: run long suites in the background with output on disk and poll. Never commit, push or touch GitHub.

BACKGROUND (verified by the lead and by a verifier, 2026-12-09):
- Pull request #757 (branch claude/polaris-print-guard-non-chromium, head d54ec39e, ADR-0566, v1.0.318, NOT merged) adds static/printguard.js (sets html.sf-print-marks only for a "Chromium" brand >= 131 in navigator.userAgentData.brands) and a base.css @media print block: without that class, html:not(.sf-print-marks) body>*:not(.cui-banner):not(.sf-print-guard){display:none!important} and the .sf-print-guard notice is display:block!important. Its contract (ADR-0566, HANDOFF): a browser not shown to be Chromium prints ONE sheet: the two in-flow marking bars (body>.cui-banner, top and bottom) and the notice.
- THE DEFECT (verifier Pj-guard-v, scratch evidence in ${S}/pj-guard/ — NOTES.md, mech.py, probe.py): the guard only EXCLUDES the bars from its own hide rule; it never FORCES them displayed. Pull request #738 (the LODESTAR 2.5 build, not on main) adds the One-Pager's slide sheets ("Pj") with app.css line 1340: @media print{ body.op-paged>:not(.op-print-pages){display:none!important} } (specificity 0,2,1). On a trial merge of #738 + #757 (${S}/wt738trial, commit f965d5e8 — DO NOT WRITE INTO IT), a NOT_CHROMIUM print (init script "delete Navigator.prototype.userAgentData;") of the One-Pager deck (K = 1, 2, 3) is ONE sheet holding ONLY the notice: both bars computed display:none. In a real Firefox / Safari (no @page margin boxes) that sheet carries NO marking. On main (59ca3053 + #757) no page's print CSS hides the bars (the lead's census of every shipped .css and every inline <style> in src/), so the defect is LATENT on main and LIVE with #738.
- THE LEAD'S RULING R-70: fix at the SOURCE, in the guard: in guard mode the two bars and the notice must be displayed whatever a page's own print CSS says. The CLASS is "a page print rule that hides body children, the bars included" — Pj's rule is one instance; body>*{display:none!important} and body.X>:not(.Y){display:none!important} are the same class.`

const FIX_BRIEF = `${COMMON}

YOU ARE THE FIXER (builder) for R-70. Work ONLY in W = ${W} (branch claude/polaris-print-guard-non-chromium checked out at d54ec39e). Leave your changes UNCOMMITTED in W (the lead commits). Keep running notes in ${S}/fix757/FIX-NOTES.md as you go (a container restart must not lose your state). Scratch files go under ${S}/fix757/.

DO:
1. QC-3 first: on W as it stands (d54ec39e), PROVE the defect class on main's own pages: serve a POLARIS page (/help, the boot screen /launch, /onepager) as the module tests/web/test_print_guard_non_chromium_browser.py does, under NOT_CHROMIUM, with a hostile print stylesheet added to the page (e.g. page.add_style_tag or a route that appends a <style>) of the shapes body>*{display:none!important} and body.X>:not(.Y){display:none!important} with the body given class X — and judge the paper with the module's own _guard_faults: it must report the missing bars BY NAME. That is your red.
2. The fix, in base.css's ADR-0566 block only: force the two body>.cui-banner bars (their natural display is block: base.css sets no display on .cui-banner) and keep the notice forced, in guard mode, so that a page print rule of the class above cannot hide them. Measure, do not assume, which mechanism wins in Chromium 158: a selector of higher specificity than such page rules, and/or a cascade layer (an !important declaration inside an @layer beats an unlayered !important one, whatever the specificity). If you use @layer, ALSO keep an unlayered force rule (a browser that does not parse @layer drops the whole block) and state Firefox / Safari @layer support as documentation, UNVERIFIED here. Do NOT change printguard.js's detection, the screen, or Chromium's print with the guard lifted.
3. Tests, in tests/web/test_print_guard_non_chromium_browser.py (keep every existing test; never weaken an assert): a class-level test — the hostile stylesheet of each shape, under NOT_CHROMIUM, on /help, /launch and /onepager (no slides on main), Letter and A4 — _guard_faults returns []. RED FIRST: show it fails BY NAME on d54ec39e's base.css (a scratch copy, never W), green on yours. Add a mutation twin to the suite: the force rule removed -> red by name. Count the module's tests before and after.
4. Gate on W (with PYTHONPATH=${W}/src): ruff check . ; ruff format --check . ; python -m mypy src/ ; bandit -q -r src (exit code) ; node --check on every src/schedule_forensics/web/static/*.js ; the whole module ; tests/web/test_cui_marking_every_sheet_browser.py ; tests/installer/ ; tests/test_state_docs.py tests/test_standing_rules.py tests/guards/test_intake_manifest.py tests/web/test_axis_titles.py tests/web/test_i18n.py tests/web/test_monolith_split_contract.py tests/lodestar/test_lodestar_pyz.py ; python tools/lodestar/build_lodestar.py --check (base.css is not a LODESTAR member: it must stay current).
5. Documents (same pull request, unreleased: the version STAYS 1.0.318; do NOT rotate HANDOFF.md): amend docs/adr/0566-*.md with a dated "Amended 2026-12-09 (R-70)" section (the defect, where it was found — a trial merge with #738's deck rule — the fix, red and green evidence); update HANDOFF.md's current section (What landed / What was measured / How it was verified) so it is TRUE of the final tree; append bullets to SESSION-LOG.md's ADR-0566 entry; add one lesson to LESSONS-LEARNED.md Part VIII (newest first: a new dated entry above the 2026-12-09 ADR-0566 one — a guard must FORCE what it relies on, not merely exempt it); update the ADR-0566 block of docs/STATE/NEXT-SESSION-PROMPT.md. No "@@" markers, no "pending" promises: write only what you measured.
6. LAST, after the last src/ edit: rebuild the wheel and the nine installers: python -m build --wheel --outdir ${S}/fix757/dist ; SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a python tools/installer/build_installers.py ${S}/fix757/dist/schedule_forensics-1.0.318-py3-none-any.whl (run from W; the pinned commit is in the object store). Then re-run tests/installer/ (the lockstep pin). build/ and *.egg-info are git-ignored: leave nothing else untracked in W.
STOP RULE: if the fix needs behaviour beyond this defect (e.g. touching printguard.js's detection, another page's CSS, or the screen), do not do it: return status STOP and name it in lead_ruling_needed.`

const VERIFY_BRIEF = (fix) => `${COMMON}

YOU ARE THE INDEPENDENT LAW 1 RE-VERIFIER for R-70. The fixer worked in W = ${W} and left its change UNCOMMITTED there (diff it against d54ec39e: git -C ${W} diff). NEVER WRITE INTO W, and never into ${S}/wt738trial: copy any tree you mutate into ${S}/verify757/ (create it; notes in ${S}/verify757/VERIFY-NOTES.md as you go).

The fixer's own report (testimony, NOT evidence — re-measure everything it claims):
${JSON.stringify(fix, null, 2)}

TRY TO REFUTE, each with an executable check:
1. THE DECK CASE (the reason R-70 exists): make a scratch copy of the trial merge tree ${S}/wt738trial (git -C ${S}/wt738trial worktree add or a git archive of f965d5e8 into ${S}/verify757/T2), apply the fixer's base.css change to it, and re-run the verifier's deck probe (${S}/pj-guard/probe.py and mech.py; read pj-guard/NOTES.md for how they were run): under NOT_CHROMIUM the One-Pager deck (K = 1, 2, 3; CUI and UNCLASSIFIED; console and jarvis; Letter and A4) must print ONE sheet with BOTH bars and the notice and nothing of the slides (#757's _guard_faults returns []). And the same probe on the unfixed trial f965d5e8 must still be red (the bars missing) — red before green.
2. CHROMIUM UNCHANGED where the guard is lifted: main's pages (/help, /onepager, /launch at least) on W vs d54ec39e, and the deck on T2 vs f965d5e8 — same sheets, same per-sheet text (freeze /api/system as #757's module does).
3. TEETH: the fixer's new test(s) on d54ec39e's base.css must fail BY NAME; then mutate the fix in a scratch copy — force rule removed; !important dropped; specificity lowered below 0,2,1; only the top bar forced; @layer only (if used) — each must go red by name in the suite or you report a TEETH survivor. Also a hostile rule of HIGHER specificity than the fix's selector: say whether it beats the fix (a limit to disclose, not necessarily a defect).
4. THE SCREEN unchanged in all four themes (the notice never on screen; the bars as before).
5. DOCUMENTS TRUE: every number and claim the fixer wrote into ADR-0566's amendment, HANDOFF.md, SESSION-LOG.md, LESSONS-LEARNED.md and NEXT-SESSION-PROMPT.md matches what you measure; the version is still 1.0.318; no "@@" marker.
6. GATE re-run on W (PYTHONPATH=${W}/src): statics, the module, ADR-0565's module, tests/installer/ (the lockstep: the installers must embed THIS tree), state docs, standing rules.
Class findings: PRODUCT (the product is wrong), TEETH (a check that cannot fail), TEXT (wording). Verdict FAIL if any PRODUCT finding or any LAW 1 TEETH survivor; set lead_ruling_needed then.`

phase('Fix')
const fix = await agent(FIX_BRIEF, { label: 'R70-fix', phase: 'Fix', schema: FIX_SCHEMA, effort: 'high' })
if (!fix) return { error: 'fixer returned nothing' }
if (fix.status !== 'DONE' || (fix.lead_ruling_needed && fix.lead_ruling_needed.trim())) {
  return { stopped_at: 'Fix', fix }
}
phase('Re-verify')
const v = await agent(VERIFY_BRIEF(fix), { label: 'R70-verify', phase: 'Re-verify', schema: VERIFY_SCHEMA, effort: 'high' })
return { fix, verify: v }
