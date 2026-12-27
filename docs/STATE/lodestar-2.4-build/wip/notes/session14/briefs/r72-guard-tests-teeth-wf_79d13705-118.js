export const meta = {
  name: 'r72-guard-tests-teeth',
  description: 'R-72: tests+docs fix on #757 (the id in the unlayered force rule gets a product assert; /onepager class cases made order-independent; docs corrected), then an Opus re-verify against all verifier mutants',
  phases: [
    { title: 'Fix', detail: 'Sonnet fixer (ADR-0564: tests/docs only, anti-weakening) in wt757fix' },
    { title: 'Re-verify', detail: 'Opus re-verifier: every verifier mutant red by product name, determinism, docs true' },
  ],
}

const S = '/tmp/claude-0/s/911154978035/scratchpad'
const W = S + '/wt757fix'
const V = S + '/verify757'

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['DONE', 'STOP'] },
    changed_files: { type: 'array', items: { type: 'string' } },
    finding1: { type: 'string' },
    finding2: { type: 'string' },
    finding3: { type: 'string' },
    finding4_disclosed: { type: 'string' },
    mutants: { type: 'string' },
    asserts_changed: { type: 'string' },
    gate: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['status', 'changed_files', 'finding1', 'finding2', 'finding3', 'finding4_disclosed', 'mutants', 'asserts_changed', 'gate', 'unverified', 'lead_ruling_needed'],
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
    mutants: { type: 'string' },
    determinism: { type: 'string' },
    anti_weakening: { type: 'string' },
    docs_true: { type: 'string' },
    gate_rerun: { type: 'string' },
    unverified: { type: 'array', items: { type: 'string' } },
    lead_ruling_needed: { type: 'string' },
  },
  required: ['verdict', 'findings', 'mutants', 'determinism', 'anti_weakening', 'docs_true', 'gate_rerun', 'unverified', 'lead_ruling_needed'],
}

const COMMON = `REPO RULES: CLAUDE.md binds you (QC-1 red before green and mutation teeth, never mutate the instrument; QC-2; QC-3; LAW 1). ADR-0564's anti-weakening rule binds a tests/docs fix: no existing assert is deleted or changed without a note to the lead, and the verifier's red mutants must still go red.
ENVIRONMENT: venv ${S}/venv (Python 3.13, Playwright 1.63.0, Chromium 158). ALWAYS run with PYTHONPATH=<tree you measure>/src and print schedule_forensics.__file__ once per run. No tool call may block longer than about 4 minutes: long runs go to the background with output on disk, polled. Never commit, push or touch GitHub.

STATE: pull request #757 (ADR-0566, v1.0.318, the print guard: a browser not shown to be Chromium prints ONE sheet — both marking bars and a notice). Its branch is checked out in W = ${W} with the UNCOMMITTED R-70 + R-71 changes (base.css force rules and an id-boosted + layered hide rule; tests/web/test_print_guard_non_chromium_browser.py at 102 tests; ADR-0566 amended; HANDOFF / SESSION-LOG / LESSONS / NEXT-SESSION-PROMPT updated; nine installers rebuilt). History and evidence: ${S}/fix757/FIX-NOTES.md (the fixers), ${V}/VERIFY-NOTES.md (the verifier), ${V}/mut/<name>/ (the verifier's CSS mutants — each a tree whose base.css is mutated; read ${V}/scripts/mkmut.py and runmut.sh for how they were built and run), ${V}/out/ (its results).

THE VERIFIER'S FINDINGS ON R-70 + R-71 (verdict FAIL) and THE LEAD'S RULING R-72:
1. [TEETH, LAW 1 — FIX] The id ':not(#sf-print-guard)' in R-70's UNLAYERED force rule (html:not(.sf-print-marks):not(#sf-print-guard) body>.cui-banner / body>.sf-print-guard {display:block!important}) has no product assert: the no-layer twin test_without_the_layer_the_unlayered_force_still_holds uses only body>* (0,0,1) and body.X>:not(.Y) (0,2,1), both below the id-less rule (0,2,2). Measured by the verifier: with the @layer block stripped, the class-only hide shape ':root:not(.sf-a):not(.sf-b) body.sf-hostile>:not(.sf-hostile-keep){display:none!important}' (0,5,1) prints a sheet with no bars and no notice on the id-less mutant (${V}/mut/force-unlayered-no-id) and a clean sheet on the fix. RULING: add that shape (name it 'classes-out-rank-the-force') to HOSTILE and to test_without_the_layer_the_unlayered_force_still_holds (and to the R-70 class test if HOSTILE feeds it) — red BY PRODUCT NAME on the id-less mutant with @layer stripped, green on W.
2. [TEXT — FIX] ADR-0566's R-70 QC-3 row says 'an id in :not() lets an unlayered rule out-rank any class-only page rule' SURVIVED on evidence (body-children, body-class-keeps-one) that could not refute it. RULING: correct that row and the matching HANDOFF and SESSION-LOG R-70 bullets to name the check that does test the id (the new shape) and its measured result.
3. [TEETH — FIX] HOSTILE_PAGES' '/onepager' depends on test order: the module-scoped 'served' session keeps the date window the earlier '/onepager?empty-window' tests set, so in a WHOLE-MODULE run (how CI runs it) the R-70 / R-71 class tests' '/onepager' is the empty-window One-Pager (6 / 5 sheets on the mutants), while a selected run gives the default One-Pager (2 sheets). The docs report '/onepager prints 2 sheets, not one' without saying it was a selected run. RULING: make the class tests measure the page they name whatever the order (e.g. reset the One-Pager window before those cases through the same route the empty-window tests use to set it, or give them their own fresh session), then re-measure the /onepager figures in a WHOLE-MODULE run and make the docs say what was measured and how.
4. [TEETH, noise — DO NOT FIX, DISCLOSE] A locator helper that fails inside a playwright route handler surfaces as a Page.goto timeout and cascades 'Route.fulfill' errors into later, unrelated tests (the suite still fails closed; attribution after the first mismatch is noise). RULING: backlog; disclose it in HANDOFF.md's "Deliberately NOT done" with its measured effect and the costed fix (wrap the handlers, record the error, assert it by name).
src/ is NOT to change (so no wheel / installer rebuild). The version stays 1.0.318; HANDOFF.md is updated in place, never rotated.`

const FIX_BRIEF = `${COMMON}

YOU ARE THE R-72 FIXER (tests and docs only). Work only in W. FIRST copy the pre-R-72 versions of every file you will touch to ${S}/fix757/r72/pre/ (so the re-verifier can diff R-72 alone). Notes: ${S}/fix757/r72/R72-NOTES.md as you go.
Do findings 1, 2, 3 and the disclosure of 4 exactly as ruled. RED FIRST for 1: show the new case red BY PRODUCT NAME on ${V}/mut/force-unlayered-no-id (with @layer stripped, as the twin does) before calling it green on W. For 3: show the class tests' /onepager is the same page in a whole-module run and in a selected run (state how you proved it).
ANTI-WEAKENING: re-run the module against these verifier mutants and list, per mutant, the failing tests by name: d54-css, R70-css, force-unlayered-no-id, force-layered-removed, force-unlayered-removed, hide-idcopy-removed, hide-layered-removed, layer-stripped (use the verifier's runmut.sh / mkmut.py approach on copies; never write into ${V}/mut/ — copy what you need to ${S}/fix757/r72/). Every mutant that was red before must still be red; force-unlayered-no-id must now be red by a product fault name (not only a locator pin or a timeout).
GATE on W: ruff check . ; ruff format --check . ; the whole module (green) ; tests/test_state_docs.py tests/test_standing_rules.py ; python tools/lodestar/build_lodestar.py --check ; git -C ${W} diff --stat -- src/ must be IDENTICAL to before you started (src untouched).
Report every assert you changed (file:line, before -> after, why) in asserts_changed; "none" if none. STOP RULE: anything beyond R-72 -> status STOP + lead_ruling_needed; else leave lead_ruling_needed EMPTY.`

const VERIFY_BRIEF = (fix) => `${COMMON}

YOU ARE THE R-72 RE-VERIFIER (Opus: the module is a LAW 1 guard). NEVER WRITE INTO W or into ${V}/mut/: work on copies under ${S}/verify757/r72/ (notes: ${S}/verify757/r72/RV-NOTES.md). The R-72 diff alone = W's files vs ${S}/fix757/r72/pre/.

The fixer's report (testimony — re-measure it):
${JSON.stringify(fix, null, 2)}

CHECK, each executably:
1. MUTANTS: run the FINAL module against EVERY mutant in ${V}/mut/ (all of them, not a sample) and tabulate per mutant the failing tests by name and whether at least one fails by a PRODUCT fault name (a _guard_faults text such as 'no marking bar at the top of the sheet', 'prints N sheets, not one', 'no notice on the sheet') rather than only by a locator pin or a timeout. force-unlayered-no-id must now go red by product name. A mutant that survives must be shown EQUIVALENT (the product prints a correct sheet under every shape — use ${V}/scripts/product_matrix.py) or it is a finding.
2. DETERMINISM: the R-70 / R-71 class tests' /onepager measures the same page in the whole module and in a selected run (prove it: e.g. the page's own DOM marker or sheet count recorded in both runs); run the whole module twice.
3. ANTI-WEAKENING: diff the test file against the pre-R-72 copy: no existing assert deleted or loosened; every changed assert justified in the fixer's report.
4. DOCS TRUE: ADR-0566 (the R-70 QC-3 row on the id now names the check that tests it), HANDOFF.md (102 + new count; the /onepager figures say how they were measured; finding 4 disclosed with its measured effect), SESSION-LOG.md, LESSONS-LEARNED.md, NEXT-SESSION-PROMPT.md: every figure matches what you measure; version 1.0.318; exactly one '# (prior)' heading in HANDOFF.md, < 64 KB; no new '@@' marker.
5. GATE on W (PYTHONPATH=${W}/src): ruff check . ; ruff format --check . ; mypy src/ (cache in scratch) ; bandit -q -r src ; node --check static/*.js ; the module ; ADR-0565's module ; tests/installer/ (src untouched, so the lockstep must still pass) ; state docs ; standing rules.
Verdict FAIL on any PRODUCT finding or any LAW 1 TEETH survivor not shown equivalent (then set lead_ruling_needed); TEXT-only findings may PASS with them listed.`

phase('Fix')
const fix = await agent(FIX_BRIEF, { label: 'R72-fix', phase: 'Fix', schema: FIX_SCHEMA, model: 'sonnet', effort: 'high' })
if (!fix) return { error: 'fixer returned nothing' }
if (fix.status !== 'DONE' || (fix.lead_ruling_needed && fix.lead_ruling_needed.trim())) {
  return { stopped_at: 'Fix', fix }
}
phase('Re-verify')
const v = await agent(VERIFY_BRIEF(fix), { label: 'R72-verify', phase: 'Re-verify', schema: VERIFY_SCHEMA, effort: 'high' })
return { fix, verify: v }
