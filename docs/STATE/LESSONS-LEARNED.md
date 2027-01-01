# Lessons Learned — Schedule Manipulation Analysis Tool (POLARIS / SMAT)

> ## ⏱ STANDING RULE — UPDATE THIS LOG EVERY WORKING DAY
>
> This is the project's **living lessons-learned log**. It must be updated **daily** (every
> session that changes the codebase, and at least once per working day of active work).
> Append a dated entry to **Part VIII** at the moment you learn something — a bug that fought
> back, a fix that had to be reverted, a decision that paid off or backfired, a dead end, a
> parity surprise, a packaging or deployment gotcha, a process friction. Do **not** batch it
> for "later." The rule is mirrored in `CLAUDE.md` so every session sees it.
>
> Format for a daily entry: `### YYYY-MM-DD — <one-line headline>` then 2–8 tight bullets
> (what happened · what we tried · what worked / what didn't · the lesson). Keep the analytical
> sections (Parts I–VII) current too when a lesson generalizes — promote a recurring daily
> observation up into the relevant themed section.

**What this file is.** A single, durable, honest record of *everything we have done to date, what we
tried, and what did not work* — built as a retrospective across the full history: the original
build spec (`AUTONOMOUS-BUILD-PROMPT.md`), 271 ADRs (`docs/adr/0000–0270`), the ~7,200-line
`SESSION-LOG.md`, the ~5,700-line `HANDOFF-ARCHIVE.md`, four formal audits, and the current source
tree. It exists so a future engineer (human or agent) can learn from the road already travelled
without re-reading all of it, and so we can answer the standing question: **"knowing what we know
now, how would we build this better?"** (Part VI.)

*Created 2026-07-19. Owner: the lead engineer of record for the session. Companion docs:
`HANDOFF.md` (live status), `SESSION-LOG.md` (full history), `docs/adr/` (decisions).*

---

## Part I — Project snapshot (what this is)

**POLARIS** (*Program Oversight & Logic Analysis for Risk & Integrity of Schedules*) — a local,
offline, CUI-safe **forensic schedule-analysis** desktop tool. It ingests MS Project / Primavera
schedules, runs CPM + DCMA-14 / Acumen Fuse v8.11.0 / SSI / EVM parity metrics + manipulation-trend
detection + Schedule Risk Analysis, and serves an interactive, locally-rendered "Mission Ops" report
with a cited local-AI narrative.

| Dimension | Current state |
|---|---|
| **Version / scope** | v1.0.76; 271 ADRs (0000–0270); ~2,400+ tests; SCHEMA 2.8.0 |
| **Stack** | Python 3.11+/3.13, FastAPI, **std-lib-only I/O**, server-rendered HTML + Jinja |
| **Frontend** | ~58 **vendored, hand-written** vanilla-JS/CSS files (no framework, **no bundler**, no CDN); `node --check` only |
| **`.mpp` path** | Native `.mpp` → MSPDI via vendored **MPXJ (Java 17+)**, out-of-process, auto-discovered |
| **AI** | Local **Ollama** / OpenAI-compat, **loopback-only, fail-closed**; cloud never reached by default |
| **Packaging** | 9 one-file installers (3 RAM/GPU tiers × 3 OS families), wheel byte-locked to `src/` |
| **The two laws** | (1) **Data sovereignty** — nothing about a schedule ever leaves the machine; (2) **Fidelity over speed** — numbers must match the reference tools, gate-locked (`pytest -m parity`) |

**Module map:** `model/` (frozen pydantic, UID-keyed, integer working-minutes) → `engine/` (CPM +
~28 metric families + forensic layers) → `importers/` (mspdi/xer/json/mpp-mpxj) → `web/app.py` (the
entire UI in one ~15k-line file) → `exhibits/` (headless report pack) + `ai/` (narrative polish over
already-computed, cited figures).

---

## Part II — What we've built to date (capability inventory)

**The original build (sessions A1–A18, milestones M1–M17, → v1.0.0, 2026-06-05…10).** Greenfield
wipe → durable-state scaffold → domain model + units → MSPDI/XER importers → native `.mpp` via MPXJ →
CPM + float → **SSI driving-slack parity** → Acumen Schedule-Quality + DCMA-14 → EVM + change metrics →
consolidated **parity acceptance gate** (CI-wired) → DCMA audit + cited recommendations → version diff
+ manipulation trends → pluggable local AI + cited narrative → FastAPI web shell → dependency-free SVG
visuals + air-gap test → desktop launcher → docs/closeout. Declared **DONE** at ~645 tests / 32 ADRs.

**The post-"done" expansion (v1.0.0 → v1.0.76, 2026-06-10…07-19).** The tool then grew ~8× in ADRs
and ~4× in tests through continuous, operator-driven, one-PR-per-feature work:

- **Metric families:** CEI (+ variants), HMI, FEI/BRI, Float Ratio™, the 10-metric SEM family,
  Insufficient Detail™, Ribbon (Fuse-calibrated), on-time indices, Devaux DRAG — all validated
  against the NASA `.aft` "Bible" and Acumen exports.
- **Forensics:** version diff, manipulation signals, per-change counterfactual (`change_effects`),
  driving-path between two UIDs, CP-volatility (membership churn), Schedule Integrity page.
- **Risk/statistics:** Schedule Risk Analysis (seeded std-lib Monte-Carlo), unified risk register,
  SSI SRA (factor tables/OAT/5×5), schedule **margin** dashboard + NASA reserve sizing, credibility-
  weighted estimates, **JCL/FICSM** joint cost-&-schedule confidence, **correlation matrix +
  eigenvalue feasibility** (Gaussian copula).
- **Assessment:** NASA STAT / GAO-10 / SRA-readiness **scorecards**.
- **Views:** Trend (10+ versions), Bow Wave/CEI, Forecast (3 methods), Executive Briefing, Compare,
  Metric Workbench, Performance Summary, Standards & Execution Indices, Portfolio Manager.
- **Platform:** grouped ingestion + Portfolio, SQLite parse/summary cache, batch JVM, deep
  performance work (~10× cold `/performance`), MS-Project-faithful **saved filters/groups**,
  MS-Project-style Gantt everywhere, click-to-drill on every chart family, Excel round-trip templates.
- **Presentation:** the **"Mission Ops" 4-theme redesign** (console/daylight/apollo/jarvis) rolled out
  as a 12-chapter story spine, one page-shell per PR; POLARIS brand; role-selection front page; EN/ES/
  FR/DE/PT i18n; accessibility (focus/reduced-motion/non-color cues).
- **Compliance/deploy:** CUI pre-commit guard, net-egress guard, strict CSP (`script-src 'self'`),
  SEC-2/SEC-3 (Host allowlist + Fetch-Metadata CSRF gate), 9 installers with no-admin Java, self-
  diagnosing launcher, headless exhibit CLI.

---

## Part III — How the build was run (the method that *worked*)

The process discipline is the biggest success of this project and should be **kept** in any rebuild:

- **Git-as-memory, not chat-as-memory.** Every decision is an append-only **ADR**; every session
  writes a **HANDOFF** ("where we are / what's next") and a **SESSION-LOG** entry; a plan/RTM tracks
  requirements. This is what let a months-long autonomous build survive context compaction and
  resume cleanly across ~130 sessions. **Verdict: essential and non-negotiable.**
- **One milestone per session, stop early with margin.** Sized work to fit a session and triggered
  the end-of-session ritual proactively so a timeout could never lose an uncommitted decision.
- **Parity as a gate-locked acceptance test** (`pytest -m parity`). A strong, cheap invariant
  ("parity untouched" / "byte-identical") is what let the app grow ~10× while the engine stayed
  stable — nearly every UI/perf/importer change verified it was a no-op on the goldens.
- **"Fidelity over speed / never fabricate a number."** Repeatedly stopped bad fixes: composite
  scores and unreproducible residuals were **deferred or pinned-with-their-delta**, never guessed.
- **Verify-first, adversarial audits with a validating lead** (ADR-0240: "READ EVERYTHING, ASSUME
  NOTHING, VERIFY EVERYTHING; a mistaken fix is worse than the drift it chases"). Multi-agent audits
  found real, shippable defects *every time* — but their value came from the lead re-verifying each
  finding against code + executable tests, and recording the **refuted-vs-confirmed** split.
- **Turn every process failure into an executable guard.** The drift guard, the wheel↔source
  lockstep test, the metric-dictionary sync test, the `__version__`-from-metadata pin, the air-gap
  scanner — each was born from a real miss. Prose reminders decayed; tests didn't.

---

## Part IV — What we tried that did NOT work (by theme)

*The honest catalogue. Grouped by theme; each item is what was tried, why it failed, and how it
resolved. ADR/PR references are verifiable in-repo.*

### A. Parity & fidelity
- **Stale golden hid real bugs.** The committed `Project5` golden carried 37 stored-critical
  activities vs the authoritative file's 4, sustaining a phantom "High Float +1" residual and a
  cluster of §E change-metric residuals. Refreshing it forced a ~37-test re-baseline (ADR-0109/0112).
- **BEI was wrong twice.** ADR-0085 "fixed" BEI with a baseline filter + missing-baseline term; real
  Acumen output showed **both additions were wrong** and they were reverted (ADR-0089); the numerator
  was *still* subtly wrong (all-Normal vs baselined-**due**) and only corrected at ADR-0176 — the
  goldens had coincidentally matched all along.
- **Composite scores (SQ 88, DCMA 57/49) were never reproduced** — Acumen's weighting is unpublished;
  "reproducing them would be fabrication (Law 2)." Permanently deferred, not guessed.
- **The §E slip/erosion "research wall."** Naive "later finish" gave 99/100 vs golden 9/10 because
  the whole schedule rides a ~99-day data-date advance; several counts (SN04/06/07/09) proved
  **not reproducible from static MSPDI at all** — an artifact of MS Project's progress-aware
  scheduler — and were formally *accepted* as gate-locked deltas (ADR-0014).
- **Metric definitional drift.** The `.aft` audit found the tool's `SPI(t)` was a *different metric of
  the same name* (Earned-Schedule vs Acumen's per-activity duration-ratio), explaining the EVM2
  residual (0.27 vs 0.56); resolved with a dual SPI(t) (ADR-0110/0176).
- **The reference itself was defective.** The Power BI deck had four DAX authoring defects and a
  dangling `RatioMeasure`; the tool declined to reproduce them and declared the deck the outlier
  (ADR-0033). A vendor SEM "Delta" cell was proven non-reproducible and documented, not reverse-fit
  (ADR-0238).

### B. CPM / calendar / engine correctness
- **The in-progress data-date reschedule gap (ADR-0108).** MS Project reschedules remaining duration
  from the data date only when *behind*; the pure-logic CPM doesn't. **Two localized fix attempts each
  regressed EVM1 and broke Project2/5 parity and were reverted** — "a known gap beats a fast wrong
  number." Surfaced as a labeled forecast instead; still the single most consequential open engine gap.
- **Driving-slack span-snap was a misdiagnosis (ADR-0045 → reversed by ADR-0116).** A whole-day
  "span snap" was added to cure a "+1-day raggedness" that turned out to be a *resource-leveling*
  discrepancy; with the snap ON the engine matched only 325/783. Root cause: the fix had been
  "spot-checked against a handful of activities; never run end-to-end against a full SSI export."
  Removing it + honoring lunch calendars + per-task calendars reached 783/783 (ADR-0117/0118).
- **The "2 vs 76" critical-path bug (ADR-0150).** Path displays used the pure-logic CPM critical set,
  which on a progressed file collapses to the tail; the correct instrument (`is_effective_critical`)
  *already existed* — the displays just never used it. The same class recurred on chapter-01 (90 vs
  34, ADR-0220).
- **Silent calendar rescalings.** 24-hour continuous-ops calendars (`00:00→00:00`) collapsed to 8h/day
  (ADR-0224); elapsed "eday" durations fabricated negative float (ADR-0139); SRA day-counts divided by
  a hard-coded 480 min/day regardless of the real calendar (ADR-0221) — all **passed the figure gate**
  as authoritative numbers.
- **XER identity self-own (ADR-0185).** The importer keyed tasks on P6's renumbering `task_id`,
  violating the repo's own "never the row id" law → flat-0.00 CEI across a series. Fixed to
  `CRC32(Activity ID)`.

### C. The AI citation "figure-gate" saga (~8 hardening rounds)
The guarantee "no unsourced number reaches the analyst" was falsified, patched, re-falsified, and
hardened across **ADR-0129 → 0131 → 0132 → 0133/0135 → 0134→0137 → 0138 → 0145 → 0239** — and two of
those fixed defects in earlier "closed" fixes:
- The **default interpretive mode passed model-invented numbers** verbatim (a test even pinned
  `31415` reaching the client) → three modes, honestly scoped (ADR-0129).
- Strict mode was **falsified**: ISO-date fragments + a ±0.05 tolerance **laundered ~33% of invented
  integers with a tool-verified footer**; identifier digits re-roled as values; empty task names
  shredded the fact text (ADR-0138). Also sign-blindness (`-5` → "5 behind"), number-words, accusatory
  terms the engine never asserted, and the **entirely ungated translate path** (ADR-0239).
- **Lesson embodied:** token matching can police a number's *presence/value* but not its *meaning*;
  each tightening had to be collision-safe (fail-open on ambiguity, fail-closed on contradiction) or
  it produced strict false-positives. A denylist/tokenizer is inherently partial.

### D. Frontend / UI
- **A full redesign was eventually forced (ADR-0195+).** The UI accreted through dozens of one-off
  operator tweaks with no shared system — the **Reset button was relocated four times** (once landing
  exactly under the telemetry dock so it read as missing), the globe moved twice, tooltips double-
  rendered with styled callouts, a font cap made expanded charts render *tiny*. This churn is what
  motivated retrofitting a **design-token system + chart contract** and a 12-chapter story spine.
- **JS "tested" by source-grep.** Real UI defects (Workbench rendering `0.00` instead of "—", a CAM
  filter matching nothing due to a shared default `Query()` instance, briefing tables crushed to one
  char/line) hid behind green substring tests until a node-DOM harness arrived (late and partial).
- **Stored DOM-XSS (ADR-0245).** An attacker-controlled custom-field label flowed into `innerHTML` —
  first-party code execution in a CUI tool (a Law-1 exfil path with `'unsafe-inline'`).
- **Falsy-zero display traps recurred** across `/cei`, `/forecast`, EVM: CEI 0.00 rendered green,
  0.0 rates rendered "n/a" — the same `(x or 1)`/truthiness bug class in many places.

### E. Packaging, installers & deployment (all found by *executing*, never by inspection)
- **"The PR did not fix it" (ADR-0148).** A merged overlay fix never reached users because all 9
  installers **embedded a wheel built 14 hours before the fix**; browsers also served stale JS with no
  cache-busting. → version-busted URLs + a byte-level **wheel↔source lockstep test**.
- **The wheel omitted `web/static` (ADR-0144)** → deployed installs crashed at startup while every
  `pip install -e` dev env worked. "Every prior 'installer verified' claim covered structure, not
  execution."
- **The 17 MB MPXJ converter never shipped (ADR-0193)**; `_mpxj_home()` resolved *inside* the deployed
  venv, so no deployed install could open a native `.mpp`.
- **Windows-only field failures invisible in CI:** a PowerShell 1-element-array unroll invoked the
  character `'p'` on python-only machines (ADR-0191); a winget MSI died at a UAC prompt yet printed
  "[ok] Java installed" (ADR-0192); a windowless telemetry loop flashed a console every 5s with no
  `CREATE_NO_WINDOW` (ADR-0149); `pythonw` discarded stderr so pre-serve failures died on a dead port
  (ADR-0257).

### F. Performance & scale
- **A grid re-wrote ~10k inline styles per keystroke** on a ~1,700-row table with no filter debounce —
  jank, deferred then fixed via the perf harness.
- **Perf work was gated behind proof, correctly.** HIGH-parity-risk optimizations were **deferred**
  until a *deterministic* regression harness existed (op counts + residency, never wall-clock —
  ADR-0249); the safe subset shipped first and a **160-hash battery proved every number byte-identical**
  before the deep-perf work landed (ADR-0261). One ADR-0261 claim ("staleness structurally
  impossible") was later **refuted** by ADR-0263 finding a mixed-epoch pairing window.

### G. Security & CUI
- **The CUI guard fought the real workflow (ADR-0152).** The operator committed the (non-CUI)
  reference intake to `main` via the GitHub web UI (bypassing the local hook), which **wedged every
  `git merge origin/main`**. An `inherited_from_main` byte-identity exception had to be retrofitted,
  and the posture formally reversed ("keep binaries out of git" → "the reference set lives in the
  repo").
- **Dead defense-in-depth.** `net_guard.assert_local_only()` and CUI log-redaction existed as code
  with **zero runtime callers** for a long time — the guarantee rested entirely on every log call being
  hand-safe (wired at ADR-0241). A redaction leak fix (ADR-0247) was then found **incomplete in the
  very next audit** (ADR-0250) — a real Law-1 leak on freshly-shipped code.
- **A security fix that would have bricked the UI (ADR-0264 → 0268).** The SEC-2 CSRF gate required a
  loopback `Origin`; under the app's own `no-referrer` policy Chromium sends `Origin: null` on
  same-origin form POSTs, so **every POST form (Wipe, Target, filters, SRA…) would have 403'd in the
  field** — invisible because the suite only ever tested `fetch`, never a real form navigation. Fixed
  with `Sec-Fetch-Site`.

### H. Testing, CI & state-doc discipline
- **Vacuous / false-confidence tests.** Startup-guard tests passed off a leftover process-global
  handler and would pass even if the wiring were deleted (ADR-0242); the air-gap scan used hand-kept
  route lists that "scanned zero routes" while green; a real-`.mpp` test gated only on one file's
  presence.
- **Silent state-doc drift, twice.** SESSION-LOG/HANDOFF fell behind `main` (ADR #102 vs #113; later
  stale-by-one) → a drift guard now pins the highest ADR + version into both docs.
- **HANDOFF grew to 417 KB** before "read the entire HANDOFF" became physically impractical → a
  SessionStart hook auto-injects only the live section + a ≤64 KB size guard (ADR-0246).
- **Coverage-gate whiplash:** driven to 99.97% and pinned at `fail_under=99.9`, then honestly relaxed
  back to 70 to match CI.

### I. Process / project management
- **Early sessions were handed fresh greenfield branches** with none of the prior work and had to
  fast-forward onto the real tip each time; squash-merges made stacked branches conflict and forced
  branch restarts; the Stop hook mis-reported GitHub's own squash commit as "unpushed."
- **Multiple audit trails were not merged** (2026-06-25 / 07-13 / 07-14), so a remediation ADR closed
  one finding set while another sat **orphaned open** under a HANDOFF that falsely read "only
  artifact-gated items remain."
- **"Done" was declared ~a dozen times and reopened every time** — by an audit or a fresh operator
  spec. See Part V.

---

## Part V — Recurring pain points & their root causes

| Pattern (bit more than once) | Root cause | Durable countermeasure |
|---|---|---|
| **Progress-aware float vs pure-logic CPM** — drove High-Float, §E residuals, "2 vs 76", chapter-01 90-vs-34 | One concept ("critical"/"float") means two things and was defined per-module | `effective_total_float`/`is_effective_critical` chokepoint (ADR-0080); still audited 3×. **Define load-bearing semantics once, centrally, early.** |
| **Golden fixtures blind to the messy population** — "it worked on the example" | Clean goldens don't exercise inactive/elapsed/progressed/ragged data — exactly the forensic target | Pair every golden with **synthetic blind-spot tests** (institutionalized ADR-0136) |
| **Placeholder `0.0` presented as a real value** | Applicability keyed on `value==0` not on population count | Key on the population count; re-found in new places (ADR-0219→0223) |
| **Hard-coded 480 min/day** | Calendar not threaded to the conversion boundary | Convert on the schedule's real minutes/day everywhere (D13→0221) |
| **Deployment ships stale relative to `src/`** | Wheel/installers regenerated by hand, forgettably | Byte-level lockstep test; "wheel + 9 installers in lockstep" on every packaged change (ADR-0148) |
| **The AI figure gate leaks in a new way** | Token matching can't verify meaning | ~8 collision-safe hardening rounds + adversarial mutation tests; documented as "future work" |
| **CI green ≠ field-ready** | Dev container ≠ operator's locked-down Windows machine | Real-OS smoke CI + self-diagnosing launcher + **real-browser** verification |
| **Stale local `main` + squash-merge restarts** | Long-lived local refs | `git fetch --prune` + `checkout -B` restart ritual in CLAUDE.md |
| **"Done" reopened by the next audit/spec** | No phase gates; continuous operator-in-the-loop with a "never block/nag" UX | Treat **audits + feature waves as a standing line item**, not an exception; use explicit phases with exit criteria |
| **Reference inputs missing / owed** — SSI focus UID repinned 143→145→152→155→67 | Fidelity work can't proceed without the oracle; oracles arrived late or never | **Charter-block** a feature whose validation oracle is missing; track missing inputs explicitly |

---

## Part VI — If we rebuilt it today: lessons by domain

> The standing question: *knowing what we know now, how would we build this better?* This section is
> the answer, organized by the areas that matter to software delivery. It also seeds the companion
> **rebuild prompt** (`docs/REBUILD-PROMPT.md` / the delivered Word doc). **Two of the operator's new
> requirements change the calculus vs the original build:** (1) the tool **no longer needs to be
> air-gapped** — it must install and run **locally and offline** for its core work, but **may reach
> the web for the cloud-AI features**; and (2) it should be able to **use a cloud AI (e.g. Claude)**
> for insight into schedules being created or analyzed. Both are reflected below.

### 1. Frontend framework, styling & bundler (React / Vue / Bootstrap / Tailwind / bundler)
- **What we did & what it cost.** Server-rendered HTML + ~58 hand-written vanilla-JS files + ~110 KB
  of hand-written CSS, **no framework, no bundler, no component model**. Chosen for the *strongest
  air-gap posture* (every served byte auditable, nothing fetched). It was genuinely the right call
  *for an air-gapped build* — but it produced an enormous hand-rolled surface, near-duplicate widgets
  on every page, JS tested only by source-grep, a single ~15k-line `app.py`, and ultimately a **forced
  UI redesign** (ADR-0195+) to retrofit the design tokens/components that should have existed from day
  one.
- **Rebuild recommendation (now that air-gap is relaxed).** Adopt a **component framework + utility
  CSS + a bundler from day one, all bundled locally** so the runtime stays offline. Recommended:
  **React + Vite + TypeScript + Tailwind** (with a small headless component library such as Radix/
  shadcn), or **Vue 3 + Vite + Tailwind** if the team prefers SFCs. A **design-token layer** (the
  Mission Ops themes) sits under Tailwind so theming stays declarative. Vite emits **self-contained,
  hashed, offline assets** — this resolves the original tension: you get components, type-safety, HMR,
  and a real test story *without* a CDN. **Keep a hard "no runtime network fetch for app assets" lint**
  so offline-first survives the framework.
- **Testing dividend.** A component framework makes **component/DOM/interaction tests first-class**
  (Vitest + Testing Library + Playwright), directly fixing the "JS tested by grep" gap that hid real
  bugs for entire releases.
- **Trade-off to respect.** A bundler adds a build step and a (dev-time) dependency tree — acceptable
  now, and the **supply chain must still be pinned, `npm audit`-gated, and vendored into the release**
  so a deployed install never phones home for JS.

### 2. System architecture & design
- **Keep:** the layered core (`model → engine → importers → web`), the **frozen/UID-keyed model**,
  **integer working-minutes** with a single presentation boundary (determinism), the **single-CPM-pass
  chokepoint**, and **derived-never-stored** CPM values. These aged extremely well.
- **Change:** split the **~15k-line `web/app.py`** — it "scaled functionally but not for reviewability"
  (the E501 exemption and un-provable escaping sweep are symptoms). Rebuild the web layer as a real
  **API (typed, versioned) + a separate SPA/SSR frontend**, so routes, HTML, and view logic aren't one
  file. Define **cross-cutting domain semantics once** (one "critical"/"float" basis object) to kill
  the recurring ambiguity. Make the **engine a stable library with a versioned result contract** so the
  UI, exhibits, and any future API all consume the same numbers.
- **Design system first, not retrofitted.** Ship tokens + a chart contract + a component kit in the
  first UI milestone; the redesign proved their value but at rework cost.

### 3. Security & compliance model (air-gap → local-offline, cloud-capable)
- **The new posture:** local install, **offline-capable core**, **online-capable AI**. This is a
  *fundamental* change from the original Law 1 (absolute air-gap). Redesign the trust model around a
  **per-project / per-document data-governance boundary** instead of a global air-gap:
  - Default **local-only**; a schedule's data leaves the machine **only** on an explicit, per-action,
    consented "send to cloud AI" with a **persistent banner naming the endpoint** and an **audit log**
    of exactly what was sent.
  - Offer **redaction/minimization** before egress (send derived metrics or a redacted fact-sheet, not
    raw task names/dates) and a **"local-only" lock** for sensitive projects (the original CUI mode,
    retained as an option).
- **Keep every hard-won control:** strict CSP (`script-src 'self'`), the loopback validation for
  *local* AI, XXE hardening, Host allowlist + **Fetch-Metadata** CSRF gate, output escaping at the
  boundary. **Wire every guard at runtime with a startup assertion AND a test that the assertion
  runs** — the "dead defense-in-depth" class (guards that lived only in tests) was a top recurring
  defect. Verify security gates in a **real browser**, not just a TestClient (the null-Origin bug hid
  for a release).
- **Decide the data-classification boundary at charter time.** The late air-gap→commit reversal
  (ADR-0152) shows an over-defensive initial posture costs rework; make the "what can go to the cloud,
  when, with what consent" ruling *first*.

### 4. AI strategy (local + cloud / Claude)
- **What we learned:** an 8B local model **can't do the math** — it mis-traced driving paths — so the
  design fed it **engine-computed, cited facts to narrate**, never to compute (ADR-0114/0150). That
  separation (engine computes → AI phrases) is correct and should be **preserved regardless of model
  size**. Determinism (temp 0, fixed seed) matters for a forensic tool (ADR-0136).
- **Rebuild with a first-class cloud tier.** Add **Claude (Anthropic API)** as a governed backend
  alongside local Ollama: use the latest models (e.g. Opus/Sonnet class) for deep narrative,
  Q&A over the cited fact-sheet, and "explain/critique this schedule" insight. **Route through the
  same citation/figure-gate** so a cloud model is no more trusted than a local one — the gate guards
  *the number*, not the model. Support **tool-use / structured output** so the cloud model returns
  citations it must satisfy.
- **Governance:** cloud calls are **opt-in per project**, consented, banner-named, audit-logged, and
  redaction-aware (see §3). Keep **NullBackend** as the deterministic offline default so the tool is
  fully useful with no network and no model.
- **Don't re-litigate the figure gate from scratch** — port the role-aware value/identifier split and
  unit-role semantics, but recognize (as the code concedes) that a token gate is partial; a cloud
  model with enforced structured citations can make the guarantee *stronger and cheaper*.

### 5. Debugging, observability & verification
- **The #1 lesson:** *inspection and green unit tests lie; execute the artifact end-to-end.* Almost
  every packaging/UI/security war story was invisible to code review and CI and only surfaced by
  **running the real installer, driving a real browser, or reasoning about the real (windowless
  Windows) runtime.** Build for this from day one:
  - **Real-OS smoke CI** (Windows + macOS + Linux) that runs the actual installer lifecycle.
  - **Playwright/browser E2E** as a first-class gate (would have caught the XSS, the null-Origin
    403, the double tooltip, tiny-expanded charts, the CAM filter).
  - A **self-diagnosing launcher** and **structured, CUI-safe logging wired at startup** (not dead).
  - **Determinism everywhere** (integer minutes, `Decimal` boundary, seeded RNG, NullBackend verbatim,
    byte-deterministic exhibits) — this is what made falsification-oriented auditing *possible*.
- **Institutionalize adversarial audits** with a validating lead and a **refuted-vs-confirmed ledger**
  — but budget them as recurring, and always re-verify the fix (fixes were themselves incomplete).

### 6. Scalability & extensibility
- **Keep:** content-hash + engine-version cache keys that **auto-invalidate** (a stale number can never
  reach the analyst), the lazy summary tier, the batch JVM, bounded offload, **disclose-don't-truncate**
  on dense cross-products, and the **deterministic** perf-regression harness. These are model
  citizens.
- **Change / plan for:** a **plugin-style metric/analysis registry** (each metric a self-describing
  unit with formula + citation + population + test) so "continue to add capabilities" is additive by
  construction — the tool already trends this way (~28 metric modules) but grew it ad hoc. A **stable
  engine result contract** lets new UIs/exports/an API attach without touching the engine. Consider a
  **real datastore** (SQLite is already the cache) for portfolio-scale history rather than in-memory
  `SessionState`. Make **large-dataset reliability** a standing role (it became one at ADR-0257 after a
  five-project lag report) — design for thousands of activities and dozens of files from day one, not
  as a retrofit (the file cap went 10 → 20 → 100 → uncapped).

### 7. Testing & QC
- **Keep:** parity as a hard gate, coverage gates (engine ≥85% / overall ≥70%), the ratcheting
  residual gate (assert the value **and** the delta), single-sourced docs with sync tests, mutation-
  checking of guard tests.
- **Add:** **browser-executed UI tests** and **real-OS install tests** as first-class from milestone 1
  (the two biggest coverage blind spots); **blind-spot synthetic fixtures** (inactive/elapsed/24h/
  progressed/ragged) alongside every clean golden; **contract tests** on the engine result schema.

### 8. Packaging & deployment
- **Keep:** one-file cross-OS installers, no-admin portable-JDK path, the wheel↔source lockstep test,
  `CREATE_NO_WINDOW` + `stdin=DEVNULL` on every subprocess (AST-guarded).
- **Change:** treat **the deployed artifact as the unit of test** from the start (real-OS smoke CI on
  day one); ship a **self-diagnosing bootstrap** that surfaces errors instead of dying on a dead port;
  keep the JVM/MPXJ dependency **explicitly packaged and discovery-tested**, not assumed.

### 9. Process, planning & scope management
- **Keep** the ADR/HANDOFF/SESSION-LOG/RTM discipline and one-milestone-per-session pacing — they are
  the reason this worked at all.
- **Change:** plan in **phases with explicit exit criteria**, not one open backlog — "done" reopened a
  dozen times because operator-in-the-loop iteration has no natural endpoint. **Merge audit trails**
  into one verification ledger. **Distinguish blocked vs deprioritized explicitly** and give every
  deferred item an owner/trigger (the installer and XER-calendars items drifted for many sessions).
  **Right-size durable state** (the 417 KB HANDOFF) with size budgets and auto-injection.

### 10. Documentation & knowledge management
- **The most-repeated defect class was documentation drift** — READMEs/FINAL-REPORT/PARITY-REPORT
  citing numbers the tool no longer produced (a *testimony* risk). **Generate docs from code + a sync
  test** wherever possible (as `METRIC-DICTIONARY.md` from `help.py`), and apply that pattern to the
  parity/final reports too. Keep this lessons log **daily-current** so knowledge doesn't rot.

---

## Part VII — Key numbers & decision index (quick reference)

- **Original build:** A1–A18, M1–M17, → v1.0.0 (2026-06-10), ~645 tests, 32 ADRs.
- **Current:** v1.0.76 (2026-07-19), 271 ADRs, ~2,400+ tests, SCHEMA 2.8.0, 0 xfails/skips target.
- **Parity landmarks:** SSI driving slack 107/107 → 108/108 (UID 145) → 783/783 (leveled IMS, UID 152);
  Acumen §A/§B/§C/§E ENGINE==FUSE on the golden pair + Hard_File; HMI/BEI/BRI/FEI/CEI exact; Net
  Finish Impact −148 (CPM) reconciled to −134 (Fuse).
- **"Bible":** NASA `.aft` = 759 named metrics; formula audit = 34 match / 3 variant / 4 drift / 52
  not-in-bible across ~93 documented metrics.
- **Scale handled:** 2,126-activity IMS; 60-file multi-project portfolio; `/performance` 0.674 s →
  0.066 s (~10×) with a 160-hash byte-identical battery.
- **Most-cited reversals:** ADR-0045→0116 (span-snap), 0085→0089→0176 (BEI), 0134→0137 (figure role),
  0152 (CUI-in-git), 0264→0268 (SEC-2), 0108 (data-date, twice reverted, still open).
- **Single biggest open engine gap:** ADR-0108 in-progress data-date reschedule (understates some
  slips; surfaced/labeled, not fixed).

---

## Part VIII — Daily update entries (newest first)

### 2027-01-01 (Job 3, pull request 1) — Ask a proof what it has touched before you believe its "equal"

* The comparison of the old and the new Marco said "none different" on its first run. It had loaded no schedule at all: the files it picked were of another kind, and a refusal is equal to a refusal. **Lesson:** print how many of each thing a proof really reached, next to its verdict.
* Six faults were planted in copies of the new archive; two passed, one of them a lost marking on an Excel export (LAW 1), because no session of the script was Unclassified. **Lesson:** plant the faults before the proof is believed, and plant one per law.
* The Back button kept an old marking on the screen although the page said `no-store`. The first test said it did not: the test tool switches off the very cache that people's browsers use. **Lesson:** before a browser test clears something, read which of the browser's habits the test tool has turned off.
* A rule that felt safe, "the marking is not part of undo", brought a CUI list back under an Unclassified bar. **Lesson:** a marking belongs to the content it was set for; only ever let code raise it.

### 2026-12-31 (after the split, ADR-0610) — A survivor is "not caught by what I ran"

* A gap in the LAW 1 tests was reported by one reader, repeated by the lead and told to the operator: nothing notices when the app loses its start-up checks. A file named `test_startup_guards.py` had noticed since the audit; neither had run it. **Lesson:** before calling a survivor a gap, search the tests for the function's name and run what turns up; and correct what the operator was told, in the same words' weight.
* A search for `mark.parity` found 28 of the 30 files with parity tests. **Lesson:** ask the tool that owns the list (`pytest --collect-only`), and add the numbers up.

### 2026-12-31 (Job 2, the clean-up) — A test that goes must be asked what it caught, not what it was for

* The clean-up deleted a test whose purpose was gone (every extracted name is still handed on by `app.py`). It also caught a stale copy of a constant, a renamed copy of a security check and another object under the right name, and nobody had written that down. It took three rounds of review to win those back. **Lesson:** before a guard is deleted, plant faults against it and keep the list of what it catches; its replacement must catch the same list.
* The last hole closed when the test stopped reading what the source says and looked at what the running module holds. **Lesson:** an identity is checked with `is`, not by reading text.
* Repairs were reviewed by the one who wrote them until the wait for CI gave time to notice it. **Lesson:** a NO-GO is closed by a reader, not by its author.

### 2026-12-31 (Job 2, pull request 1) — A guard that says no may be asking for the better spelling

* The package was made to load lazily with `import_module(name)`, and LAW 1's census of transport primitives refused it: a module named by a variable can be any module. Spelled out with three plain imports it says the same and the census can read it. **Lesson:** when a guard goes red on something harmless, look for the way to write it that the guard can see through, before asking for an exception.
* The proof's first closer look at compiled code raised eight false alarms: Python calls a method of an imported name by other instructions than one of a name defined in the file. **Lesson:** try a stricter check on a move known to be right before trusting its "no".

### 2026-12-31 (Job 2, pull request 0) — Before you move a thing, list who is watching the place it stood

* A test that reads one named file, a patch put on one named module, a count of what one file holds: each stays green when its subject leaves, and guards nothing. **Lesson:** before a move, search for every reader of the OLD place, and give each a floor or a control that goes red when it finds nothing.
* "Never called" passes when the fake is never the one that would be called. **Lesson:** a negative assertion needs a positive control beside it: call the thing once and see the fake answer.
* The page comparison was trusted for months and had never sent 47 of the 50 POST routes. **Lesson:** count what an oracle REACHES before quoting what it proves.
* The proof tool was tried on every fault its author could think of, and a stranger walked three changes through it in an hour: it skipped the scaffolding it expected, knew a function by its name, and read only the files it was about. **Lesson:** what a checker SKIPS is what a reviewer attacks first; let it refuse everything it does not recognise.
* A fixture that serves a whole file is set up before the per-test one that puts things back, so what it changes is taken for how things were: the new oracle switched logging off for every file after it, and only CI's oldest-versions job saw it. **Lesson:** a wider fixture cleans up after itself; and run a new test file FOLLOWED by an old one, on the floor versions too.
* A queued run was cancelled by a script that had just printed that it was running. **Lesson:** look, then decide, in two steps; a check and an irreversible act never share one command.
* The whole job was rehearsed in a scratch copy in an hour, by script, before the first pull request. **Lesson:** where the work is mechanical and the proof is quick, rehearse to the end first; the surprises are then all in one place.

### 2026-12-30 (Job 1) — A decision is right about its words; ask what it is FOR

* "Clean the PATH, so no planted program can run" was decided and correct, and on Windows it would have closed nothing: there the working folder comes before PATH. **Lesson:** test a decision against the purpose in its own sentence, on the operator's own system, and bring back the gap with the smallest thing that closes it.
* Cleaning a value at the start silences every later reader of it. The notice that names the folders passed over reads PATH when a file is loaded, and every test of it set PATH and asked directly, so all of them would have stayed green. **Lesson:** before rewriting a global, list who reads it afterwards, and test the reader THROUGH the start.
* A memory of the old value is a second global: it must say when it no longer applies. **Lesson:** remember the pair (what it was, what it became), and trust the memory only while the second still holds.
* "Did it run?" was asked by starting the real programs in a folder of planted ones, with the right ones logging too. One table of names said more than reading `webbrowser.py` had. **Lesson:** for "nothing bad runs", plant it and look; and let the good one sign as well, or a fix that does nothing passes.
* The review broke the tests, not the fix. The Windows check looked for the address in the output of a driver that prints the address itself: it could not fail. **Lesson:** cut the harness's own words out before asserting on what the program said.
* A stand-in ran under the very clean-up it was testing, and called `cat` by its bare name: it failed, at random, on macOS only. **Lesson:** a stand-in names what it needs by full path; and a platform that is not here can be imitated (its name set in the driver) well enough to see a race.
* Breaking the fix in 23 ways showed what its author had thought of; twelve of a stranger's seventeen got through. **Lesson:** the breaks that count are someone else's.

### 2026-12-28 (Marco 3.1.0) — Two choices offered can both be wrong

* The lead drew two versions of a summary's black part and asked which. The operator knew a third, and it was the right one. **Lesson:** before offering a choice, ask what the thing MEANS to the person who reads it, and test that rule on their own file first.
* A field that sounds right can hold something else: a summary's Stop is the earliest of its tasks' Stops. **Lesson:** count what a field holds over the whole file before a picture is drawn from it.
* The manual's example project was made up in a session and never saved, so one changed line of a legend meant building it again from the pictures. **Lesson:** a picture in a guide is committed with what drew it.

### 2026-12-28 (Marco) — A name is three things: what people read, what files are found by, and what the code calls itself

* Renaming a program looked like one search and replace. It was three questions with three answers: change what a person reads, keep what a restore looks for, leave what only the code says. **Lesson:** before a rename, list who READS each use of the name (a person, a file on someone's disk, a compiler), and prove the middle group with the old released program, not with your own reader.
* "Points at the clipboard" was true in the plan and false on the page: the arm was too short. **Lesson:** measure the thing the sentence says (the finger's tip against the board's edge), not the class that is meant to do it.
* The new icon was drawn 2.3 times slower than the old one, in the first seconds a new user sees. **Lesson:** time what runs before the first window opens, and copy what was already made.
* Two sessions drew the same robot at the same time, and one drawing was thrown away. **Lesson:** a picture is the operator's to choose: show two sketches before either is built in.
* "Does the new version change anything?" was answered by running the OLD programs, read out of git, on the real decks, and comparing part by part. It took twenty minutes and settles more than any test of our own reader. **Lesson:** keep every released archive reachable, and let it testify.
* A browser test failed once in CI and had passed on the round before. The first guess (a late answer) was wrong; hammered in the 8 ms after the server's step it lost 33 of 67 files: dropped on a box the page was just taking out. **Lesson:** a test that waits for the server alone has not waited for the page; wait for both, and prove the race before mending it.
* The check written for one reported graze (his cap, at 768 px) found a second nobody had reported, at the commonest laptop size. **Lesson:** turn a finding into a sweep over the whole range, not into a test of the one case.
* `git fetch --depth 1 <sha>` into the working clone adds that commit to `.git/shallow`, and the installer's pin guard then calls the TRUE pin a boundary. **Lesson:** fetch it, build with `SF_MPXJ_REF`, confirm the sha with the commits API (`path=tools/mpxj`), and take the line out of `.git/shallow` again.
* A test that asked for equal bytes of two pictures went red for half a pixel of smoothing. **Lesson:** compare pictures with a ruler whose reach is shown on a picture that is wrong, not with `==`.

### 2026-12-28 (#753) — Two programs with one weakness get two fixes unless somebody looks across

* LODESTAR closed this in its own code while the shared fix waited. **Lesson:** before landing old work, ask which part of it somebody has done since, and drop that part.

### 2026-12-28 (#751) — The useful half of a message is often its end

* The remedy began at character 445 of a reason cut at 160. **Lesson:** where a message is shortened, mark the cut and give a way to the rest.

### 2026-12-28 (#748) — A file that opens is not yet a file that was read right

* Every one of those files loaded without a word, with the wrong letters in the names a report quotes. **Lesson:** `errors="replace"` on an input is a decision to misquote; refuse, and say what would fix the file.
* A pull request that waited three weeks met a test written in the meantime. The tests it touches had been run, the tests that touch IT had not. **Lesson:** before landing old work, run every folder that imports what it changes, and the whole suite once.

### 2026-12-28 (#750) — A sentence written ahead of the event stays behind when the event does not come

* A comment said that a run had happened, because it was about to. **Lesson:** write what was done after it is done; until then, write who has to do it.

### 2026-12-28 (#752) — A gate is a claim that it can fail

* Three weeks on, the documented command still passed on a broken file. **Lesson:** a pull request that is green, correct and unmerged protects nobody; land small ones the week they are written.

### 2026-12-28 (S11) — Small statements need twins too

* The quickest way to remove a false alarm is to stop looking. **Lesson:** each of the six has a case that must still fire, and two first attempts failed on it.
* A gate was run in the wrong folder, on the code of ten pull requests before, and every lane of it was green. The number of collected tests gave it away: 16,728 where 17,058 stand. **Lesson:** a gate names the tree it measured and refuses any other (`gate.sh` does now), and a test count that falls is a failure, whatever the colour.

### 2026-12-28 (S10) — "Superfluous" is a claim that can be tried: delete it and solve again

* **Lesson:** where a finding says that something does not matter, the test is to take it away, on random data, with everything the solver honours drawn at random.

### 2026-12-28 (S9) — Try a new accusation on a file where one harmless thing was changed

* 880 false accusations from one holiday, and every hand-made case was right. **Lesson:** before a finding ships, change one innocent thing in the largest real file and count.

### 2026-12-28 (S8) — Ask whether it is still held, not whether the field changed

* A constraint traded for a deadline on the same day is the advice every guide gives, and it was accused twice. **Lesson:** a finding about a protection must look at all the protections there are.

### 2026-12-28 (S7) — A window that cuts a week in two measures the cut

* **Lesson:** compare periodic things over whole periods. The first version was right on the one finish day its test used; 25 finish days showed it.

### 2026-12-28 (S6) — Zero found is not zero there

* "Its 0 child activities take 0 wd" was printed as a fact and graded HIGH. **Lesson:** where a lookup can come back empty for want of data, say that it does not know, and never let the empty answer feed a comparison.
* A new red test can be red for the wrong reason: twenty days in a network of twenty were critical and read HIGH, whatever the heading rule said. It showed only because the case stayed red after the fix. **Lesson:** after the fix, read which cases are still red, by name; and a probe that reports "0 found" must also print how many of its runs reached the code (844,135 of the first fuzz died in its own generator).

### 2026-12-27 (S5) — When a figure is corrected, the sentence beside it becomes a claim too

* The counts were right and the hint still called every bar below the axis a broken promise. **Lesson:** after changing a population, read every text on the page that names it.
* "Ask whether it is there, then read it" is two looks, and the thing can go in between. **Lesson:** read at once and handle the refusal; and before a red cell is called a slow machine, read the helper that made the claim.

### 2026-12-27 (S4) — A shortcut that ends an activity also cuts what it was waiting for

* Marking the used margin as finished gave the right figure on every tidy network and a wrong one as soon as work ran out of order. **Lesson:** to take a duration away, tell the solver that nothing is left; do not rewrite the record.
* The same question was answered in four places (panel, dashboard, bounds, curve). The tester found the one that had not followed.

### 2026-12-27 (S3) — The two counts of a ratio have to come from the same people

* The numerator counted everyone who was finished, the curve only those with a baseline. **Lesson:** write the population once and take both terms from it.
* `tests/guards` belongs in every run before a push: CI needed 49 minutes to say what the folder says in two.
* A suite was running on a tree when fixes were merged into that tree; the run was worth nothing and was thrown away. **Lesson:** a measured tree is a copy of its own (QC-1 says so, and it still happened).

### 2026-12-27 (d) — A threshold on a ratio needs a word about the sign of its divisor

* "At most 1.0" was true of −1.21. **Lesson:** for every index, ask what its verdict reads once the denominator crosses zero, not only when it is zero.

### 2026-12-27 (c) — "Put it back" means what the solver reads, not what the field is called

* **A counterfactual that writes a field the solver does not read answers 0, and 0 looks like a finding.** The same mistake stood in DCMA-12 (ADR-0585), the per-change effects and the path what-if. **Lesson:** before a what-if is trusted, make it undo a pair in which nothing else changed: it has to land on the prior version exactly. That one test would have caught all three.
* **The row named one line in one module; the class had two modules and four ways to be wrong.** Count the class before choosing the fix.
* **The first two rules were both wrong on real files, in opposite directions.** Each looked right on hand networks. Running both over every changed duration of the operator's files, and reading each row on which they differ, is what showed why.
* **A tester who disagrees is a reason to find a third witness, not to argue.** The leveling delay was settled by MS Project's own stored dates in minutes.
* **2,400 random pairs without a mismatch, and six defects beside them.** The generator drew no finished-but-for-1 % work, no pauses that were over, no two clocks. **Lesson:** list what a generator cannot draw next to its count.
* **A correction is a new claim.** The fix for "a pause is waited out twice" treated the restored activity in one way and the current one in another, and turned a sign. A difference is right only when both of its sides are read by the same rule.
* **Mutate the call sites too.** Every branch of the rule had a test, and still the aggregate could have dropped its overrides unseen.

### 2026-12-27 (b) — "Both moved by the same amount" is true of two things that stand still

* **The critical path test compared two movements and never asked whether there was one.** On ten of thirty files its delay reached nothing, and 0 = 0 read PASS. **Lesson:** a test that compares two effects first proves that its cause arrived.
* **To change an input, use the solver's own door.** DCMA-12 rewrote the stored duration; the engine derives a crew's work ratio from that field, so the longer duration shrank the ratio and the work stayed as long. The SRA had used `duration_overrides` for months.
* **"NOT_IN_BIBLE" was a claim, and nobody had searched for the tile's name.** Four library formulas stood under "2. Leads", "3. Lags" and "4. … Relations" while the formula audit said that there were none, so no oracle was ever asked for.
* **A unit fix has to visit every reader of the quantity.** ADR-0516 gave Total Float its own calendar's day for checks 6 and 7. CPLI reads the same float and kept the project's day, until it printed -1.66. **Lesson:** after a unit rule changes, list every reader of that field.
* **The operator's sheets named most of it in July.** "Acumen shows 8 but … the program also says 5" was read as Fuse's oddity. It was the definition.
* **The surviving mutant was right.** N/A for an activity that does not move looked careful; it would have hidden a finish pin, the failure the check exists to find.
* **`python -m pytest` puts the current folder on the path; CI's plain `pytest` does not.** Two new modules imported `tests.parity…`, passed here and could not be collected there. The repo's own form is `from parity…`. **Lesson:** run a new test module once with the command CI uses.
* **The reference tool was right about the one file nobody had asked about.** "Acumen disagrees on four files" was four different answers: one was our hole (an open end left by cut logic), one was Fuse's (two marks for one network), two were deliberate. **Lesson:** a disagreement is diagnosed file by file, never as a class.
* **The author's own tests did not find the author's own hole.** A rule added at 05:50 was broken by an independent tester by 06:05 (a link into a summary). It worked from the authority's text and had not read the code. **Lesson:** a fix to a verdict gets a blind attacker before it is called done.
* **A root cause is searched for in every caller of the same door.** The duration rewrite that blinded DCMA-12 also blinds the per-change effects of /integrity.

### 2026-12-27 — A sentence about a file is a claim about the file: open the file; and a program that is only named python

* **The page said "left off the PowerPoint and the Excel export"; nobody had opened one.** The sentence was written for the slide and pinned word for word by nine tests, each of which compared it with itself. **Lesson:** a sentence about a file is tested against the file. The new tests unpack every format and look for the names.
* **Correcting one word of a sentence means testing every word of it.** The kickoff named the marking in the Restore box. Run through its own doors, the data date in the same sentence was untrue too.
* **A list of formats in a sentence goes stale by itself.** The first draft said "PowerPoint, PDF or Excel". Polaris² has no PDF and writes Word. "An exported file" is true of all, and of the next one.
* **The obvious probe would have broken a working computer.** `python -c …` in a batch file never comes back when `python` is itself a `.bat` (pyenv). It was found by listing the kinds of computer first, eight of them, and running the file on each.
* **An imitation of Windows must be asked what it does differently before it is believed.** The container's Wine runs `b` in `a && b` whatever `a` said, and loses the end code of `call`. It passed good files and failed bad ones for its own reasons. CI's Windows machine turned out to carry the real Store stand-in: that is the witness.
* **When words were meant to change, do not allow the cell: put the old words back and compare everything.** An allowed cell hides whatever else moved in it.
* **Every file that was red first is run again after the fix, from the same list.** Three modules were edited or touched by the change and two were not run again; the lead had said that the touched tests were green. CI found 11 reds: two pins that were wrong in themselves, and the fingerprint of the controls' text in two modules. **Lesson:** keep the list of
  modules that the red run used and run that list; and search the tests for fingerprints of a page before its words change. The fingerprints were not typed anew: the new words are taken back by name, so the old ones still prove that nothing else moved.

### 2026-12-26 — A picture of two swimlanes hid what ten showed; drive the zip through the operator's own list; "nothing moves" held only for the lists that were run

* **The operator saw at once what the lead's pictures missed.** The finished tone was chosen per swimlane colour: lighter in Orange, Gold and Teal, darker in the other seven, so the number was black in some lanes and white in others. The lead had judged pictures of the % complete and
  passed it. Test 1: "uniformly shown the same way in all swimlanes in the same color". **Lesson:** a claim about "every colour" is checked on a sheet that shows every colour.
* **Driving the zip through the operator's checklist, before the hand-over, found what no verifier did.** Each list committed by itself and the longest unit went on top, so the lists changed places between two picks, and one path met a refusal. The build was held back; the box got an Apply button.
* **A ruling accepted on a premise nobody ran.** A blank band at the data date was accepted because "the row below still says its period". Under half years the quarters went blank too: 2,868 of 4,169 possible data dates on one real list. **Lesson:** a premise inside a ruling is a claim, and gets run like one.
* **"Nothing moves" was true of the lists it ran.** The research found no slide changed by the number. The builder measured the whole population first and stopped: on the operator's pair in a two-month window the names went from 14 to 11.36 points. The stop was right; the lead ruled on it with the figure in hand.
* **Attacking the mock settled the design before any code.** Four premises of the one look fell: the name need not move or take one ink (letter by letter reads well), the start date is at risk as much as the name, the tag needs no new shape (a highlighted run), and the byte check needs no constant in the product.
* **A new test found a fault the builder had not seen.** It found two-digit years refused on a calendar-year slide ending late in 2068, because its fiscal year is 2069, which that slide never says.
* **"It was so in the last version" is not a reason to keep a flaw.** A letter lost on the white end line was written into the README as a limit, twice. Fable read "11/6/25" as "1/6/25" there. The proof had also marked a "1" on that line, in a three-month window of the operator's 18 tasks. The first two cures weighed inks; the third took the
  line away where a letter stands, and the rule became shorter. **Lesson:** when a cure needs a third exception, change the ground, not the letter.
* **Run the last verifier before the operator's test, not after it.** Fable ran beside the packing of test 2. Three things it saw were mended before the operator spent a minute on them.
* **A check that is red on purpose hides the ones behind it.** The installer test was red by design for two days, so CI's coverage report never ran. It failed on the first green head: a test compiled its mutant under a bare name, and the report looked for that file. **Lesson:** a mutant compiled in memory is named `<like this>`; and the steps behind a
  known red are run by hand before the close-out.
* **An alarm of the instrument is a claim too.** The proof said that 267 numbers had no ink. It had read the copy of a name that leaves its number out on purpose. Read the page's own code before believing either side.

### 2026-12-24 — "It cannot save a slide" had tried one pattern; and a guard that says "every" must be asked of what is new

* **A measurement of one pattern was reported as a law.** The lead told the operator that letting tasks share a row saves no slide on any real file. The operator's remark on a picture ("for long lists I don't
  care if you put two per row") made it try again: another pattern saved a slide on two of the five lists. **Lesson:** say what was tried, not what is impossible.
* **Pictures from a throwaway copy settled every visible choice before any code.** One agent, one evening. Then attack the operator's own change to the plan as hard as the plan: that found four faults in rules nobody had
  built yet.
* **A helper that puts old rules back leaked into the tests' own caches.** Ten tests were red in CI and green alone, because a cached builder still held slides made under 2.8.1's rules. **Lesson:** a fixture that swaps a rule clears
  what was built under it, when it starts and when it ends; and "green alone, red in the shard" is a shared-state fault until proven otherwise.
* **The marking test said "every sheet", and the three new sheets were in no workbook it opened.** The program marked them; nothing would have noticed if it had stopped. The same with stops on a Timeline of several
  schedules. Three Opus rounds passed over both; the last verifier was told to look only where the others had not. **Lesson:** when a build adds a kind of thing (a sheet, a list, a slide), ask each old "every X" guard whether it now sees one.
* **Brief the last verifier with the others' own "not checked" lists.** It spent its hour and a half on what was open instead of agreeing with what was known.
* **Every push with known reds wakes the lead once per red job.** Push at the end of a stage, not at each step.

### 2026-12-22 — A PASS can be given to a build that never ran; and a fix for one LAW 1 control can break the other

* **"PASS on all 10" came from a computer that did not have the build.** It was one tap on a reply button the lead had offered. The operator said "wait", and their next paste showed an empty Downloads
  folder. The close-out had begun. **Lesson:** ask for something only the right build can show (the version line in a screenshot), hand the file over by a download command, and never put a bare
  PASS on a button as the first choice.
* **Making the marking SWITCH visible pushed a marking BAR off the window.** The wrapped header is taller, the frame hides its overflow, and the test held the four controls, never the bars. A builder's 51
  mutants and the lead's own look at three widths missed it; the verifier varied the HEIGHT. **Lesson:** when a layout grows, measure what it pushes, in both directions, and hold what must never
  move by pinning it, not by counting pixels.
* **A guard tested on one slide is not a guard on a deck.** The new marking test said "on every slide" and exported one. Its successor's deck had three slides and did not use the option it was named for. It
  took two more rounds. **Lesson:** a test over "every X" asserts how many X it saw, and that each one has the thing under test, before it asserts the rule.
* **The hand-off's own instruction was the first premise to fall.** "Recorded in format 6" would have made released 2.8.0 drop the setting without a word. It took one probe on the released archive.
* **A picture settled in one reply what words had not in three.** White as a bar colour, then a background; one pane, then two. Each time a rendered picture got a yes, and the operator's own words ("They
  are two different things") then named the panes better than the lead had.
* **A control can be as brittle as the thing it controls.** "2.8.0's strip is over 140 px" is true on one machine's fonts. A control should ask for the margin it needs, not the figure it happened to see.

### 2026-12-21 — A PASS does not see what got fainter; and "nothing disclosed" is not "nothing changed"

* **"Screen matches export" quietly dimmed the dark views.** Item 11 replaced bright screen hues with the exports' darker ones, and every
  check asked whether a LANE's own colour reached 3:1 on its ground. Nobody asked about what is DERIVED from it: the band across
  the chart is the same hue at 7 %, so it went to about half its old visibility in Dark. The operator saw something was off
  before any agent did. **Lesson:** when a base colour changes, measure every tint made from it (band, name block, badge), old
  against new, not only the colour.
* **A label repeated in three documents was wrong in all three.** "Finish variance is one of the 12-18 requests" stood in the README, the
  handoff and an ADR, each copied from the last. The source (the operator's words, `S7-lead.md:133`) took one grep.
  **Lesson:** a scope claim is testimony too; cite the message it came from, not the document that repeats it.
* **A probe's first picture was of the tour, not the product.** The band probe's first run sampled pixels under the auto-tour's
  dimming and off the bottom of the window, and its numbers looked plausible. **Lesson:** open the screenshot
  before believing the pixel table.
* **A known-red check is a useful lock.** The stale-wheel test stays red until the installers are rebuilt, so a half-written close-out
  cannot be merged seconds after green (it happened four times). Rebuild and push the installers in the same push as the
  finished documents.
* **"Keep the old digest, patch the new constant back" proves the cause and hides the regression.** It is a fine proof that two numbers are the only
  change. As a standing test it goes green for a writer with the OLD numbers typed in: five of six call sites survived 1,735 tests.
  **Lesson:** every such fixture needs a partner that reads the new value out of the real artifact.
* **Two opacities stacked are not the number in the sheet.** `.28` painted over a `.16` band is seen at 39.5 %, and a test comparing the sheet's number
  with the exports' constant passed. **Lesson:** when the claim is "the page shows what the export shows", compare pixels with fills.
* **A pipe hides an exit code.** `ruff check . | tail -1 && git commit` committed and pushed a lint error twice. **Lesson:** gate on the command, then
  shorten the output.
* **An inherited contrast figure was wrong by a quarter** (Gold on white 2.50, really 3.25) and had reached the README before anyone recomputed it.

### 2026-12-20 (c) — An oracle file is only as good as its pairing; check which version of the schedule it was run on before you read its numbers

* **Nine mismatches against SSI were a pairing error, not a math error.** The June export was run on a version of
  Large_Test_File_Leveled whose 30-task leveled chain was re-leveled before the fixture was saved. Matching each export's
  dates to every golden (753/783 vs 784/787) named the right pair in seconds. **Lesson:** before an identity check,
  count the rows whose start and finish match the fixture; below about 99 %, the oracle is for another file.
* **Seconds matter at the one-minute level.** SSI floors fractional minutes; our ruler rounds. That one convention
  explained an ADR-0554 residual nobody had explained. **Lesson:** when a residual is exactly one unit, look for a
  rounding rule before a logic bug, and prove it with a ceiling mutant.
* **A duplicate upload is not new evidence.** The first file matched a pinned golden byte for byte in every value.
  Saying so up front kept it from being counted as a second confirmation.

### 2026-12-20 (b) — A handed-off session is not a stopped session; and a verifier that rebuilds the arithmetic finds what a table check cannot

* **A tripped lead kept working.** Lead A188 handed off at the token guardian's trip but stayed alive. Its own builder
  finished, and it pushed to the build branch 40 minutes later, cancelling a CI run mid-flight. Meanwhile the next lead
  had relaunched the same builder. **Lesson:** a hand-off must say whether the old session was stopped, and the new
  lead must read the branch's remote head before integrating. Two leads on one branch cost a CI run and a builder's
  worth of tokens.
* **The operator's PASS on test 1 did not catch 4 PRODUCT defects in item 2.** The test compared the table to the
  table. The verifier wrote its own MSPDI parser and calendar integration and reproduced every pinned count. Only then
  did it ask why each row's reason held, and found leveling delays ignored (Hard_File 178/179), unchanged constraints
  named, and finish constraints missing. **Lesson:** a population pin proves the rule is stable, not that it is right;
  an independent oracle plus "is the stated reason true of this row?" is the check.
* **Each fix round found residue one level finer.** Round 1 found real-file defects; round 2 one real-file defect plus
  test gaps; round 3 only constructed inputs. **Lesson:** set the stopping rule BEFORE the round whose findings it
  governs (constructed-only → disclose, tracked rows → reopen), or the loop never ends and the rule looks like an excuse.
* **A workflow guard that tests "field is non-empty" stops on "None needed".** The round-3 re-verify did not run
  because the fixer wrote prose in lead_ruling_needed. **Lesson:** a stop field needs an explicit empty-or-sentinel
  contract, and the script's check must match it.
* **A whole-tree census reads docstrings.** The fixers ran tests/reports, tests/lodestar and tests/web/test_onepager*
  only. CI then found `test_monolith_split_contract`'s markup census red: a docstring quoting `"<a> + <b> is a schedule"`
  matched its `<a\b` pattern. The fix was to reword the docstring, not to list a non-view module as a view. **Lesson:**
  any `src/web` edit runs `tests/web/test_monolith_split_contract.py`, which costs 1 s.
* **The kickoff prompt carries a version line deep in its body.** The close-out refreshed the card at its top but missed
  ":870 Highest ADR 0577. Version 1.0.322.". CI's `test_a0923_doc_014` caught it. **Lesson:** at a close-out, run
  `tests/audit/test_audit_20260923_doc.py` with `tests/test_state_docs.py` before pushing.
* **A checklist line is a claim too.** The test-2 checklist first named `Hard_File_updated3.mpp` for the Stop-date
  wording. Run through the test pyz's own intake, it showed nothing; the 24-hour file (UID 267) did. Run every line of a
  hand-over checklist on the build you hand over.

### 2026-12-20 — Two repositories answer to "LODESTAR"; and a PASS covers the build that was tested, not the one merged

* **Attach the repository by the PR, not by the product's name.** `polittdj/LodeStar` is a separate, private repository
  holding this repo's history; its `main` stops at this repo's #759 (`ad6bfeb`), it has 10 PRs of its own, and `gh api .../pulls/762`
  answers 404 there. The build-2 lead attached it first because the session's repo search matched the word, found no
  PR #762 and no `da131f94`, and only then found this repository. Check: the PR number and the merge sha resolve on
  the repo before anything is written to it.
* **The operator's PASS on a test build is a statement about that build's tree.** test1's pyz was `c04c3a4e`; the F1
  fix and the CI wiring came after it and were merged with CI as their only witness. Record the tree a PASS covers,
  and let the next test build carry what the last PASS did not.

### 2026-12-19 — LODESTAR 2.6.0 build 1: a layout-shift premise fell to a measurement, parallel builders collided only in byte pins, and a builder's "all modules pass" was refuted by the integrator's run (ADR-0577, session A187)

* **A premise fell to a measurement before any edit.** The plan said 9-pt marking needs the header and legend to move.
  Probe 3 measured both ways on the unchanged tree: at 9 pt the strip fits with the bottom box 1 pt higher and nothing else
  moved (13 pin tests, 26 values, re-pinned), while the shifted layout would have cost 34 failures (36 reds, two of them the
  `pdfdetach` environment pair) and slide capacity. Item 7's premise survived but its mechanism was narrower and its remedy
  changed: the colour step sits at every 1 January whenever the window spans more than one year, not at the data-date line
  and not only when the window starts earlier — and confining the year shade to the header strip, not the plan's opaque lane
  tint, gave the uniformity the PDF already has.
* **Parallel builders collided only in byte pins, so the pins were set ONCE, on the merged tree, and the change was proved by
  CLASS.** Builders A (change text, columns), B (marking size) and C (web) touched disjoint source files; the merge conflicted
  only in digests each had re-pinned for its own change alone. The integrator took one side, re-recorded every pin on the
  merged tree with B's recording plugin (which first reproduced every old value on `eefc4d65`), and classified every exported
  PowerPoint, PDF and workbook against `main` part by part, object by object, cell by cell: 2,963 pairs, 0 unclassified, eight
  deliberately wrong files each refused. A pin you re-record has proved nothing; the class diff is the proof, and it is
  worth more than the builders' separate probes because it covers the combination.
* **"All modules pass" was a claim about a snapshot, and the integrator's run refuted it.** Builder C's note said every
  non-browser LODESTAR module passed after its lead-ruled change to the record (each slot's own status date); the integrator's
  run of the merged tree found three reds in `test_lodestar_drawn_dates.py` on premises the ruling had made stale (a duplicate
  JSON key the reader dropped; a carrier with no PRIOR date). The fix is tests-only and mutation-checked, but the lesson is the
  process one: re-run the FULL chunk after any late commit, not the touched files, and mark in the note which commit a run
  covers.
* **The CI split paid for itself on the first build.** Sharding the test job (ADR-0576) took the wait from about 3 hours to
  42 minutes on its own PR (#761: 12,156 passed = 12,130 + 26 new, skips and xfails identical), which made "nothing is
  green until CI is" affordable for a build that re-pins hundreds of byte values. It also surfaced build 1's own gap
  within the hour: 19 new browser cases SKIPPED in CI because they used Pillow, which no CI job installs — a test that
  only runs on the builder's machine is not a witness; the browser job's skip-is-failure rule caught it.

### 2026-12-18 — Splitting CI's test job: three of the plan's premises fell before any edit (ADR-0576, session A187)

* **What happened.** The plan to shard CI's 3-hour test job rested on three premises, each tested before the workflow was
  edited. Balance by file byte size: scored with per-module times read from the CI log's line timestamps, its worst
  shard was 46.0 min beside 28.6 min balanced by measured seconds. Run each shard under `--cov` and gate the combined
  data: pyproject's `fail_under = 70` reaches pytest-cov when `--cov-fail-under` is absent, so every partial shard
  would go red (measured: exit 1 at 3.19 %). `coverage combine <dir>`: it takes only `<data-file basename>.*`, so with
  another basename it combines nothing ("No data to combine"). Each premise was replaced (measured weights,
  `--cov-fail-under=0` in the shards, the default `.coverage` in the verdict job), and the combined report of a split
  subset came out byte-identical to one run's.
* **The lesson.** A split is a claim that nothing is lost. Prove it against the instrument's own count (pytest's
  collection, 13,921 = 13,921 node ids), not against the splitter's own listing. Treat every config default the split
  newly exposes (`fail_under`, the data-file basename) as a premise to measure. The CI log's per-line timestamps are a
  free per-module profiler.

### 2026-12-18 — A labelled test build delivered early beats a perfect build delivered late: the operator held nothing for fifteen hours (R-200, R-202)

* **What happened.** Session 20 ran five verify rounds on LODESTAR 2.5.0; each found a real, different PRODUCT defect, and
  each time the lead's time estimate was wrong. By ~12:13Z on 2026-12-18 the operator had held no build for
  about fifteen hours and asked "Is this stuck in a loop?". The build reached them at ~16:25Z; their test took about an
  hour and passed ("2.5.0 passes"), with nothing found that the hand-over had not already listed as a known issue. What
  only their machine could show — the compass on the Windows Desktop — they did not report, because they were not asked
  for it by name.
* **The lesson.** The operator's test runs on a machine we cannot reach and costs us nothing while it runs. Hand a
  labelled TEST build (named as a test, its known issues listed) early in every stage, beside the verify loops, not after
  them; and give the operator a short list of the things only their machine can show, each asked by name.

### 2026-12-18 — A build needs a stopping rule before it can end: every round found something, so "verify until clean" never ends (R-200, R-201)

* **What happened.** Rounds of builder -> verifier -> fixer -> second verifier each surfaced something real, and each
  verifier's new findings opened a new loop. Only after the operator's question did the lead write a stopping rule: after
  PRT-V, no new verifier before the cut; a PRODUCT finding on PRT's own change is fixed, everything else goes to the
  follow-up list, disclosed. It held: PRT-V's eight TEETH went to WP-3 as tests (no archive byte moved), the delivery
  probe's two pre-existing defects were disclosed as known issues, and the operator passed the build.
* **The lesson.** Write the stopping rule when the stage STARTS, with the plan: one verifier per stage, what its finding
  re-opens (a PRODUCT defect in the stage's own change) and what goes to the known-issues list (anything pre-existing or
  outside the change). A rule written after the operator asks is written too late.

### 2026-12-18 — A CPU-throttled browser cannot refute a race whose slow side is the server (R-198, R-199)

* **What happened.** CI's print-marking job went red on one witness: "Letter: prints 1 sheets, not 3". The lead's
  hypothesis was "the page printed before its slides arrived". To refute it the lead throttled the RENDERER's CPU six
  times; the page still printed 3 sheets, so the hypothesis was marked as fallen. It was right: the slides come from the
  in-process Python server's `/api/state`, which renderer throttling does not slow. A 150 ms delay on that ONE answer
  reproduced CI's exact signature, and the race was a real defect — a Ctrl+P before the answer printed slide 1 of K and
  nothing about the rest.
* **The lesson.** A refutation must slow the side the claim says is slow. Before running it, write down which process
  each check slows and which one the race runs through; delay the response (a route-level delay) when the server is the
  slow side. A check that cannot make the claim fail proves nothing (QC-1's last bullet).

### 2026-12-18 — A 3-hour CI run per carry was given up mid-build, and the defect it would have found arrived at the freeze (R-192, R-195, R-198)

* **What happened.** CI's test 3.11 / 3.13 jobs took about three hours a run on #738. DD's run was cancelled whole 87
  minutes in (cause unknown), and the lead stopped running CI per carry: the freeze head would get one full run for DD,
  R3 + R4, the icon and the version together. That one run found a new red (the print race above), so the freeze
  re-opened for a src fix and the archive was cut again.
* **The lesson.** A CI that is too slow to run on every carry moves each finding to the latest and dearest moment. Split
  the slow test job into parallel shards FIRST, in its own pull request from `main`, so every carry gets its own CI.

### 2026-12-18 — A dry run is not the run: `git apply --check` passed and `git apply -3` did not (R-193)

* **What happened.** The hand-off card said the R3 + R4 prototype "applies with -3, no conflict" on the combined tree; the
  lead had run only `--check`. The builder's real `git apply -3` returned rc=1 ("lacks the necessary blob") and one hunk
  had to be placed by hand.
* **The lesson.** Write in a card what was RUN ("`--check` passed"), not what it implies ("applies"); the next reader then
  knows to apply for real before building on it.

### 2026-12-18 — A gate is an instrument: the lead reset the tree under its own running gate (R-193)

* **What happened.** DD's local gate was started on the carry-in tree; the lead then ran `git reset` in the same tree for
  the next step. The gate read a tree that changed under it and its result was void; it was re-run on a settled tree
  (statics clean, 918 passed, 2 skipped).
* **The lesson.** QC-1's "never mutate the instrument" binds the lead too, not only the agents: a tree with a gate, a
  census or a verifier running on it is frozen until that run ends. Do the next step in a separate worktree.

### 2026-12-18 — A ruled "equivalence" is a claim, and a second verifier refuted it (R-189 -> R-192)

* **What happened.** A survivor mutant (a different date for the Compare Excel export) left the workbook byte-identical on
  the pair tested, so the lead ruled it an EQUIVALENCE ("the xlsx draws no data date") and a docstring pinned the reason.
  DD's Fable second verifier found the workbook's Notes sheet states the deck's slide count — and the count moves with
  the data date (6 of 12 ordered pairs). The product was right; the ruling and the docstring were wrong.
* **The lesson.** "Equivalent" is ADR-0564's strongest dismissal and needs the same proof as any claim: an argument over
  the whole input class, not one pair. Byte-identical on one pair is a sample; read every output the export writes.

### 2026-12-18 — A guard that fires on the lead's own fetch was RIGHT: a depth-1 fetch makes a graft boundary (R-191)

* **What happened.** To rebuild the installers in a fresh shallow clone the lead fetched the pinned MPXJ commit 163d1942
  with `--depth 1` — the step its own ruling (R-189) had written down. Three converter-pin guard tests went red: the
  commit was now a shallow GRAFT boundary, the exact artifact the guard (DoD 117, fixed for worktrees in #760) exists to
  refuse. With `--depth 2` they passed.
* **The lesson.** When a guard goes red after your own setup step, suspect the step before the guard. Fetch a pinned
  commit with its parent (`--depth 2`) where a guard judges it as a non-graft.

### 2026-12-17 — Two leads ran one round because the hand-off card did not say the old container was alive (R-190)

* **What happened.** Session 20 started in a new container the same minute session 19 handed off. The card said "IF THIS
  IS A NEW CONTAINER" re-run round 2; the new lead found no round-2 returns on disk and re-ran all of it. The OLD
  container had not died: its workflow finished and its results were pushed at 23:04Z, about two hours after the
  hand-off (20:55Z). Cost: about 2.1 M subagent tokens of duplicate work.
* **The lesson.** "This container is new" does not mean "the old one is gone". Before re-running a predecessor's
  in-flight work, read the predecessor's session status (`list_sessions` / `get_session`) and fetch the branch once more;
  a card that hands off live work names the workflow id and says how to tell whether it is still running.

### 2026-12-17 — Two blind Fable second verifiers of one round found different defects (R-190)

* **What happened.** Because the round ran twice (above), lanes R1 + R2 had two independent Fable second verifiers on the
  same tree. One found F-MEM (the depth scan kept one regex repeat frame per escape: a 31 KB PDF peaked the server at
  2,065 MB, and under a 1,500 MB limit a named refusal became a 500 — a regression the lane created); the other did not.
  They agreed on lane P and the icon.
* **The lesson.** n = 2 for "one Fable second verifier is not exhaustive". A verifier's clean verdict bounds what it
  looked at; memory under adversarial input is a dimension to name in the brief, not to hope for.

### 2026-12-17 — An instrument that is not committed is lost: the DD census was written three times (R-180 F4, R-189, R-191)

* **What happened.** DD's NUMBERS line (72 files, 10,375 shaded, 274 named) is judged by a census script. It lived in an
  agent's scratch and was lost with DD-F2's container; the next writer counted "shaded" differently (8,688 vs 10,375); it
  was lost AGAIN with a later container. The third writing pinned the clock, defined "shaded" in its docstring, and was
  committed as `session20/dd-instr/census_dd.py.txt` with its two outputs — and later verifiers reproduced it exactly.
* **The lesson.** A number's provenance includes the instrument that produced it. Commit the instrument (as `*.py.txt`
  under the notes, so the linter does not read it) in the same push as the number, with its clock and its definitions.

### 2026-12-17 — Green on 2026-12-12, red on 2026-12-17 with no code change: an open upper bound is a moving input; and a guard that reads `--git-dir` is blind in a worktree

* **What happened.** #738's code was 12 / 12 green on 2026-12-12. Re-run on 2026-12-17 (same code), test 3.11 / 3.13
  failed at mypy strict: CI had installed mypy 2.5.0, which narrows a conditional tuple to a fixed length. Fixed by an
  annotation; reproduced red / green in an isolated venv on both versions before touching the tree.
* **Then the fix's own rebuild carried a defect.** The installers rebuilt in a git worktree pinned MPXJ to the shallow
  graft commit — the guard built to refuse exactly that (DoD 117, "fired twice") looked for `shallow` under
  `--git-dir`, which in a worktree is `.git/worktrees/<name>`. Its test had the same blind spot, so it passed. Caught
  only by grepping the pinned ref in the rebuilt file against the previous one.
* **Lessons.** (1) A CI tool with an open upper bound (`>=2,<3`) is an input that moves without a commit: when unchanged
  code turns red, diff the TOOL versions first. (2) A guard that inspects repository internals must use
  `--git-common-dir` for anything that lives in the common `.git` (`shallow`, `config`, hooks) — and a guard's test
  that shares its helper logic shares its blind spot: the red was proved by running the test inside a worktree.
  (3) After any rebuild of a pinned artifact, diff the pins against the previous build, not only the tests.

### 2026-12-12 — A tool that runs another program must say WHICH program ran: the converter LODESTAR found was not the one it shipped with (lane CONV, R-132 … R-159)

* **What happened.** A TEST build handed without its `mpxj` folder converted the operator's `.mpp` with an installed POLARIS's
  July converter (it writes no work records). The reader then saw every task as "no work blocks" and shaded four bars across
  their recorded stops with no notice — on a real machine, in a real deck. Nothing on the page or console said which
  converter ran, so the operator's deck and our probe disagreed and three stories were told before their machine settled it.
* **What worked.** Pinning the converter (sha256 of the 25 files the JVM loads, in the archive's own code, held to `tools/mpxj` by
  a lockstep test), refusing any other by name, and NAMING the one that ran on the card and the console. On the operator's
  Windows machine the card named it and the four bars came back unshaded.
* **The lesson.** A program that delegates work to another program owns the identity of that program: check it, and say it.
  A record that carries no build identity is the same hole by another door (lane RS: the page now says a restored file's
  shading is the file's, not a reading).

### 2026-12-12 — A trial merge runs BOTH sides' test files: "printed and looked pixel-equal" is a claim about the pages looked at (R-149)

* **What happened.** The print hotfix's trial merge into #738 printed LODESTAR's deck and studio pixel-equal — but #738's own
  2,738-line deck print test never ran on the merged tree. After the real merge, 32 of its tests went red: rule B's new
  black-on-white bars no longer matched the deck strips' ink. Main's green CI could not see it (the file is #738's only).
* **What worked.** Red / green on the two trees before any fix (merged 9 failed, pre-merge 9 passed: the merge, not the browser);
  one rule for the ink instead of a second copy.

### 2026-12-12 — A red that "looks flaky" has a mechanism, and a new browser is a new input (R-140, R-141, R-144, R-150, R-154)

* **Stale bytecode** (two scratch modules of one name, size and mtime second: Python reused the first's `.pyc`); **procfs ESRCH**
  (a `/proc/<pid>/stat` read of a process reaped between `is_file()` and `read()`); **Chrome for Testing 160** (CI's unpinned
  Playwright) moved two mutation twins' exact sheet sets — a relaxed twin keeps its EXACT claim on the browser it was measured
  on (the first relaxation let a half-reading checker pass: an independent review caught it); **"no runner, no steps"** on a
  repository made private was GitHub billing, not code. Each was reproduced before it was fixed; none was called a flake.

### 2026-12-11 — "page.pdf shows it" is a claim about page.pdf: the print dialog has inputs a headless PDF never sees (ADR-0568)

* **What happened.** ADR-0565 measured Margins "None" through Playwright's `margin=0` and wrote the real dialog's None
  UNVERIFIED. Driven through its own controls (Chromium 158 headed under Xvfb), the dialog's None put the margin boxes
  off the paper: sheets 2..n-1 of every multi-sheet POLARIS page printed with no marking (`/help` Letter 2-22 of 23).
* **The dialog's inputs, found one by one:** its margin type; the hidden "Headers and footers" default at Minimum;
  the screen's Size (a root zoom); a chart in full screen (the top layer); how far the page is SCROLLED when the print
  starts (at None Chromium clips the fixed layer's foot by a band that grows with the offset — `page.pdf` never clips);
  "Selection only". Each printed unmarked sheets. Two of them — the scroll clip and "Selection only" — `page.pdf`
  cannot show at all; the others it shows only once the input is injected by hand (an `@page` margin, a zoom, a
  full-screen element).
* **What worked.** Measuring each candidate fix in the real dialog before choosing (the full-screen exit alone is a
  race that `page.pdf` loses), and letting CI's witnesses read the EVENT (the scroll offset and the selection inside
  `beforeprint`'s own evaluate) where the paper cannot show it.
* **The lesson.** A headless PDF is a faithful witness only of the inputs it shares with the real path, and only after
  that is measured, sheet for sheet. Write "page.pdf shows it" — never "the print shows it" — and list the inputs the
  route cannot see beside the claim.

### 2026-12-11 — A test whose verdict depends on what the machine's PATH folders hold is a test of the machine (R-120)

* **What happened.** Five agents and an independent reviewer ran lane S's tool-lookup tests green in one container;
  on GitHub's runner six failed: the tests set PATH to `.:/usr/bin:/bin` and the runner has a real `/usr/bin/pwsh` and
  `/usr/bin/xdg-open`, which the rule rightly found. The product was right; the tests assumed an empty `/usr/bin`.
* **What worked.** Reproducing it here by planting the two programs in `/usr/bin` (the same six red), then giving each
  case an empty folder of its own beside the planted one — green with and without, no assert changed.
* **The lesson.** The container is not the runner. A test may only depend on folders it made itself.

### 2026-12-11 — A fail-closed rule stated as a list of BAD inputs is never complete: state the GOOD inputs and check them first (R-114)

* **What happened.** LODESTAR's reader (on #738) had to withhold a task's work pauses wherever it cannot read the
  calendar faithfully. Stated as "withhold when the calendar is X, Y or Z", it was reopened three times by three
  re-verifiers, each with the next hand-built calendar shape the list missed — each a hidden stop shaded as work.
* **What worked.** An ALLOWLIST checked before any pause is judged — the shapes the reader reads exactly, a closed list
  written beside the check — with a census of every committed schedule deciding its reach (0 rejected), then ONE
  traversal so the check and the read cannot disagree (R-117).
* **The lesson.** Enumerate what you read exactly, not what you misread: the space of wrong inputs is unbounded.

### 2026-12-11 — The lead's own words are testimony too: a ruling wider than its evidence, and a version shown that is not the version run (R-123, R-133, R-135)

* **What happened.** (1) R-123 ruled "no date covered by two exception entries" citing a prototype whose census was 0;
  the prototype carried a carve-out the wording dropped, and as worded it withheld 1,401 committed tasks (R-124
  corrected it). (2) R-133 refuted "an old POLARIS converter ran" because the operator's desktop POLARIS shows
  1.0.294; R-135 measured the opposite — LODESTAR's bridge had found the INSTALLED POLARIS folder's converter (a July
  class that writes no work blocks), which is not the program the desktop icon runs.
* **The lesson.** A ruling cites its evidence and says no more than it; a version string names the program that showed
  it, not the files another program will find. Check the artefact actually used (its path and its hash).

### 2026-12-10 — A default stated without a measurement is a claim about one day: re-read `get_session` at the start of every session (ADR-0567)

* **What happened.** ADR-0564 decision 4 committed a 1M window for Opus 5.5 and Sonnet 5.5 and said, in a
  parenthesis, "(Fable already defaults to 1M)". On 2026-12-10 a Fable 5.2 cloud session created at 13:00Z from `main`
  began with `get_session` reporting `max_tokens` 400,000 and `autocompact_state` source "experiment". It was at 72 % of
  its wall (264,623 of 368,000) within about 90 minutes, before any build work.
* **What was tried.** `/autocompact 1m` moved it to 1,000,000 (`source` "settings"), but it wrote only the container's
  own `~/.claude/settings.json`, which does not outlive the session — ADR-0564's Context bullet "`/autocompact 1m` does not last", met again.
  The operator asked for 1M on every model, and a `claude-fable-5-2` entry went into the repo's `.claude/settings.json`.
* **What is not known.** Whether a project-file entry beats the "experiment" source in a NEW session was not tested;
  it is UNVERIFIED in ADR-0567, and the next Fable 5.2 session's first `get_session` settles it.
* **The lesson.** A default stated without a measurement — in a document, or carried over from one earlier session — is a claim about one day (ADR-0564's own Context already said every new cloud session started at the 400k default, and its decision 4 said the opposite of Fable in a parenthesis),
  and a parenthesis in an ADR carries it into later sessions as though it were measured. Read `get_session` at the
  start of every session, name the number, and write what it came from. The correction is made by a new ADR that
  names the old one, with the number and the date.

### 2026-12-09 — A merge-ahead trial is where a cross-PR defect shows: run the incoming guard over the build's own pages before either merges (R-70 … R-73, session A180)

* **What happened.** #757 (ADR-0566, the print guard for browsers without `@page` margin boxes) was green, verified
  twice, and Codex found nothing. Before merging it, the lead trial-merged it into the build (#738) and had a verifier
  print the build's NEW page — the One-Pager deck — under the guard's own not-Chromium simulation: ONE sheet with the
  notice and NO marking. The deck's print rule hid every body child but its own sheets; the guard had only exempted its
  bars from its own hide rule. Each pull request's suite was green; the defect lived only in their combination.
* **The fix went to the source, as a class** (R-70, R-71): the guard now forces what it relies on and its hide rule
  wins too, each as an id-boosted unlayered rule plus a copy in `@layer` (a layered `!important` beats any unlayered
  one). Then the build pins the combination with its own deck test (R-73).
* **Two verify rounds still found test teeth missing after a green, correct product** (R-72, R-73): an id that only
  matters where `@layer` is not parsed had no test able to fail; a class test's page depended on test order; the
  build's deck test went red only when BOTH force copies were gone. A shape below the rule's own specificity cannot
  test the part of the rule that out-ranks it — pick the hostile shape from the specificity you claim to beat.
* **Environment traps paid for:** an editable install points every worktree at ONE tree — run with
  `PYTHONPATH=<tree>/src` and print `schedule_forensics.__file__`; this clone is shallow, so the installer builder's
  `SF_MPXJ_REF=163d1942…` needs `git fetch --depth=1 origin 163d1942…` first (it refuses an unverifiable ref, rightly);
  `git rerere` (enabled in the common config) replays a resolution only for an identical conflict.
* **The lesson:** before merging a pull request that a long-running build will absorb, trial-merge it into the build
  and run its guard over the build's pages — the incoming change's tests cannot see pages that only the build has, and
  the build's tests cannot see a guard that is not there yet.

### 2026-12-09 — A guard must FORCE what it relies on, not merely exempt it from its own rule (R-70, R-71)

* **What happened.** ADR-0566's print guard hid every body child but the two marking bars and the notice — it
  EXEMPTED the bars from its own hide rule and trusted them to stay. #738's One-Pager deck brings its own print rule,
  `body.op-paged>:not(.op-print-pages){display:none!important}`; on a trial merge the guard's one sheet held the notice
  alone, both bars `display:none`: in a browser without margin boxes, a sheet with no marking. Every test of the guard
  was green, because no page on `main` had such a rule.
* **The class, not the case.** The fix was written against the class — any page print rule that hides the body's
  children — and proved on `main`'s own pages with injected rules of three shapes (18 of 18 red by name before, 0
  after), not only against #738's selector.
* **Which mechanism wins was measured, not assumed.** An `!important` declaration in a cascade layer beats an unlayered
  `!important` one of any specificity (Chromium 158: the layer alone held against a two-id selector); an id in
  `:not()` lifts an unlayered fallback above a class-only rule — NOT "any" (R-72 below: the first evidence for the id
  could not test it) — and a two-id selector still beats it, so each piece has its own twin.
* **A fix can silently disarm an old mutant.** The twin "the notice without the marking" removed the exemption; once
  the force existed, that mutant printed a clean sheet (`[]`). A mutation twin is a mutant of the CURRENT code: when
  the protection gains a second layer, the twin must remove both.
* **The lesson:** whatever a safety output depends on, the guard asserts directly (here: displayed, whatever the page
  says); an exemption only says "not by me". And when the protection is fixed, re-attack its converse — here a page
  rule that forces content displayed above the guard's specificity still broke it (measured: `/help` 21 sheets).
* **The converse, closed the same way (R-71).** The hide rule now has the same two holds as the force (an id-boosted
  unlayered copy, a copy in the layer): on the R-70 tree 12 of 24 force-show cases were red by name, after it 0. Two
  things fell on the way. The hide rule's specificity was written as 0,2,2 and is 0,3,2 — measured with a 0,3,1 and a
  0,3,2 force-show, not counted by eye. And the "is the hostile rule applied?" check first measured 0 for every shape:
  `document.adoptedStyleSheets` is a LIVE array, so a copy taken by reference lost the sheet it meant to toggle. The
  check failed closed (`changed > 0`), which is why a broken instrument stopped the run instead of passing it.
* **A SURVIVED row is only as good as the check that was capable of refuting it (R-72).** R-70's QC-3 table recorded
  "an id in `:not()` lets an unlayered rule out-rank any class-only page rule" as SURVIVED on two hostile shapes that
  sit BELOW the id-less rule (0,0,1 and 0,2,1 against 0,2,2): they pass with or without the id. The verifier took the
  id out (a mutant of the new code) and the suite stayed green on every product assert; only a shape between the two
  specificities (0,5,1, class-only) tests the id — measured, red by name on the mutant, clean on the fix. Before
  writing SURVIVED, mutate the thing the row is about and see which assert goes red. Second R-72 lesson: a case that
  names "the default page" must not borrow a shared session's state from an earlier case — `/onepager` printed the
  empty-window page in a whole-module run and the default one in a selected run; the fix clears the state and asserts
  the page drew its slide, so the case fails by name if the premise slips.

### 2026-12-09 — A fallback that depends on the reader's browser must fail CLOSED and be simulated, and a "same print" claim needs a baseline that is not the thing changed

* **What happened.** ADR-0565's every-sheet marking is drawn in `@page` margin boxes, which only Chromium paints; the
  launcher opens the OS default browser. R-69: any browser not SHOWN to be Chromium 131+ (`navigator.userAgentData`
  brands) prints ONE sheet — the bars and a notice — and nothing else (ADR-0566).
* **Simulate what you cannot run.** No Firefox or Safari here: an init script deleting `Navigator.prototype.userAgentData`
  makes Chromium the browser that is not shown to be Chromium; its margin boxes still paint, so the check reads the
  CONTENT AREA (what a margin-box-less browser prints) and says so. The brand decision is tested on spoofed lists.
* **Inherited ink is the page's ink.** The notice inherited the print block's black on every `_page` route, but the
  boot screen's own grey printed it at 2.6:1 — found only because the check measured the paper on a second document.
* **"Unchanged" needs an independent baseline.** Two prints of one page differ (the sysmon HUD's text); `/` differs
  even between two servers of the SAME old tree (an animated shape). The suite strips the change out of the page in place
  and prints again (HUD frozen); a scratch run served the old tree and the new side by side — 20 of 24 identical, the
  other 4 the same noise the old tree shows against itself.
* **A playwright route handler with a defaulted second parameter is called with `(route, request)`:** the request
  overwrote the closure. Build handlers with a factory.
* **The lesson:** a protection that depends on the client must default to the safe output and be lifted only by positive
  evidence — and its cost (here: Chromium with scripting off prints the notice) belongs in the ADR, measured.

### 2026-12-09 — A fix round closes the instance it is handed; say the CLASS, or the next verifier finds its twin (G6 / Pe, #756; session A179)

* **What happened.** Four verify rounds in a row found a LAW 1 guard that ran a CUI session only: the studio's printed strips
  (C1), the two programs' export routes (A2), then the K = 1 print path. Each fixer closed exactly the case it was named,
  and the next verifier found the same hole one sink or one K away. Ruling R-65 stopped it by naming the class: EVERY
  marking assertion runs under a CUI AND an UNCLASSIFIED session, on both programs, on every sink, at K = 1 and K >= 2.
  #756 showed the same shape in its paper check: words and place were pinned, then size (a 1 pt marking passed), then
  alpha (a 6 % marking passed).
* **Also paid for:** marking a draft ready starts a Codex review that lands about six minutes later — after an immediate
  merge. And this machine type restarted the container four times in eight hours; `/tmp`, the worktrees and pip survived
  every time, so `Workflow({scriptPath, args, resumeFromRunId})` lost only the agent in flight.
* **Rule:** a fixer's brief names the CLASS a defect belongs to (every session kind, every sink, every K), and its
  re-verify re-runs every mutant named so far. Read the bot reviewer before the merge, not after.

### 2026-12-08 (e) — The dev install can bring a Playwright that cannot launch the machine's browser (session A179)

* **What happened.** On a new cloud machine, `pip install -e '.[dev,browser]'` resolved `playwright>=1.45,<2` to 1.65.3.
  Its driver's `browsers.json` names chromium build 1255 (Chrome 159, the one CI runs). This machine ships only build 1243
  (Chrome 158, under `/opt/pw-browsers`, the build Node's `playwright-core` 1.63.0 names), so every browser test would have
  died at launch, before one assertion ran. (A178 found the browser download host blocked; not retried here.)
* **What worked.** Reading the two `browsers.json` files side by side, then `pip install 'playwright==1.63.0'`: a launch
  printed `chromium 158.0.8127.88`.
* **Rule:** after installing the dev extras on a new machine, launch the browser ONCE and print its version before any
  browser test or agent runs. If it fails, pin the Python package to the version whose `browsers.json` names the build on
  disk; never `playwright install` here. A green browser run here is Chrome 158; CI's is Chrome 159 — a difference beside
  the fonts of entry (d), and one more reason a local green is not CI's green.

### 2026-12-08 (d) — A number measured in one browser's fonts is a claim about that machine: CI's runner has other faces (R-57, R-59, PR #756)

* **Three times in one afternoon** a print test green on the build machine went red on CI's browser job, and each time the
  font set was the cause:
  - Pj's "the sheet holds as many texts as the screen" (a count that moves with the render scale);
  - the same check again once it compared text by text, because on CI's Chrome 159 the screen and the off-screen sheet pick
    DIFFERENT fallback faces for full-width glyphs (a title 869 units on one, past its 930-unit cell on the other);
  - #756's "/help prints 21 sheets" (22 on CI).
  Each test was right about the product (nothing was cut on paper) and wrong about the machine.
* **What worked.** A fontconfig file holding only the runner's font packages (read off the job log's `--with-deps` install)
  reproduced the first and showed the second's mechanism. It also turned up a REAL product defect: a translated label was
  never re-fitted (R-57). Chrome 159 itself could not be downloaded here, so the last one is judged by reasoning plus CI.
* **Rule:** a test may assert a property (every sheet marked; every text inside its slide; a sheet's painter consistent with
  its own measurements), never a count or a cross-context equality measured on one machine's fonts. Where a count is needed,
  derive it from the artifact under test. Run every new browser test under the runner's font set before the first push
  (`notes/PjCI-fonts-ci3.conf.txt` on PR #738's branch).

### 2026-12-08 (c) — A blind A/B replay settles "which model verifies" in one run; and a different model finds different things (ADR-0564's gate, R-56)

* **The replay.** Opus 5.5, effort high, got Fable's Pj-v1 verifier brief word for word. It ran against the very tree Pj-v1
  judged (H5 plus the builder's diff, checked file by file). Its sandbox held only what Pj-v1 could read; the rulings were
  cut before R-54. Fable had found 2 PRODUCT defects. Opus found neither as a defect: it never tried the 120-character name
  cap in wide glyphs, and it MEASURED the full-screen overflow (193 px at 1920) but passed it to the lead as "a ruling",
  because the brief did not name a remedy. The gate in ADR-0564 decision 1 fell. Cost: one agent, about 40 minutes.
* **What Opus found that Fable did not:** a LAW 1 print gap that predates the build. A POLARIS page that prints to
  several sheets marks only the first and the last; the lead reproduced it on /onepager with a window that holds nothing
  (6 sheets, task names on 2-5, no marking) and on /help (21 sheets). It also found three test gaps. Two models on one
  brief overlap less than expected: the second verifier's value is partly that it is a different reader.
* **Rule:** before moving a role to a cheaper model, replay ONE real past run blind and count what it finds. n = 1 is
  thin, so re-run it before changing the rule back. And "the brief names no remedy" is not a reason to call a measured
  failure of a brief's own requirement anything but a defect.

### 2026-12-08 (b) — A fix that RECORDS a behaviour change has slipped it past the brief; a finding "for the lead" inside a running workflow reaches no lead (G5 join, session A178)

* **The fix was the defect.** Pj-v1 found that the One-Pager's arrows could not page in full screen on a wide screen.
  Fix-v1-r1 cured it with `.cf-frame:fullscreen .op-host{max-width:none}` at EVERY K, and it RECORDED in its return
  that a ONE-slide list's full screen changed too. The brief said "At K = 1 nothing changes on screen". Three
  first-verifier rounds passed it, because a recorded change reads as a decision someone already made. The second
  independent verifier (Pj-v2, 11:52Z) wrote it up as a "FINDING for the lead". Its re-verify (Pj-v2-r1, 13:12Z)
  finally called it a PRODUCT defect, and fix-v2-r2 scoped the rule to a deck: `:has(+ .op-pager)`. Ruled in R-55.
* **Nobody was there to read the finding.** The workflow script logs only PASS / FIX-NEEDED / STOP. A finding
  addressed to the lead inside a FIX-NEEDED return rides on to the next agent, and the lead (busy with an audit) saw
  it only at the join, after it had already been fixed. Rule for the next scripts:
  - A return gets a `lead_ruling_needed` field.
  - The chain stops when the field is non-empty.
  - A fixer that changes behaviour beyond its defect returns STOP, not a RECORD.
* **This refutes this morning's sample.** The rules audit had found no re-verify round that caught a wrong-output
  defect (n of about 4–5). This one did. The cap proposed in the audit (item 2) is amended in
  `RULES-AUDIT-2026-12-08.md`: without the two parts above it would have shipped the K = 1 change unruled.
* **What paid:** the second verifier measured K = 1 against H5's OWN static files served side by side, in both
  full-screen modes (`probes/fs_scope.py`: the frame's scroll and client widths, the host's computed max-width), and
  looked at both screenshots. H5 gave 2077 / 1884 / "1400px", the build 1884 / 1884 / "none". That turned a "record"
  into a measured difference. (Its 17-property DOM diff at K = 1 was EQUAL: that diff never entered full screen.)

### 2026-12-08 — Measure the process like the product: where the tokens went, which round found what, and what the meter mistook for a wall (rules audit, session A178)

* **Helpers are the bill; the rounds after the first are most of it.** This session's 70 helper agents were about 96 % of
  the spend (list-price $). By role: verify about 38 %, fix 25 %, plan attack 18 %, build 18 %. In sessions 10-12, every
  wrong-output defect came from a FIRST-round verify (Pj-v1, Pa-v1) or from the first pass of the one independent second
  verifier (D2a-v2-A: a ZeroDivisionError the lead's own line-by-line read had missed). No re-verify round found one,
  with n of about 4-5. Stage Ps ran about nine verify rounds for 102 product lines and found no product defect. But
  re-verify rounds did find LAW-1 test gaps outside the fix diff (Ps-v1-r1). So a cap on rounds must still re-run the
  LAW and numbers guards. See `wip/notes/session12/RULES-AUDIT-2026-12-08.md`. (CORRECTED the same day, entry (b) above:
  a re-verify round, Pj-v2-r1, did find a PRODUCT defect, one that a fix had put in.)
* **The 5-minute prompt cache expires inside an agent's long test run.** 37 full cache re-writes in agents came after
  more than 300 s of silence (median 405 s), about 14 % of agent $. A blocking `pytest` or browser run over about
  4.5 minutes pays for the whole context again. Run it in the background and check it within 4 minutes.
* **Idle compaction is not a wall.** "Compacted using a summary written while you were away" fired twice, at about 450k
  tokens and after about 1 hour idle, the second time after `/autocompact 1m`. The token guardian recorded the first one
  as a MEASURED wall (451,722) and called a false TRIP; the real threshold was 901,600. A compaction event says when it
  fired, not where the limit is: read `get_session`.
* **The attack on the audit was worth it.** The Opus critic refuted three premises of the lead's own draft: that CI was
  red only because of stale installers, that docs commits were the ritual (they were working notes), and that
  routing saves tokens (it saves $ and Fable-meter use, not raw tokens). It also found a stray
  `tests/web/test_onepager_source.py.orig` that the lead had committed and that nine verify rounds never saw.
  **Rule:** a verifier reads the diff it was given. A `git ls-files` census of the commit is a separate check.

### 2026-12-08 — A marking in the page's flow is a marking on two sheets: read the PAPER, sheet by sheet, before trusting "every page is marked"

* **What happened.** The CUI bars top and bottom of every POLARIS page are ordinary blocks in the flow, so a page that
  printed to 21 sheets carried them on sheet 1 and sheet 21 (`/help`: `[1, 0 x 19, 1]`) — and on `/analysis` the LAST
  sheet was unmarked too (content after the bottom bar). Every screen-side test of the bars was green the whole time.
* **What fell.** `position:fixed` bars repeat on every sheet but sit over the content; table header/footer groups do not
  repeat here; `string-set` does not exist in Chromium 158. What survived: `@page` margin boxes in a NAMED page chosen
  by the bar's own class (`:root:has(>body>.cui-banner.cui){page:cui}`) — outside the content area, every sheet.
* **Legibility is a separate claim.** With background graphics off (Chrome's default) the bar's light ink printed at
  3.76:1, and in jarvis at ~1:1 — its fixed `mix-blend-mode:screen` scanline whites out the whole printed page area.
  A computed-style contrast check passes all of that; only the raster of the printed sheet showed it.
* **The instrument needs no poppler.** A std-lib PDF reader (xref, `/Length` streams, `ToUnicode`, the CTM) gives each
  sheet's text lines with their height and ink; it agreed with `pdftotext` on 16 PDFs before the test trusted it.
* **The lesson:** a compliance property stated per PAGE ("CUI bars on every page and every print") must be measured per
  SHEET, on the paper, in every theme — and a screen-identical claim is proven inside one page (rules removed and
  restored in one synchronous step), never across two loads, where live meters make every diff noise.

### 2026-12-08 — A pin keyed on a statement's wording goes silent when the fix rewords the statement: mutate the NEW text, not only the old

* **What happened.** ADR-0564 retired three strict xfails (A0923-TST-002 / -004 / -005) by correcting the skill text they
  read. Each test checks a statement only when its phrasing matches (TST-005's ruff check looks for "which resolves
  `ruff…` to the latest"). The first rewrite said "to the newest 0.16.x": the test went GREEN, and a mutant that put
  a wrong bound into the new sentence stayed GREEN too — the check had switched itself off.
* **What worked.** Mutating the NEW text, after the red-on-old / green-on-new pair: the silent mutant exposed it, the
  wording was put back inside the pattern, and the mutant went red by name.
* **The lesson.** Red on the old text and green on the new is not enough for a statement-keyed pin: the green can come
  from the statement having left the pin's sight. Mutate the corrected statement and watch the pin go red, and say in
  the test which statements it still holds (TST-005 now holds one of its four).

### 2026-12-07 (b) — A split's counts must sum to the whole; stop a workflow only between read-only steps; a ruling that says two strings are equal is a premise, not a fact (LODESTAR 2.5, G4)

* **`--ignore-glob='tests/test_*.py'` dropped a directory.** The whole suite was split in two chunks (`tests/web tests/lodestar
  tests/desktop tests/test_*.py` | the rest). The second chunk ignored `tests/test_*.py` with `--ignore-glob`, whose `*` matches
  `/` (fnmatch), so `tests/test_projects/` (73 tests) fell out of BOTH chunks. The chunks read 5,130 + 6,710 = 11,840 against a
  collect total of 11,913; the rule "the chunks' counts sum to `--collect-only`'s total" caught it before a result was read, and
  the 73 ran as a third chunk. **Rule:** split with `--ignore=<dir>` per directory, never a glob that can cross a path separator,
  and print the three numbers before the run starts.
* **Coverage over chunks needs one data file each.** Two `--cov` runs in the same tree write the same `.coverage`; and
  `--cov-fail-under=70` on one chunk judges a fraction of the suite. Each chunk ran with its own `COVERAGE_FILE` and
  `--cov-fail-under=0`; then `coverage combine` and `coverage report --fail-under=70` judged the whole (96.47 %).
* **Stopping a workflow is safe only while every agent in flight is read-only.** At 91 % of the weekly limit the operator chose
  "Trim it". By the time the trim was ready both running checks had returned and both FIXERS were editing their worktrees;
  stopping then would have left two half-changed trees. The lead waited for the two fixers, then stopped the run while only the
  next (read-only) re-verifies were in flight, and launched the trimmed remainder (one independent second check each) as a new
  workflow, so nothing depended on positional resume across two interleaved chains.
* **A ruling's premise fell on the builder's first probe, and the STOP rule did its job.** R-32 said the studio's printed sheet
  should carry "the same string the exports hand `source=`", using `model.prov` only if proven equal. It was not equal
  ("SOURCE: long.xlsx · DATA DATE …" vs "Source: long.xlsx · 130 items · generated … by LODESTAR"), and the producer was local to a
  file no G4 stage owned. The builder stopped that part and asked; the lead deferred it to one ruling for both programs (R-39), and
  G5's critic found its owner (a pre-stage, R-42). A ruling written as "X is the same as Y" is a hypothesis until a probe prints both.

### 2026-12-07 (c) — A line held at one K, one count or one route is open at the others; the lead's own addendum fell on seven points; a model switch keeps running agents (LODESTAR 2.5, stage Ps)

- **What happened.** Stage Ps moved four copies of the slides' source line into one function and put the line on POLARIS²'s page. Six
  independent verifies in a row found the PRODUCT right (up to 112 exports byte-identical to the old ones) and the TESTS short, each
  time by a new mutant of the same family: the PDF route with a date window set; a deck of two slides or more under a window; one
  item; a private copy in the frozen words; a same-named local function; and last, the plain default state with no window at all.
- **Lesson 1.** A test of a line, a count or a word holds it at K = 1 AND K >= 2, with a window that leaves items off AND without
  one, at ONE item, through the route the program really takes — and holds the IDENTITY of the shared function at each site, so a
  private copy in the right words is still seen. Write that matrix first; six fix rounds wrote it one cell at a time.
- **Lesson 2.** A stand-in that accepts any argument proves nothing about the argument: keep one unpatched control per stand-in.
- **Lesson 3 (QC-3 on the lead).** The lead's two G5 addenda — written from its own rulings — fell on seven points under attack on
  the real head: a state key placed where an ungranted pin forbids it; a test file name the server's cleaner cuts at the slash; a
  headline count one of the two pages does not have; a "search the PDF bytes" check that can never fail (the text is font-encoded);
  a print pin that never fires the print; a preview that prints a slide under the committed state's line; a translation pass that
  would have sent the sheet's source line to the model. An instruction is a plan: attack it before it is built from.
- **Lesson 4.** A comment about what a later stage will do is false at this head unless it names the stage and says "will".
- **Lesson 5.** Switching the session's model mid-run left both running workflows untouched (their agents name their model).
- **How to apply.** `_COMMON-R4.txt`'s G5 block carries lessons 1, 2 and 4 to every builder, verifier and fixer.

### 2026-12-07 — Two container restarts lost nothing that was on disk; "stopped" is not "lost"; a mutant's threshold is caught only by a real gap smaller than it (LODESTAR 2.5, G3)

* **A restart stops every agent, not their work.** The container restarted at ~07:42Z and again at ~08:10Z; both times
  `/tmp` (the scratchpad, the worktrees, the notes) survived, and the agents' notes, written AS THEY WENT, showed both
  interrupted fixers had already finished: their tests built, red by name under each mutant, green on the build. Relaunching
  the "stopped" chain from its run id would have re-run a finished fixer on a file it had already changed (a duplicate test
  at best). **Rule:** after a restart read the journal AND the on-disk notes first; relaunch only the steps no note records
  as done, with prompts that say what the predecessor finished.
* **A verify that finds only test gaps is closed by the fixer's red-by-name proof plus the lead's re-run** — but each round
  found a smaller gap. The done mark ("only where the part stops short of the bar's end", `px < x1`) survived a mutant
  that tolerated half a point, then one that tolerated a tenth, because the tests' "nearly done" bars were 0.18 pt short.
  A threshold mutant is caught only by a REAL case whose gap is smaller than the threshold (a 31-year bar done to the day
  before is 0.073 pt short); below the smallest gap a schedule can produce the mutant is equivalent in practice — say so.
* **The lead's carry-in found one more red the builders' gates passed:** `ruff check .` (B905, `zip()` without `strict=`)
  on a line a fixer added after its own gate ran. The gate is a property of the final tree, not of each agent's step.
* **A stage boundary drawn by a plan can hide a file.** `tests/reports/test_onepager_painters_render.py` pinned the
  one-slide-with-rows-left-off export in eight tests that neither PLAN-R's Px row nor the draft named; the builder found it
  red, asked for it by name (OWNS-CHANGE), and the lead re-ran it before granting it (R-26).

### 2026-12-06 — A regression SUBSET is a claim about where the breakage can be; a worktree imports the checkout's package; an oracle older than the feature is the first suspect, and a fixer cannot fix what it does not own (LODESTAR 2.5, G1 / G2)

* **The G1 push went red on four tests no one ran.** Session A176's carry-in ran the named regression subset
  (`tests/reports tests/lodestar tests/web/test_monolith_split_contract.py`, "4433 passed") and pushed `e3c2e81`. CI's
  whole-suite jobs (3.11, 3.13, floor) all failed the SAME four: the round-site ledger twice and the audit report's
  census (D2a added `round(part, 6)` and `round(k / days, 6)`), and the installer lockstep (any change under `src/` makes
  the embedded wheel stale). A subset is a claim that nothing outside it can break; repo-wide guards break on
  ANY src change. **Rule:** before every push run the whole suite as CI's `test` job runs it (`pytest --cov=…
  --cov-fail-under=70`), and read CI's own result on the previous push at the start of a session — A177 found G1's
  reds eleven hours after they were posted.
* **A worktree imports the checkout's package.** In `git worktree add` trees of this repo a bare
  `import schedule_forensics` resolves to the MAIN checkout's editable install, so a pytest run there silently tests
  the old source. Every measurement sets `PYTHONPATH=<tree>/src:<tree>/tests` and prints `__file__` (paid on
  2026-12-03 too; caught before a number was read this time).
* **The installer builder misreads a worktree.** `build_installers.py`'s MPXJ ref read `git rev-parse --git-dir`
  (worktree-private) and pinned the clone's SHALLOW boundary; `tests/installer` passed 75/75 with the wrong pin. The
  fixer rebuilt with the right ref (the last commit touching the vendored converter, tree equal to HEAD's) and proved
  every installer byte-identical to HEAD's outside the payload. Not fixed in `tools/` (out of scope): build installers
  from a full checkout, or check MPXJ_REF against HEAD's.
* **When a new feature reds an old oracle, suspect the oracle first — and prove it.** Pa's three STOPs and the join's
  fourth were all oracle defects: `dates_not_once` predated the extras run, d.19 keyed a row by (lane, name) and two
  'Structures' rows collided, a one-slide deck was charged the old slide's own faults, and d.19 ignored the case's
  date window that the product honours on purpose. Each ruling was applied only after an attacker FAILED to refute its
  premise by independent geometry; one proposed fix (judge by the layout's own `t0`/`t1`) was refused because it would
  have let the oracle agree with the product by construction.
* **A fixer cannot fix outside its OWNS, so the lead rules BEFORE the next round.** Two fix rounds were spent on a
  defect in a file the fixers were not granted; the rulings file is re-read by every agent at its start, so a ruling
  appended mid-workflow reached the next fixer and closed it.
* **A twin that asserts a bug as its "premise" pins the bug.** A matching twin asserted that 'Pour (phase 2)''s
  left-off entry names 'Pour' — the very prefix bug F1 then fixed; the twin went red and had to be rewritten.
* **An independent model is a question, not a verdict.** A verifier's model said 11 decks could be 0.5 pt larger; the
  investigation showed the model had switched on a window-only rule and dropped a status column (hand-built decks at
  the bigger size carried 1–20 page faults). The product stood.
* **A wall-clock bound in a suite that CI runs under coverage measures the tracer.** R-9's two deck time tests (3 s, 10 s)
  passed untraced (0.7 s / 4.5 s) and failed under CI's own `--cov` command (2.91 s / 12.92 s here). It surfaced only
  because the whole run with coverage hit the 2-hour background-command limit at 93 %: its progress dots, mapped to
  `pytest --collect-only` order, named the one unexplained red. Fixed (R-20): the deck is timed in a child interpreter
  PROVEN untraced (pytest-cov's `COV_CORE_*` and coverage's `COVERAGE_*` stripped; the child asserts `sys.gettrace()`, no
  `coverage` import and no `sys.monitoring` tool) — and a sleep injected into the product still turns it red. The whole
  suite here no longer fits one background command: run it in chunks whose counts sum to the collection count.

### 2026-12-04 — A weekly limit kills agents mid-stage; the whole tree is linted, docs included; "the defaults say nothing" is false for repr; the attack paid for itself

* **A weekly rate limit is a kill switch, not a slowdown.** `get_session`'s `rate_limit_info` said `seven_day` /
  `allowed_warning` at 04:07Z; two workflows and four agents were launched anyway, and at ~05:55Z the model's weekly
  limit stopped all six mid-stage. What survived was what each had written to disk AS IT WENT: one writer's applied
  documents and five green suite chunks, a planner's maps and plan; a workflow resumed from its journal served three
  finished agents from cache. Two attackers and a reviser died before writing a line and were re-run from zero.
  **The lesson:** read `rate_limit_info` before a fan-out, and brief every agent to keep notes and partial output
  on disk with "the exact next step", so a successor resumes instead of restarting.
* **CI lints the WHOLE tree — a `.py` kept as notes under `docs/` included.** Stage B0's derivation script was
  committed as `…/wip/notes/session5/B0-derive_record_2_2.py`; the lead had linted only the new test file, and CI's
  `ruff check .` (ADR-0347: the whole tree) would have failed on 16 findings. Kept verbatim as `.py.txt` instead
  (`3ec767cd`). **The lesson:** before EVERY commit run the commands CLAUDE.md names, on the whole tree — never a
  file-scoped substitute — and a script kept as a record is a `.txt`, not a module. The same day it bit a second
  way: ruff 0.16 FORMATS the Python inside a Markdown ```` ```python ```` fence, so the probe scripts kept verbatim in
  `wip/notes/session5/probes/*.md` failed `ruff format --check .` until their fences said `text` (caught before the
  commit, by the whole-tree run).
* **"Every default says nothing" is false for `repr`, `asdict` and `hash`.** Stage B1 added four fields to
  `OnePagerItem` and seven to `OnePagerDoc`, each defaulted so an Excel list's item "is what it was". Its brief said
  the repr would be unchanged; it was not — a dataclass repr prints every field, so every Excel document's repr
  changed (a repr reaches assertion messages and logs, and the contract keeps a schedule's digest out of both). A
  custom `__repr__` now prints 2.4's fields always and a new one only when set, and matches the released 2.4.0 byte
  for byte on 180 documents. The lead's own sweep for `asdict(` found one call on a document type (`compare_json`):
  it takes a `CompareDoc`, which nests no item — unaffected, but only because someone looked.
* **The attack on the plan paid for itself before a line of stage B was built.** Of 21 findings accepted, one was a
  Law-1 blocker no reading of the contract had seen: a task `select()` leaves out is a valid driving-slack target, so
  its name would have left the machine in every export (probe re-run by the lead: CONFIRMED). It became the
  operator's question G49, with a safe default built meanwhile.
* **"Never run two stages beside each other" was a premise about ONE tree.** Stage B7 (the bridge, Quit) shares no
  file with B0/B1; it ran in its own worktree while they ran in the checkout, and its diff is carried in by the lead
  and re-verified there. The rule's reason — two agents mutating the tree one of them is measuring — is what must
  hold, not the sentence.

### 2026-12-04 (c) — A guard that reads the declared dependencies cannot see the resolved ones: a forbidden package rode in for two months, and the day it broke, it broke every request (ADR-0563)

* **What happened.** `opentelemetry-api` 1.46.0 reached PyPI at 17:20:17Z and made `get_logger` keyword-only; fastapi
  0.165.1's request telemetry calls it positionally, so every request of a FRESH install raised `TypeError` and answered
  HTTP 500. `main`'s installer-smoke #891 (`34fdf5a4`, started 17:38Z) went red on it. The fix is one line:
  `fastapi>=0.110.2,<0.142` — 0.141.1 is the newest fastapi that does not require the package.
* **The outage was the second defect; the first was Law 1's, and it was known.** Every fastapi from 0.142.0
  (2026-09-29) lists `opentelemetry-api` in its BASE requirements — 55 of 55 releases since — and `net_guard` forbids it,
  but the guard reads only what `pyproject.toml` declares: `assert_local_only()` PASSED in a venv with it installed. The
  2026-12-02 handoff had written the remedy ("bound fastapi first, then let the guard walk the resolved closure") and held it
  as "its own pull request".
  **The lesson:** a known hole in a Law-1 guard gets its one-line containment the day it is found; only the redesign
  (the guard walking the resolved closure) waits for its own pull request. Two days of waiting cost a red `main`.
* **Only the leg that served a request saw it.** The `windows` smoke job installs and imports, and was green; the
  `linux` one-file leg converts an `.mpp`, and was green; only the end-to-end leg's `curl` of `/` went red. **The
  lesson:** "it installs and imports" says nothing about a request-time failure — keep one round trip through the
  DEPLOYED artifact in every platform's smoke, or say which platform has none.
* **A bound on A bounds B only if A's metadata bounds B.** `pyproject.toml` said `fastapi<1` "gates the starlette that
  carries the fallback"; fastapi 0.141.1 declares `starlette>=0.46.0` with no ceiling and a fresh install took the
  newest starlette (1.10.0). Read the dependency's own `requires_dist` before writing what a bound buys.
* **`pip install <directory>` builds in-tree** (`build/`, `src/*.egg-info`, both gitignored): the probe wrote into the
  tree under test. Install from a scratch copy of the build inputs (`git ls-files … | tar`) instead.

### 2026-12-04 (b) — "Is my number taken?" is the wrong collision check; a wait that returns at once because the URL already matches waits for nothing

* **A version can collide by going backwards.** The brief asked whether `main`'s new commit took ADR-0556 or v1.0.308. It
  took neither — it took v1.0.309, so keeping 1.0.308 would have moved `main`'s version backwards on merge. Check against
  `main` AND every open pull request (here 1.0.310 / 1.0.311) and take the next free number above all of them.
* **`page.wait_for_url(X)` on a page already at X returns at once** (Playwright then only awaits the current document's load
  state). A same-URL redirect is never waited for: the next read lands on the old page (a pass that proves nothing) or on
  the new page before its restore (a red that looks like a flake). Wait on the navigation itself (`expect_navigation`
  around the action) and prove which document the read hit (a marker on the old window).
* **A test that can fail only by luck is the same defect as one that cannot fail.** 4 of 4 baseline reads were the old
  page's: "the choice survives the navigation" was never exercised. Measure where a read lands before believing its colour.
* **A clean merge of a rotated document still needs the new rotation:** `HANDOFF-ARCHIVE.md` merged clean (both sides had
  archived the same section); the section `main` had made current still had to move to the archive's top.

### 2026-12-04 — A twin can be red for its oracle's own error; a redundant check can hide a mutant from every outcome test; a sentence the operator reads must be true on the operator's platform (ADR-0556)

* **What happened.** On POSIX a backslash is no path separator, so `Path(r"C:\Program Files\Java")` is one relative
  file name, read from the working folder. The product's Java lookup searched seven such names, and a relative
  `JAVA_HOME`, `LOCALAPPDATA`, `tools/jre` and the `.`/empty/relative folders of `PATH`: a planted `java.exe` was
  found, judged the operator's own, preferred over the machine's own Java and run at conversion; `strace` counted 15
  of the lookup's 37 file calls on relative names. One gate — `Path(place).is_absolute()` before every folder
  searched — took it to 0 of 22. The finding was testimony from #738's session, re-measured on the product first.
* **A twin can be red on `main` for the oracle's own error.** The plan said an unset `PATH` reads as `os.defpath`; the
  twin written from it, meant to be green on `main`, was red there — `shutil.which` reads `os.confstr("CS_PATH")`
  first and `os.defpath` only where the system has none. Code and twin were corrected (two cases). **The lesson:**
  before writing an oracle that mirrors the standard library, read that library's source for the interpreters the
  product ships on (3.11.18 and 3.13.18 here); a twin red where nothing changed is a finding about the oracle first.
* **A redundant second check hid a mutant from every outcome test.** The POSIX `PATH` walk asked only absolute
  folders AND checked that its answer was absolute. Dropping the answer check was an equivalent mutant (M13: an
  absolute folder gives an absolute answer), and while that check stood, a mutant of the folder gate changed no
  answer an outcome test could see — only the kernel-watch test, which counts relative names, went red. The dead
  check was removed. **The lesson:** remove provably dead defensive code, so that every line can fail a test; belt and
  braces can leave the braces untestable.
* **A sentence the operator reads must be true on the platform the operator runs.** The new reason first said a
  relative setting was "not looked in" — true on POSIX, where the walk is ours; false on Windows, where the standard
  library still looks in the working folder and only its answer is refused. The operator runs Windows: the text says
  "Passed over". The same re-reading caught "the batch run's arguments END in the schedule's path" (the last is the
  output XML; the docstring now says "carrying"). Where the operator's platform cannot be executed here, word the
  sentence to what is true on both and mark the rest UNVERIFIED.
* **A judgment says who owns a file, not where the lookup read it from.** Two premises fell at the census, before the
  first edit: the owner / mode judgment passes a plant the operator owns (A3), and a plant does not need a Java-less
  machine to win — `jdk-999` outranked `/usr/lib/jvm`'s Java by its version name (A4). Count the class with a census
  before pricing the fix.
* **A recorded recipe that worked first time.** The installers were rebuilt in this shallow clone without touching
  it: the MPXJ pin fetched into a scratch bare repository (blobless, depth 1) and reached through
  `GIT_ALTERNATE_OBJECT_DIRECTORIES` with `SF_MPXJ_REF` — the kickoff's twelfth section; `.git/shallow` unchanged.

### 2026-12-04 — A pull request can be merged the moment it is green, whatever its title says; a sentence written ahead of the work is false until the work is done; an audit's fix is a claim too; a pin on a moving thing goes stale by itself

* **A pull request can be merged the moment it is green.** #744's head was the third snapshot of an unfinished
  close-out; the pull request's title said "WIP - close-out in progress" and its description "do not merge". CI on
  that head went green at 03:51:15Z and the operator merged it 28 seconds later, so `main` — whose hand-off is
  injected into every session — took documents written before their audits. Instead: whatever is pushed to a branch
  with an open pull request is true as it stands; unfinished text stays on disk until it is finished.
* **A sentence written ahead of the work is false until the work is done, and a placeholder is not a guard.** The
  snapshot said the close-out "was finished ... the full gate" when no audit finding had been applied and no gate had
  run, and three placeholders stood where the gate's result belonged. CI was green on that tree: nothing in the gate
  reads for either. Instead: write a step when it has run, and commit no line that a later step has to fill.
* **An audit's finding is a claim, and its offered fix is another.** Of the 31 findings that stood, 18 could be
  applied as the audits asked, 11 needed the offered fix corrected, one offered fix was false and one finding was left
  by choice. "Staleness is not the reason" fell to one changed word in a docstring (the wheel's lockstep and the
  archive's byte-identity both went red in a scratch copy); "four more labels with a free side" is none by the rule's
  own two tests, nine by ink alone and four with the halo counted; "the figure is carried" was re-derived in two runs
  of about 80 seconds each. Instead: re-derive the fix, not only the finding.
* **A word that names a moving thing goes stale by itself.** "#738's head `4838ff34`" was one commit old when the
  audit read it, eight pushes old when the correction read it again (05:10Z) and ten an hour later;
  `git show origin/main:lodestar/LODESTAR.pyz` printed 2.2.2's archive when it was written and prints 2.4.0's since
  the merge; "`main`" in a branch's documents means its base until the day it means the result. Instead: name the
  commit in a command, and write another branch's state as an event with its time.
* **A probe that reads the served HTML cannot see what the browser draws.** The date runs get their class in the
  browser (`web/static/lodestar_slide.js` is the only file under `src/` that names it). By the lead's record of
  2026-12-04 a first old-against-new probe searched the served HTML and found the class on NEITHER build — zero on
  both sides of a comparison — before a count in Chromium showed none on 2.2.2 and a start and a finish run on each
  bar on 2.4.0. Instead: see the red control differ before the green is read.
* **A rule kept in prose did not hold: a time was written by estimate a second time.** The entry of 2026-12-03
  ("A split is a claim; …") records the first ("at 00:35Z" for 00:15:06Z); by the lead's record a note then said "02:25Z" when the clock read 02:13Z,
  corrected within minutes: it reached no file of the repository. A third clock time in the lead's notes, CI's green
  at 03:51:25Z, is in no field of the API that was read: the check run's `completed_at` says 03:51:15Z. Instead of
  resolving to read the clock: run `date -u` in the command that writes the line, and name the field a time was read
  from.

### 2026-12-04 (b) — "Done" is a claim about the whole path; attack it after it is green, before it merges; agents' patches are proven together, not apart

* **The criterion named the product, the work named a function.** ADR-0557 fixed `decode_xer_bytes` and called the
  criterion met. Four reviewers then found the criterion broken PAST the decoder — the line splitter (duration 80 h → 0),
  the row builder (a tab shifts every column), MPXJ under a `.mpp` name (another schedule), the CUI guard (blind to wide
  bytes). Attack a "done" at the scope the criterion names.
* **Green is not the end of QC-1; the merge is.** #745 merged 20 minutes after green, while the review that refuted
  eleven of its claims was running — so those claims are on `main` until the follow-up lands. A finding that refutes a
  pushed claim is pushed as soon as it is proven.
* **Two patches can each be right and be wrong together.** The door tests encoded the old decoder's reading of a
  doubled mark, which the decoder patch now refuses. Integrate in a separate worktree, run the union, and settle a
  conflict by the tests' own principle (the native name gets the `.xer` door's outcome), not by deleting either.
* **An agent that refutes its own spec is worth more than one that obeys it.** The core agent showed the "non-empty
  extra values" rule misses a tab in a row with an empty tail and pinned it as a strict xfail instead of shipping a
  false "fixed"; the door agent showed MPXJ reads behind any RUN of marks, not one.
* **Mutation harnesses lie in small ways:** `"failed" in s` is true of "xfailed"; a reversed iteration order over
  mutually exclusive patterns is an equivalent mutant, not a surviving one. Check the baseline by words, and judge a
  survivor before reporting it.

### 2026-12-04 — A defect's premise is a claim about the whole path, not the function; a mutation harness must prove its own baseline; fetch a pin at depth 2

* **The function was wrong; the path said something else.** The brief measured `decode_xer_bytes` and concluded "a wrong
  name". Run end to end through both doors, the same input was REFUSED with a false reason ("XER has no PROJECT table").
  The real wrong names came from three inputs nobody had listed (an undefined Windows-1252 byte shown as U+FFFD, a NUL
  inside a name, a UTF-8 mark eating a `%T` table). Measure a defect where the analyst meets it, and probe the
  neighbouring inputs before writing the rule.
* **A mutation harness that never checked its baseline reported fifteen "survivors".** The sandbox's overridden `HOME` hid
  the installed packages; every run was a collection error. Require "N passed" before the first mutant — a harness that
  counted "not passed" as "killed" would have reported fifteen kills instead, which is worse.
* **An oracle independent of the decoder is cheap here:** `parse_xer_text` on the string the test encoded, compared as a
  whole `Schedule` dump; and for the property, "the accepted text re-encodes to the exact bytes under some candidate".
  Neither needs the decoder's internals, so neither can agree with a decoder bug.
* **Keeping an assumption is honest only if it is written down as one.** The Windows-1252 fallback stays at the
  operator's word, and a cp1251 file still reads as Windows-1252 — no byte rule can tell them apart, and the rule that
  tries refuses genuine French text (`« CAFÉ »` holds the UTF-8 pair `c9 a0`). That is a ruling to ask for, not a fix.
* **Paid twice: the converter pin fetched at `--depth=1` becomes a graft boundary** and the installer test refuses it;
  fetch it at `--depth=2`. And bump the version and rebuild the installers before the long suite — the lockstep test is
  red by construction until then.

### 2026-12-03 — A split is a claim; freeze the tree a battery measures; a trap written in the kickoff is still paid where the command is typed; an agent that waits for another is stranded when either dies

* **A split is a claim.** "These 37 files are exactly the dates work" was proven by blob identity and one patch hash
  (`git diff 639840f 3262dfc` on #738 against the same 37 blobs checked out onto `main`), not read off a hand-off; and
  the transferred tests were first run RED against `main`'s untouched `src` (228 failed, 4 errors), so their green means
  something.
* **Freeze the tree a battery measures.** The battery ran on a detached worktree of the transfer commit while the
  version pins, the ADR and the documents were edited in the checkout. The re-measurement went one step further:
  every script asserted that the package it had imported sat under the tree it was told to measure — in this container
  a bare `import schedule_forensics` resolves to the checkout's editable install, whose metadata still said 1.0.305
  while the tree said 1.0.306.
* **Stage notes are testimony until a tree reproduces them.** The dates work was measured in other containers with
  scratch scripts that no longer exist. An independent agent rebuilt the instruments and re-measured the frozen
  commit; ADR-0555's table says, figure by figure, what was re-derived and what is carried. Four of the stages'
  figures fell: they described a first build that is on no commit (the start date beside / inside its bar, 11,332 /
  826 against 11,331 / 827 here; the finish date, 10,436 / 1,722 against 10,437 / 1,721; the air's "one more emergency
  slide", none here; the name's air as "+25 rows on 28 slides", 23 on 27 for the air alone), and "+9.5 %, then +4 %"
  can only be measured as a sum now, about +14 %. **The lesson:** a note that gives a figure names the commit it was
  measured on, and "what X costs" changes X alone, on one tree.
* **Green tests do not read the manuals.** The feature's own tests were green while the README, the User Guide and the
  design system still described 2.2's one label ("labelled with its name and its **start and finish dates**", "a label
  carries the item's own dates"). Two sweeps cut differently (by container, by content) found the same core and each
  found sentences the other missed; and a sweep's PROPOSAL is a claim too — each was judged against the code, and one
  ("five rules the LAYOUT owns") was rejected.
* **A documented trap was paid again.** The kickoff's twelfth section says to fetch the MPXJ pin into a SCRATCH
  repository, because a depth-1 fetch into the clone makes the pin a graft boundary. The pre-flight ran
  `git fetch --depth 1 origin <pin>` in the clone — the builder's own refusal says "fetch the commit first" — and
  `test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact` went red in that clone, three cases (CI's own
  clone was never affected). The close-out's first writer found it at 2026-12-03 23:00Z; it was repaired at
  2026-12-04 00:15Z by deepening that fetch to depth 2, which moved the boundary to the pin's parent (3 failed → 3
  passed). **The lesson:** a trap recorded in a kickoff — line 63 of 699 here — is not where the command is typed; it
  belongs in the builder's message and in the session-close skill.
* **The context wall was MEASURED** at about 357 thousand tokens, not the 920 thousand the meter assumed (a memory
  note of 2026-12-03 records it; the meter's later line, 360,869, and the number of compactions are the lead's record
  and were not read again at the correction). The work moved to agents and files. Plan a session for the measured wall
  and push the reading into agents.
* **2026-12-03 23:55Z — a stop hook can force a commit of unfinished work.** It forced a snapshot of the half-written
  close-out (`b09bcf17`) and, with the push, a CI run that could not be green: the commit carries v1.0.307 while its
  nine installers still embed the 1.0.306 wheel, so its `floor` job and both `test` jobs failed on the four
  embedded-wheel checks. It cost a CI run and a head that said nothing about the state of the work. A second snapshot
  (`0e2dd346`, 2026-12-04 00:59Z) regenerated the nine installers first, and those four checks pass on its tree; a
  third (`2067c991`, 2026-12-04 02:13Z) carried seven documents as their writers left them, before the audits, and
  nothing else — and it is the one that was merged (the entry "2026-12-04 — A pull request can be merged the moment it is green …", above). Instead: say "snapshot" in the
  commit's subject, write the base an audit compares against in the running notes (`a9ff8845` here), and never read a
  snapshot's CI as the unit's.
* **2026-12-04 00:08Z — a container restart ends every agent at once, and only the disk survives.** Both pipelines
  died: the writer in its fourth task of six, the re-measurement after its last claim and before its report, the
  compatibility probe with nothing written. The writer's and the re-measurement's work was recovered from their
  running notes; the probe's had to be done again. Instead of trusting a report that may never come: notes on disk
  after every step, each figure beside the command that produced it.
* **2026-12-04 — an agent that waits for another is stranded when either dies.** The first writer was polling, for
  up to an hour, for the re-measurement and the probe; the restart took all three, and four sections of the ADR were
  still placeholders. Instead: the order of work lives in the orchestration script, an agent takes its inputs from
  files that exist when it starts, says so where one is missing, and carries on.
* **2026-12-03 — a prediction is a claim.** Three red tests were predicted for CI on `a9ff8845`; CI showed four. The
  fourth, DOC-014 (the kickoff's closing line "Highest ADR … Version …"), was found by the first writer at 22:57Z —
  by reading which tests read the documents it was about to edit — 27 minutes before CI reported it. Instead of
  predicting which guards will fail: list the guards that read each file, then run them.
* **2026-12-04 — "red here, green in CI" is two claims, and a skip is not a pass.** The four container-only failures
  were written up, in three documents, as green in `main`'s CI. The jobs' logs say otherwise: the `test` and `floor`
  jobs SKIP all four (no poppler, no browser); the browser job runs the caption pair, green; no job runs the
  pdfdetach pair. Instead: quote the job's own `SKIPPED` and `passed` lines for the tests by name.
* **2026-12-04 — a time is read off a clock, a commit or a file.** After the restart the lead's times were estimates
  and ran 20 to 30 minutes fast (a repair "at 00:35Z" whose file time is 00:15:06Z); they reached a pull request's
  description before they were checked. Instead: `date -u`, a commit's own date, a file's time or the API's field.
* **2026-12-04 — an equality found on a list that fits its slide is that list's.** The compatibility probe found
  2.2's and 2.4's Excel exports byte-identical on two seven-row lists. Asked of a seeded 750-row list, where each
  version leaves rows off, the same check failed on all four workbooks: the Notes sheet names what the EXPORTING
  program left off (278 rows in 2.2.2, 284 in 2.4.0, on the Timeline). The record was identical throughout, so the
  sentence that reached the README is about the record, not the file. Instead of repeating a probe on its own
  population: attack its claim with what that population lacked — rows left off, the fallback label — and keep the
  first red.
* **2026-12-04 — "once" needs its scope.** The README said of the Desktop shortcut "delete it and it stays deleted";
  ADR-0541 had made it once per archive. LODESTAR 2.4.0 started from a second folder made a deleted shortcut again
  (measured on Linux). Instead: a sentence about what a program does once says once per what, and the upgrade — a
  newer version beside the old one — is the case that tests it.

### 2026-12-02 (f) — `int()` is not display rounding; read the reference tool's OWN output; a census's population is part of its claim

* `int()` on a two-decimal value truncates toward zero: every activity under a day of negative slack rendered like the
  target (0), and a 0.36 d task sat inside "≤ 0 d". The SSI parity tests pinned the ENGINE; none of the tests that read
  `/api/driving` compared its slack with the reference tool — the page between them went unmeasured.
* SSI writes its trace log INTO the schedule (a Number field "Driving Slack" beside "Trace Log Field"). That log — 3,181
  rows in the committed intake — was the decisive oracle, sharper than the exports: it alone exposed the half-hundredth
  tie behaviour.
* A rule that fits 3,174 of 3,174 rows is still inferred. Pin the residual with its delta and hand the rule to the
  operator; adopting it would be a reverse-fit.
* The census's population fell TWICE. The first sweep converted 19 of 29 `.mpp` files (the other ten were declared
  empty only after EVERY Text field was searched, with a positive control beside them). Then the close-out's re-read
  opened `AlltheProjects.zip`: 25 more `.mpp`, 15 with bytes of their own, one a distinct SSI run (122 rows). "Every
  `.mpp`" was a glob over NAMES; MS Project bytes inside a container are invisible to it.
* A claim of absence is a claim too: "Acumen's exports carry no driving slack" had never been searched for, and its
  Forensic Analysis Reports carry a "Driving Slack" column on every change sheet (2,502 cells, all SSI's own logged
  value). Search the reference tool's output for the field before writing that it is not there.
* A shadow `src/` is not a checkout: the converter's discovery (ADR-0550) found no `tools/mpxj` beside it, every `.mpp`
  test failed its precondition, and M0 was red. Require M0 green before reading any other mutant.
* The kickoff's closing line "Highest ADR N. Version V." is a pinned drift guard (DOC-014): the state-doc pass
  INSERTED a section and left that line stale, and only the full suite caught it, red by name. A refresh that adds
  is not a refresh that updates; read the file's own guard sentence before editing it.
* Installing a test dependency into the venv a running suite uses changes the measured population mid-run
  (fixture-level `importorskip` starts executing). Use a separate venv, or wait.
* The numbers moved after the work was written (ADR 0553 → 0554, v1.0.305 → v1.0.306): the open pull requests were
  read at 23:55Z and draft #742 took both at 00:13Z. Re-read every open pull request and in-flight branch immediately
  before the commit — a number is claimed only by a push. Renumber the work's OWN lines, read off `git diff -U0`,
  never the whole file: the archive's CI run IDs (`30553471610`) carry the same four digits.
* A 35-minute suite did not survive this container: restarts killed three whole runs (two while the session sat
  idle). Eleven sequential foreground shards, each under the tool's ten-minute limit with its result on disk, did.
  A shard's progress characters map one-to-one onto its collection order, so every skip and failure can be named
  without a re-run; each failure was then run on `main`'s untouched `src` before it was called the environment's.

### 2026-12-02 (e) — A judgment vouches only for the string it judged: judge the one path you will run, made once; two readings of a path are two paths; and normalizing a path is I/O (ADR-0553)

* **Judge the exact string you will run, made once.** The product's converter judgment (ADR-0550) was right about
  what it judged, and the JVM was given something else in five configurations — a class-path entry split off at `:`,
  a `lib` link to a folder made after the probe, a pin read through a link by one check and as written by the next,
  a relative pin resolved again at the next start, a Java resolved after its judgment. Each was found only by pairing
  the guard with a sibling implementation (LODESTAR's bridge), and each was proven with the real JVM, not by reading.
* **`abspath` and `realpath` are two readings of one path,** and they disagree on `<link>/..`. Moving `realpath`
  earlier alone still consulted the link before `..` unjudged. Pick one reading per path and never read it again
  downstream: the argv builders now take the capability's strings verbatim.
* **Porting a sibling literally can refuse LESS.** The bridge judges the Java's real path alone; the product also
  judged the links on the way (C6). A no-regression test green on `main` BY DESIGN — red only under the mutant that
  drops the rule — is what kept the stronger judgment.
* **Normalizing a path is I/O.** `os.path.abspath("conv")` calls `os.getcwd()`, which raises when the working folder
  is gone: the first fix turned "MPXJ runner not found under conv" into "[Errno 2] No such file or directory" in the
  operator's upload row (R10). A regression attacker found it; the fix went red first.
* **A sentence that says "measured" is a pin nobody tests.** `mpp_capability` said it "costs microseconds
  (measured)"; it costs milliseconds, on `main` too.
* **A shared clone is an instrument.** A depth-1 fetch of the installer's MPXJ pin into the clone makes it a graft
  boundary and turns a test red; a scratch blobless repository plus `GIT_ALTERNATE_OBJECT_DIRECTORIES` gave the
  build its verification and left the clone as it was.
* **Lesson:** a guard's claim is about the string it judged. Trace that string to the program and the class loader
  that use it, prove each hop with the real program, and treat every later re-reading of the path as a new, unjudged
  path.
### 2026-12-02 (d) — When the module you mirror hardens, your "refuses more" becomes your contract; 42 line citations moved with one pull request; a precondition that pools two kinds lets a one-kind mutant through (pull request #738, LODESTAR 2.4)

* **A docstring that lists where a mirror refuses MORE than its original goes stale the day the original hardens.**
  LODESTAR's reader listed a UTF-16 document type declaration among the files it refuses and the product reads. #741
  (ADR-0550) gave the product the same doctype callback, so the claim became false while every test stayed green.
  An independent differential over every tracked file (2,429) plus byte-level variants of the 32 the product reads
  found it: with the OLD product the reader refused 32 variants more (the UTF-16 one of each); with the new one, none.
  Then a reader mutant WITHOUT its hook produced 32 G14 violations — the hook had silently changed from a safety
  margin into the contract itself. After a merge that
  changes the original, re-run the differential AND its mutants: "still green" does not say which guard is now
  load-bearing.
* **A red control that pins someone else's defect has one honest end: re-pin it as an agreement, by name.** Deleting
  it loses the case the keyword test cannot see; keeping its old assertion makes the suite red on a fix. The re-pin
  kept the PRECONDITION (the decoded text carries no keyword), so the test can never go green through the keyword
  test, and was shown red twice — against the product as it was (`92d64277`) and against a hookless reader.
* **Line-number citations into another module are a pin nobody tests.** 42 `mspdi.py:NNN` citations in the reader
  and its tests pointed at the wrong code after #741 grew the importer by 53 lines (1,355 → 1,408), most of them a
  new function inserted mid-file. A mechanical map (difflib over the two blobs, each pair's cited text compared old
  vs new) moved 39; the 3 that cited the keyword test, which #741 moved into that new function, were set by hand.
  Cite a function name where a line number would rot, or re-map in the commit after the merge.
* **"One design in two modules" needs an executable twin, and source equality is not enough.** The C6 walk is the
  same text in the product and the bridge; a test comparing only `inspect.getsource` passes a one-sided `_MAX_LINKS`
  change. Compare what the function READS too (`inspect.getclosurevars`: globals, builtins, nonlocals) — the
  `_MAX_LINKS` 40→41 mutant was caught only by that half.
* **A precondition that pools kinds lets a mutant of one kind pass.** The glow test asserted "a run beside and a run
  inside" over start and finish together; no slide held an INSIDE FINISH run, so a painter mutant that glowed only
  that run passed (D1c's re-check, N1). Assert the precondition per kind AND per painter, and show the one-kind
  mutant red by its box name — it passed the old test, it fails the new one.
* **A merge commit carries the merge and nothing else.** The post-merge re-pin, the citations and the archive went in
  the next commit, so the merge's diff is exactly what `main` brought and the follow-up says why each red moved.
* **A fresh container's fonts are a variable, not a constant.** Two browser tests failed after the dates merge
  (`test_onepager_caption_browser.py[3]` / `[40]`: a 6-px caption's box 0.52 px into the last band). The same failure,
  to the same digits, on the tree BEFORE the merge proved it environmental; `main`'s CI browser job (which installs
  `fonts-liberation`) runs that file green, while this container's `sans-serif` is Inter. Run the suspect test on the
  pre-change tree in the same container before blaming the change — and before calling it a flake.
* **A commit message that quotes the skip marker IS the skip marker.** The push meant for CI got no run for 20 minutes;
  the pull request was `clean` and the trigger unfiltered. The head commit's body said it was pushed "WITHOUT
  `[skip ci]`" — and GitHub reads the marker anywhere in the head commit's message. Diagnose a missing run from the
  message before calling the event "dropped"; in a commit meant for CI write "the skip marker", never its spelling.
  And AV2-01 (a converter-link swap) closed only when it was re-proved: the PoC rebuilt from the notes landed on the
  bridge before C6 (foreign code ran inside the converter as root) and was refused by name on the current one, with a
  0755 control proving the guard does not over-refuse — "very likely closed" in the hand-off was a hypothesis.

### 2026-12-02 (c) — A guard is only as true as the strongest sibling it was never compared with; mode bits lie under an ACL; a kernel proof that writes where it measures judges its own handiwork

* **Compare a new guard with the repo's strongest sibling before believing it.** #741's POSIX converter check had one
  review finding open; diffing it against LODESTAR's bridge (#738), attacked three times already, found three more holes
  in minutes (ACLs, symlink targets, `.JAR`) — and the bridge already carried the fix for the reviewed one.
* **"Another user can write it" is a kernel question, not a mode-bit question.** Under a POSIX ACL the group bits are
  the MASK: `rw-rw-r--` with a private group looked safe while a named uid could write. Prove it with a second uid
  (setgid/setuid in a forked child, `dir_fd` past root-only parents), then judge.
* **A probe that changes what it measures proves nothing.** The symlink proof REPLACED the target by rename before the
  guard read it, so the guard "refused" the attacker's own file — a false refusal credited to the old code. Run the
  proof on a copy and the judgment on the pristine tree.
* **Renaming a monkeypatched function silently disarms the patch.** `monkeypatch.setattr(mod, "_private_group", …,
  raising=False)` creates a NEW attribute once the name moves: the test stays green and tests nothing. Keep the name,
  or move the patch in the same commit.
* **A test fake that is a bare string becomes a dependency on the host the moment the code judges what it names.**
  Once the probe judged the Java its lookup found, every `lambda: "/usr/bin/java"` fake meant "this machine has a
  root-owned `/usr/bin/java`" — true here and on CI's image, false elsewhere. Fake with a real stand-in file the test
  owns.
* **`realpath` answers "where does it end", not "who could change the way there".** A safe final path said nothing
  about a link in the middle kept in a world-writable folder. Walk the resolution and judge every link's folder.
* **A red check that stashes the test with the fix proves nothing.** `git stash` took the new test too, pytest found
  no test, and the "red" run was empty. Swap only the module under test, from a scratch copy.
* **A guard that judges the environment judges CI's environment too.** C5 refused the runner's own JDK, which the
  image ships `-rwxrwxrwx`; the guard was right and the image was not. And tests that faked `PATH` were bypassed by
  the runner's `JAVA_HOME`. Read the runner's state before pushing an environment guard, and make fakes hermetic.
* **State documents merge in two directions.** SESSION-LOG is append-only (oldest first); LESSONS-LEARNED Part VIII is
  newest FIRST. "Both, ours first" is right for one and wrong for the other.
* **Lesson:** before trusting a security check's claim, find every implementation of the same judgment in the repo and
  diff them; prove each disagreement with the kernel; keep the proof off the instrument.

### 2026-12-02 (b) — A guard on BYTES does not guard a parser that reads CHARACTERS; my memory of pyexpat was wrong, a linter's autofix would have been a bug, and the ADR number moved twice before the first commit (ADR-0552)

* **Put the refusal where the parser decides.** `b"<!DOCTYPE" in data` guarded the bytes; expat decodes
  UTF-16 by itself (a BOM, or `<` beside a NUL), so every UTF-16 part walked past the guard and expanded its
  entity. The same test refused a comment that only spelled the word. expat's own `StartDoctypeDeclHandler`
  fires after decoding and before the first declaration — the one place the decision is the parser's.
* **Measure the library; do not recall it.** I "knew" a raising pyexpat handler only clears the handlers and
  lets expat run to the end of the buffer. A 40 MB tail timed on four Pythons said it stops at byte 12. Had I
  built on the recollection, the plan would have kept a byte pre-test the task explicitly ruled out.
* **A linter's suggested fix is a claim too.** Ruff's SIM118 read `el.keys()` as a dict's and proposed
  `for key in el` — which iterates an Element's CHILDREN. Reading the suggestion caught it; applying it would
  have passed the linter and broken the readers.
* **`pytest.raises(match=)` is `re.search`.** A mutant that relabelled the refusal as "malformed …: <the old
  message>" still matched, because the new message QUOTED the old one. Anchor every message you mean to pin.
* **A spy sees only the seam it patches.** The `TreeBuilder` spy can watch the new reader; `ET.fromstring`
  builds inside C, so on the old code the refusal's NAME had to carry the red. Say which code the spy can see,
  in its docstring.
* **The deck reader reads no namespaced attribute, so its own tests could not see a name-spelling regression**
  — only the corpus test against `ET.fromstring` went red. An equivalence test is not redundant with
  behaviour tests when the behaviour under test is narrower than the parser.
* **Three parallel sessions claimed ADR-0547.** The task named it for the MSPDI session; #739 opened with 0547,
  0548 and 0549 while this session was working, then #741 with 0550 and 0551 minutes before this one pushed
  its ADR: the number moved three times. Read the open pull requests' `docs/adr/` files IMMEDIATELY
  before numbering — and push early, so the next session sees the number taken.

### 2026-12-02 — Two cleanup tests were proving the garbage collector, a "redundant" guard was load-bearing for a concurrent pull request, and a fallback path turned out to be a search (ADR-0550 / ADR-0551)

* **A test that a resource is released can be passed by the finalizer, not by your code.** Two mutants that
  deleted the batch JVM's directory removal SURVIVED: CPython's refcounting ran `TemporaryDirectory`'s finalizer
  the instant the product dropped the object, so the directory vanished either way. Keeping every directory
  object alive in the fixture killed both. **Lesson:** when the resource has a finalizer, the test must hold a
  reference, or it measures the runtime.
* **Hardening narrows; it never relaxes.** The keyword test in front of the new parser callback looked redundant
  (the callback refuses every declaration) and only ever false-refused a spelled `<!ENTITY` in a comment or CDATA.
  Removing it would have READ documents this importer always refused — and a compose against #738's MOVED head
  showed its lead had just ruled (G14) that LODESTAR refuses exactly what POLARIS refuses, keyword test included.
  It stayed. **Lesson:** before deleting a guard as redundant, ask what it ACCEPTS afterwards and who pins it.
* **A fallback is part of the search.** Restricting `_mpxj_home` to the documented layouts left its not-found
  fallback — which the probe existence-checks — at `<parent>/tools/mpxj`: in a plain unpacked layout, exactly the
  plantable folder. The probe now uses only a pinned or documented converter. Found by writing the plan's
  assumptions down (QC-3), not by a test.
* **`errors="replace"` on a text pipe rewrites both directions.** It would have mangled a request path UTF-8
  cannot carry, turning a clean fallback into a false "could not convert". The batch pipe went binary.
* **The measurements disagreed with the brief three times, every time usefully:** the "XXE" bypass fetches no
  file (ElementTree never resolves external entities — the harm is internal-entity content and the bomb); the
  temp leak was WORSE than reported (the batch server and a timeout kill leak too); the "uncaught"
  `UnicodeDecodeError` is caught by the web upload loop as a `ValueError` (the defect is `parse_mpp`'s contract).
* **Prove a check can fail by installing both versions.** The deployed check passed on the rebuilt installer and
  failed on `main`'s 1.0.301 installer with MPXJ's `.dat` left in `/tmp` — the only way to know it has teeth.
* **Measure the comment before committing it.** The new build floor's comment said "measured" before the two
  venvs ran; 77.0.1 then built the SPDX license and 76.1.0 refused it. Write the claim after the run, not before.

### 2026-12-02 — The case held and the class did not: a census pinned "unchanged" under the reported spellings found five more transport sites under its own docstring's words, one of them with no primitive in its text (ADR-0547, ADR-0548)

* **"Confirm the pinned set is unchanged" was a hypothesis, and it was true of the CASE.** Resolving names instead
  of grepping tokens, the REPORTED primitives found the same seven modules. The docstring's own criterion — "can
  reach a socket or spawn a process" — found twelve: a uvicorn server, a process pool, a std-lib HTTP server, a
  browser launch, and `ai/openai_compat.py`, which reaches the socket through another module's PRIVATE opener and
  holds no primitive in its own text. **Measure the class the claim names before believing the case it was
  written for; a census that resolves aliases is still blind to a reach that crosses a module boundary.**
* **A check that skipped was not the check I thought.** "Without the variable the module skips" ran 10 passed:
  `uv python install` had put a `python3.10` shim on the PATH and the fallback found it. **Prove a skip path on an
  environment built to lack the thing, never on one assumed to.**
* **A twin that accepts any failure is decoration.** The behaviour twin first said "the 3.10 run raises something";
  with a 3.11 posing as the 3.10 it PASSED, because this container's Ubuntu 3.11 prints a broken `.pth` traceback
  to stderr and the end-to-end job asserts an empty stderr. Pinned to the mutation's own fingerprint
  (`RemoteDisconnected`: the handler raised, the server dropped the upload). **A twin asserts the failure the
  mutation causes, by type and place — not that the world failed.**
* **A resolver reads a fallback as the thing it falls back from.** `stdlib_dir = getattr(sys, "_stdlib_dir", None)`
  bound `stdlib_dir` to a 3.11 name, so every later use looked like a 3.11 dependency. Guarded reaches must be
  unjudged AND guarded bindings unrecorded — the same rule twice, or not at all.
* **Ask the instrument, don't list its failure modes.** The scan could have been taught a hand-typed list of 3.11+
  names; instead the test asks a real 3.10 whether each name the archive reaches exists there. No list to rot — and
  the run on 3.10 catches what no list can hold (`date.fromisoformat("20270101")` is a name 3.10 has, with a
  format it refuses).
* **An in-flight pull request is an interface that moves.** 738's head went `f04dbe42` → `8d37378b` between the
  compose check and the documents; the recipe changed (`mpp_bridge` gained `Popen`). Re-measure the compose right
  before writing it down.
* **A repository can be un-checkout-able on a system nobody runs it on.** The first Windows job died in
  `actions/checkout` ("Filename too long": ADR names past 260 characters) before a single test — and the fix already
  lived in `installer-smoke.yml`. **Before adding a runner, read how the repo's other jobs on that system start.**
* **I refreshed the kickoff's top and never read its bottom.** Its closing line ("Highest ADR N. Version V.") is a
  standing drift guard (`test_a0923_doc_014`) — and the kickoff SAYS so, 40 lines above it. The suite caught it
  ten minutes in. **Read the whole document you are editing (QC-2), not the section you came to change.**

### 2026-12-01 (d) — "Only CI can measure it" was a claim about the container, a mutant that hit nothing read as `17 passed`, and two of my own assertions survived their deletion (pull request #737, tests only)

* **The brief said CI's `browser` job was the only place LibreOffice 26.2 could be measured. It was a claim
  about the build container, not about the instrument.** The runner installs an apt package
  (`4:26.2.7.3-0ubuntu0.26.04.1`); `archive.ubuntu.com` is reachable from a build session; a `debootstrap`
  chroot of Ubuntu 26.04 with that package installed ran in under a minute, signatures verified, the
  repository bind-mounted READ-ONLY. **Before believing it, calibrate it:** the pristine module gave `5 passed`
  on it, the figure `main`'s own run 46656776177 gave on the runner. A local instrument that has not
  reproduced a recorded result of the real one is a second opinion, not a measurement. It turned a 27-minute
  round trip per question into seven seconds, and "equal to the settings as written" from a prediction into a
  reading.
* **A mutation that did not happen looks exactly like a test that cannot see it.** The first "rename a task
  inside the record" matched nothing and the run said `17 passed`. The cause was a finding of its own: both
  LibreOffice versions REWRITE the custom XML part (every quotation mark comes back as `&quot;`; 1,907 bytes
  in, 3,110 out), so a byte pattern cut from the part as written is not in the part as re-saved. **Count the
  hits of every mutation and fail on zero** — the helper in the module now does — **and say byte for byte OF
  WHAT:** the record the part carries is identical; the part is not. ADR-0546's table says "kept, byte for
  byte" under "the record (custom XML part)", which is true of the first noun and false of the second.
* **Delete each new assertion and see who notices.** Fourteen one-line breaks of the module itself: two
  deletions changed nothing (the restore "says the same of both decks"; "the deck as written restores the
  exported session"). Neither could be the FIRST assertion to fail on any deck a re-save can produce — each
  needs the PROGRAM to be wrong, so each got a twin that breaks the program in memory (a restore that forgets
  the title for every deck; a rebuild sentence reworded so the literal matches nothing). A third assertion
  (`said.page == page`) was implied by the others in every world I could construct, and was removed.
  **An assertion nothing can make fail first is decoration, and a mutation twin written beside the check tells
  you only about the mutants you thought of; deleting the check's own lines tells you about the rest.**
* **A comparison is as blind as the `__eq__` it calls.** `Link` compares on its keys and type; its labels and
  identities are `compare=False`. "The restored session equals the exported one" by `==` could not have failed
  for a link that came back relabelled — and a restore that loses link labels is a product mutant the new
  comparison catches only because it opens every link to all its fields. `grep compare=False` over the types
  before trusting an equality between two of them.
* **The first assertion to fail writes the message the next reader gets.** The draft asserted the record's
  bytes before the restore, so a LibreOffice that lost the record said "the record part came back changed"
  and the restore's own sentences ("fell back to the shapes", "not restored at all") never ran on a real
  re-saved deck. Consequence first, stricter fact after; then a record that changes by one space fails the
  bytes while the restore still passes, which is the reason both exist.
* **The brief's premise was not on `main`, and my file was another pull request's interface.** ADR-0546 lived
  on #736, open while the work was done (it merged before this session closed, and `main` moved under the
  documents I was about to commit — `git fetch` before EVERY state-document commit); its copy census does `from reports import test_pptx_libreoffice_interop` and reads three
  private names. Git reports no conflict for that. **Before renaming anything in a file, grep the DIFFS of
  the pull requests in flight for the file's name, and run the other pull request's tests on its own tree
  with your file in place** (45 passed) — a compose check costs ten seconds and is the only instrument that
  sees a semantic conflict.
* **My own harness lied twice, both times in the comfortable direction.** "No LibreOffice" still found
  `/bin/soffice` (17 passed where 7 passed, 10 skipped was the truth); the Python 3.11 run on 26.2 had no
  `chroot` on its PATH and said `9 passed, 10 skipped`, which reads like a pass. CI's rule that a skip in
  this module is a failure is not ceremony: **a harness is an instrument too — run it once on a case whose
  answer you know before reading anything off it.**

### 2026-12-01 (c) — A sentence that reports a measurement is a pin nobody tests: tie the copy to the instrument's pin, version every clause, and write the red you saw (ADR-0546)

* **The pin moved and nothing told the sentence.** ADR-0545 re-derived the LibreOffice pin by version the same
  morning CI's image changed, and the user-facing sentence it summarised ("LibreOffice's export keeps the record
  and drops the alt text") stayed as it was — caught by a person reading, logged as open item 18. The fix that
  lasts is not the new wording: the copy test now BUILDS the sentence from the interop module's two pins and
  checks each named version against that module's own rule, so the next re-measurement fails the sentence by
  the place it stands. **A displayed sentence that states what another program does gets its expectation from
  the pin that measures that program, never a string typed beside it.**
* **Version every clause, not the one that just broke.** "Keeps the record" was true of both measured versions
  and just as unversioned as "drops the alt text". The rewritten sentence says "measured in versions 24.2 and
  26.2" for both halves; "from" and "up to" were left out because nothing between the two was measured.
* **A program and its test can agree with each other and both be wrong.** With the versions swapped in the
  program, the README and the test's own template, every equality passed; only the check against the
  instrument's rule (`_resave_keeps_alt_text`) went red. Typing the expected string twice is one opinion.
* **A count in a prompt is testimony, and so is your own prediction.** "Three assertions" were two and a mutant
  that quotes 2.1 — re-deriving it would have falsified its docstring. And the plan's "the new twins fail on a
  missing name on the old tree" held for one of three; the docstring now says what the run showed. **Run the
  red before describing it.**
* **Ask when a label is a claim about bytes.** The task listed one version to bump; the archive's history showed
  every release that changed it moving LODESTAR's own number. One question, asked before packaging, cost a
  minute; a second "2.2.0" in the field could not have been recalled.
* **Inherited "UNVERIFIED here" comments rot the other way.** Two docstrings still said LibreOffice was
  unverified "in this container" — and one that the alt text is "a property every editor keeps" — months after
  the measurement refuted them. A comment that records a gap needs the same date and instrument a claim does.

### 2026-12-01 (b) — A pin on an instrument's behaviour is a pin on its VERSION, and "CI does not run it" is a claim about `ci.yml`, not a memory (ADR-0545, pull request #735)

* **The runner image moved under a green `main`.** `main`'s last CI run (2026-10-02) was on Ubuntu 24.04 with
  LibreOffice 24.2.7; the first run of this pull request, two months later, was on Ubuntu 26.04 with
  LibreOffice 26.2.7.3. A test this branch never touched went red: it pinned "a LibreOffice re-save DROPS the
  alt text" as a fact about LibreOffice, and it was a fact about 24.2 — 26.2 keeps it. **A pin on what another
  program does names the version it was measured on, asserts each measured version's own outcome exactly, and
  REFUSES a version nobody measured** rather than guessing which side of the change it falls on. And read the
  image line and the package versions at the top of a red job's log before reading the test: "the same test
  on the same code" was not the same instrument.
* **A gate stage wrote that three browser tests "run in no CI job", and three documents repeated it.** The
  `browser` job runs a COMPUTED census (`tools/browser_modules.py`), 66 modules; both were in it, and they pass
  there. The claim came from remembering what the job used to be. **What CI runs is read off `ci.yml` and the
  census it calls, at the moment of the claim** — and a red seen only in the build container is a statement
  about the container until CI's own run says otherwise (here it said: container fonts).
* **A lead's ruling can arrive after the stage it was for has started.** The guard written at 08:30Z reached a
  stage that had begun at 08:27Z and never re-read the notes. The stage's simpler fix turned out to be the
  better one, but by luck: a ruling goes into the stage's PROMPT, or the stage is stopped and resumed — notes
  written beside a running agent are not instructions it will see.

### 2026-12-01 — "It landed" is read off `main`'s tree, a running stage's work is only safe once it is pushed, and an oracle with zero faults still needs someone to look at the slide (ADR-0545)

* **A push that succeeds says nothing about `main` (#733 / #734).** The 2026-10-02 rulings commit was pushed
  to a branch thirteen hours AFTER that branch's pull request (#733) had been squash-merged. The push went
  through; the commit could never reach `main` by that pull request, and it took a second one (#734) to carry
  it — while the session log already said it was "on the follow-up PR". **A report that a change landed is
  read off `main`'s tree (`git ls-tree origin/main <path>`, or the merged pull request's own commit list),
  never off a successful push or a sentence in a state doc.** After a squash-merge the branch is a new branch.
* **Uncommitted work in a running stage is at risk (three container restarts in 72 minutes).** The first took a
  stage's last, longest test run with it; the second a reviewer's; the third came with no test running at
  all, on a different kernel image — so "which test kills the container" was the wrong question. What survived
  was what was on disk, and what was SAFE was what was pushed. The rules that then held for nine hours: write
  the hand-over notes FIRST and extend them as you go; commit and push a checkpoint after every self-contained
  step; never run a long suite as one process — chunk it, one chunk's output per file, so a restart costs a
  chunk and names it; resume an interrupted stage from `git log` and its notes, never from scratch.
* **An independent oracle with zero faults passed slides a reader gets wrong.** 648 slides, 0 faults — and
  1,112 labels stood beside the PRIOR ghost of their item, stating the current date next to the shape that
  marks the old one. Nothing intersected. Reviewers who rendered and LOOKED found it, and the oracle gained
  five rules: three of ADJACENCY (a label is nearest its own current shape; a label's rows hold no shape; a
  label is not a row pitch from its shape) and two for ink it had never modelled (the data-date triangle; the
  legend's rule and its 8-pt symbol, which a test had taken for 6). **"Nothing overlaps" is not "nothing is
  misread": state adjacency in points, and keep a pair of eyes in the loop that did not write the rules.**
* **The fix for one misreading was the next regression.** The majority rule that stopped one date-like task
  name from flipping a Unique-ID list also made a 2.1 list with half its starts unreadable read as a
  Unique-ID list of items named after its dates. The finding's own probe was green; the whole comparison
  against the previous version (6,000 workbooks, the class "2.1 drew items, 2.2 draws other items": 27 → 250)
  was what showed it. **After a reader fix, re-run the population against the last release, not the probe.**
* **Widening a vocabulary silently defangs the tests of the rule beside it.** Six words joined the list of
  headings that say "this column holds dates"; four fixtures that pinned the CONTENT rules happened to be
  headed with those words, so the heading now decided them and the content rule under test was never asked —
  one twin went red, three tests stayed green for the wrong reason. The suite could not show that; a census
  plugin logging which sheets each test READ did.
* **A figure belongs to a tree.** One stage's notes said "was 10,256 faults"; the table it seemed to summarise
  (the pristine tree's) sums to 11,944 — the 10,256 was the tree one stage later. Both were measured; pairing
  them would have been wrong. **Write the commit beside every number that will be quoted by someone else.**
* **A twin that is green under its mutation is the finding, and a witness found by name is a coincidence.**
  Three browser twins passed with the painter mutated because their "dense" slide did not exercise the class;
  one twin was pinned to a population slide that showed the fault only inside a quarter-point window and
  stopped showing it when the rows became 0.3 % lower for another reason. Find the witness by measuring the mutation, then BUILD
  it; when a witness moves, pin the old one both ways instead of dropping the parameter.
* **Attack your own ruling before a builder meets it — and check a contract's promises at close-out.** The
  lead wrote a guard for a fix, attacked it forty-five minutes later and withdrew it (it would have handed the
  commonest headings back to the silent misreading); the stage had meanwhile built without it. And the
  contract's "six flags, one constant each" held for three of six: a promise in a plan is a claim like any
  other, and the ADR says which three.

### 2026-10-01 (b) — A width model names a face, a browser paints pixels, and the pin you re-derive must prove what it always proved (ADR-0544)

* **The number in the comment was for a face nobody painted.** `CHAR_W = 0.52` was documented as "Calibri's
  average advance (a safe over-estimate)" — true for Calibri, true for Plex Sans (0.44–0.51), and 15 % short
  for the monospace face the strip, the tags and the deltas were actually set in. The screenshot was the
  first instrument that disagreed with the layout; the vendored font measured in Chromium was the second.
  **A width model is a claim about a face: name the face in the constant, and measure the face.**
* **The metric is not what the page paints.** Plex Mono advances 0.6000 em at 100 px and 0.667 em at a
  1600-px window: Linux Chromium rounds each glyph's advance to a device pixel at slide scale, and the
  overrun depends on the zoom. A server-side wrap can only be right for one zoom; `text-rendering:
  geometricPrecision` made the paint match the metric at every scale (0.600), and the exact box squeeze stays
  as the net. **When a check concerns what a page shows, measure the page at more than one size.**
* **A browser check that measures after the fix is not a check.** `getComputedTextLength()` returns the
  SQUEEZED length once `textLength` is set (421.44 → 100.00), so a test that measured the painted lines
  could never go red. The test lifts `textLength` first, measures the face's own width, and asserts no line
  NEEDED the squeeze — and its two mutants (the CSS line removed; the 0.52 model restored) go red by name.
* **A mutant that depends on the runner's font stack is not a mutant.** The twin that lifted the
  geometric-precision declaration went red here and green on CI's Chrome 153 runner, which rounds
  no advances. A mutation must change the PRODUCT by a known amount (a 0.4-px tracking) so the
  checker's teeth are proven on every machine; what an environment does to glyphs is a note, not a test.
* **A pin re-derived whole proves nothing; split it.** The window digest covered both slides in one hash.
  Ask 1 moved four Compare fields on purpose; re-pinning the whole hash would have silently accepted any
  other drift. The Timeline's digest is the pristine tree's own, the Compare's with the moved fields stripped
  is too, and only the whole Compare digest is new — the pin still proves everything it always proved.
* **Hand the rows to the parser, not to a writer.** Rebuilding a workbook from the rows reproduced 50 of 53
  sheet variants; a sheet name and a carriage return fell. The restore stores the rows AS READ and feeds
  the parser directly — the same path a drop takes, with nothing re-serialised in between.
* **The census you did not run is the pin that bites.** The plan named five pins; the attack's census found
  eleven more (route tables, an export census that could not read a PDF, a `loaded` dict, a mutation anchor on
  a JS line, a sheet-name substring gate, a version literal). Every one would have been a red CI cell found one
  at a time. **Enumerate the pins by grep before the first edit, not by failure after it.**
* **Three builders, one contract, no shared files.** The independent modules were built in parallel from a
  written contract naming every signature and field; the only friction was a helper name the contract did
  not mention (`risk_when`) and a field the lead needed and the contract omitted (`RiskDoc.rows`) — both
  caught by the builder reading the lead's code, as the contract asked. The seam cost was an hour, not a day.
* **"Rebuild the installers LAST" means after the last `src/` edit, not after the last big one.** CI round 3
  went red on the lockstep pin because round 2's fix re-worded ONE studio sentence and rebuilt only the pyz;
  the wheel embedded in the nine installers still carried the old sentence. The pin did its job (it named
  the file), but a cell found on CI costs a 33-minute floor run. A `src/` diff of any size — a comment, a
  string — re-runs `python -m build --wheel` + `build_installers.py` + `build_lodestar.py --check` before
  the push, and the pre-push checklist should name all three, not the pyz alone.

### 2026-10-01 — A design handoff is a claim like any other: its tokens failed AA, its copy over-promised, and its rule removed a whole subsystem only once the premise was measured (ADR-0543)

- **What happened.** The operator's "Console" design handoff for LODESTAR was built whole: a server-rendered,
  script-accelerated studio (JSON API, server-side undo/redo, palette, tour, demos, slider, drag-to-link, print), its
  own design system (A1 tokens, vendored fonts and icons), a new launch page, and — shared with Polaris² — a new
  logic-link rule (shortest route, drawn behind the items) that retired ADR-0540's whole escalation.
- **Measure the design's own numbers before shipping them.** The handoff's tokens, copied verbatim, put 93 text
  elements below WCAG AA across four views (Bright's gold 2.12:1; white on its teal buttons 3.32:1; the "faint" token
  used for real text everywhere). A sweep that composites each text's colour over the composited stack of its
  ancestors' grounds found them all in one pass; a probe of three selectors had found four. Sweep the population,
  then fix the token, not the call site.
- **A gate that admits extra types for one route must refuse them for every other.** The JSON gate let the preview's
  flag and date pair through for every action; the route then dropped non-strings, so `{"title": true}` read as a
  missing title and WIPED it, logged as a real change. "Missing" is never a safe default for a field the caller sent.
- **A range input fires `change` on every arrow key.** Twelve presses committed twelve times; the busy guard dropped
  most of them and the region swap reset the slider — +2 days for +12. Coalesce keyboard nudges into one commit and
  keep the LATEST pending commit instead of dropping it; prove it against the OLD script served by route interception.
- **`visibility:hidden` keeps its layout.** A `position:fixed` print zone repeated on every page the hidden frame still
  spanned — two identical PDF pages. Count the pages of a real PDF; a screenshot of page one cannot see page two.
- **A golden that never ran the branch proves nothing.** The first byte-identical result for the shared-sentence
  refactor was vacuous: `tuple(("a", "b", …),)` made five loose strings, so the slip never existed. Assert the branch
  ran (the worst-slip text is IN the render), then compare bytes, then mutate one word and watch both programs move.
- **User-facing copy is code.** The tour said the marking reaches "every export" (the Excel exports are always CUI by
  ruling); the README said the palette sets a data date and that everything works without scripting. Each sentence
  was checked against the code and a scripting-off browser run, and three were rewritten.
- **Retire a subsystem only on a measured premise.** "Links drawn behind the items never collide, so the escalation is
  dead code" was measured three ways (the engine stream's 232 layouts; the lead's 60 lists / 1,238 links; the old
  router moving items on 4 of 60 as the check's teeth) before the gutter, the reorder, the dashed fallback and the
  footnote were deleted rather than left dormant.
- **Two old lessons bit again, and were caught before they cost a verdict.** A worktree `checkout` refused to switch
  (the build's installer files were still modified in it), so the first full-suite run measured the PREVIOUS commit —
  read the HEAD a battery is about to measure, never the one you meant to put there. And a `pkill -f <pattern>` matched
  its own shell's command line and killed it (exit 144) — the 2026-09-29 lesson about `pgrep -f`, verbatim; stop a
  background task by its id, and check with `ps` and a bracketed pattern.

### 2026-09-30 (b) — A rule you set before the wave is the only rule you may close a lane on, a tier set before the second verifier is a draft, and a sniff that reads the first bytes is a guess (ADR-0542)

- **What happened.** Session 8 ran WP-CPM's fourth round: three new families, one lead-settling family, five classes
  confirmed (four latent scheduling-option / mode classes the importer never reads; one mixed-provenance page), nine
  instance extensions, and the lane closed on the evidence.
- **Close a lane only on the rule you wrote before the results came in.** F-24X7 filed one candidate that a verifier then
  ruled an instance of CPM-040. Whether that counts as "a new CANDIDATE" decides whether the lane closes. The honest move
  was to apply the class-boundary rule set before the wave, state both readings side by side in the ledger, and let the
  next session reopen without a re-audit if it reads the rule the other way. A rule re-read after the data is a rule
  written after the data.
- **A tier is set after BOTH verifications, and written once.** The rulings file carried T2 for CPM-048 / 049 from the
  first verifier's opinion; the second verifier argued T1; the lead raised it in chat but not in the file; an assembler
  read the file and flagged the conflict. Two sources of truth for a tier is one too many.
- **A census instrument is a claim — again.** "Starts with ERMHDR" read 0 XER for the tree's 1: the synthetic fixture
  opens with a comment line. Session 7's count was right. The second method (a regex anywhere in the head) caught it;
  without the control count the ledger would have carried a wrong number with a confident method beside it.
- **The finder can be the wrong party.** F-24X7's first run showed six engine failures; three were the finder's own hand
  walks. A hand oracle is only as good as the hand, so a red whose control also fails is a question, not a finding — and
  the engine being exact on 74 rows after the corrections is the real result of that family.
- **A brief's premise about a code site is testimony.** The lead attributed the stored-date floors to `cpm.py:2563`; the
  finder put a sentinel in the limb and it never fired over 886 entries. Hand a finder the question, not the answer, and
  expect the premise to fall.
- **Count the in-flight set before every launch.** Two verifiers were still out when two assemblers launched: four
  agents, one over the operator's cap, for half an hour. Nothing broke; the deviation is recorded because a cap that is
  exceeded in silence is not a cap.
- **A provider limit killed a wave again, and the files on disk were the recovery.** Three assemblers died mid-work; because every deliverable was written to disk as it completed, a resumed agent could re-verify its predecessor's reproducer and fix sketch instead of starting over — and one resumed agent inherited a live defect (a reproducer that FAILED instead of XFAILing) that its predecessor had just noticed. Disk-first is not bookkeeping; it is the only thing that survives a death.
- **The identity trap bit again, and the check before the push caught it.** The container's environment sets the operator's
  name as the git author and committer, and the environment beats the repo's config; both local commits carried it. They
  were re-authored before any push (a non-interactive rebase with the identity exported for author and committer, the tree
  proven byte-identical). Read `git log --format='%an <%ae> | %cn <%ce>'` before every push, not the config.
- **The lead's own teeth runner had three defects, and each one lied in a different direction.** Its marker strip matched
  nothing on a two-deep reason string (it stopped, exit 2 — the honest failure); its verdicts accepted ANY failure that
  named the test as "strict XPASS" and "failed by name" (a false pass); and a PYTHONPATH-only interpreter in a clean
  worktree has no package metadata, so the app's Law-1 net guard refused to start and every test failed for that reason. The
  tightened checks (exactly one FAILED, the named test, the marker's exception on an E line) were first proven to REJECT the
  invalid logs and ACCEPT the valid ones, then every log on disk was re-judged. An instrument is a claim like any other.
- **Editing the tree while a guard set reads it voids that run, even for one bullet.** The README gained a line mid-run;
  the result was superseded by the full gate on a clean worktree of the committed head, not argued away.
- **The authority channel is part of the plan.** Raw HTTPS to Microsoft is egress-blocked; the Learn connector serves
  the element definitions but not the support.microsoft.com rule pages. Every "MS Project does X" leg that only a rule
  page states is marked UNVERIFIED and routed to ASK-19, rather than asserted from memory.
- **A mid-session ask outside the charter is handled the same way as one inside it:** stress-test it (the how-to guide
  already exists in the user guide; three strict-xfail reproducers pin README sentences as open findings; the allowlist
  gate would list the file), then do it as its own commit on the operator's word with the conflict written down.

### 2026-09-30 — A recorded corner is a claim about a population, and the population disagreed (ADR-0541)

- **What happened.** One session gave the One-Pager an operator-picked data date, LODESTAR a launch page of its own and a
  first-run Desktop shortcut, and closed ADR-0540's three recorded loose ends.
- **An unfilled field in a kickoff is a decision the operator did not make.** The size-cap ruling read
  `[KEEP AS SHIPPED / RAISE TO … / LOWER TO …]`. The honest reading is the no-change one, said out loud, with the evidence
  (the renders) delivered — never a guessed constant and never a blocking question in an autonomous session.
- **"2 of 600" was the visible tip.** The review recorded a head on an earlier GUTTER leg on two slides; a triangle-exact
  probe over 1,800 slides found none of those and dozens of the same mis-join on plain channel legs. A corner recorded from
  one population is a hypothesis about the others — measure the class, not the case, before deciding whether to fix it.
- **A box-based geometry probe lies at density.** Heads at adjacent attachment points sit within a box's reach of a
  neighbour's leg without the leg entering the triangle: the first count was 300 of 484 seeds, the exact one 66 of 100.
  When the router itself reasons in boxes, the oracle that judges it must not.
- **Measure the fix on the population before choosing it.** The horizontal-leg check was monkeypatched in-process over 300
  slides: the class vanished, dashed links rose by at most 1.4 %, time did not move. Without that number the fix would have
  been a taste call.
- **A test seam that becomes a feature changes the meaning of every test that used it.** `onepager_today` froze "today"
  in 20 modules; as the data date, "Prepared" in those pages became the real clock. The pins were re-derived to the SHAPE
  of a date, not re-frozen — a midnight race is a flake waiting to happen.
- **A test that launches the shipped program does what the program does on first run.** The pyz e2e tests would have
  planted a Desktop shortcut pointing at the repo on a developer's machine. Every launch passes `--no-shortcut`; the
  shortcut tests own their HOME.
- **Two writers that cannot run here are still held to the format.** The `.lnk`'s PowerShell words and the `.app`'s plist
  and launcher are pinned by their own rules; the ADR says UNVERIFIED on the hosts. Silence would have been the failure.

### 2026-09-29 (c) — A fit loop needs a fixed point, a forced route judged as a copy reserves nothing, and a budget that counts one step is no budget (ADR-0540)

- **What happened.** One session made the One-Pager slide fill the page at every list size and fit every logic link
  by the operator's escalation (more space, a gutter lane, a reorder within the swimlane, then drawn dashed and named)
  — on both pages, in the .pptx and in LODESTAR — and gave the installers the tool's own Desktop icon.
- **The premise "the layout already scales" was one probe away from being refuted, and nobody had run it.** A 3-item
  slide used 13.7 % of its lane area; the row cap and the label cap dated from a slide that was always dense. Measure
  the extremes of the input (3 and 144 items) before believing a layout scales — the middle of the range hides a cap.
- **A fit loop that sizes the glyph from the row count, then the row count from the glyph, has no fixed point.** At
  40 items it cycled 16 ↔ 17 rows and shipped 94 %. The fix was not a better loop but a better RETURN: the pitch (the
  fill) and the glyph height apart, so the rows always reach the foot and the glyphs keep the size they were packed at.
- **A forced route judged as a COPY reserves nothing.** The last-resort path judged `replace(least, …)` and threw the
  judged copy away: the flagged link's tag spot was never reserved, and a later, clean-judged link ran through it —
  27 of 81 samples at one seed, invisible to every targeted test and caught by a PROPERTY test on an independent
  generator ("every erasure by a flagged link names its victim"). Judge the object you draw, and write the property,
  not the case.
- **A budget that counts only the last step is no budget.** `WORK_BUDGET` governed the reorder trials and nothing
  else, so the glyph and gutter attempts ran unmetered: 27.3 s at 144 items × 200 links. Every attempt now counts.
- **The renderer you did not test measures characters differently.** The footnote's cut assumed 0.52 em per character;
  LibreOffice drew ~0.64 and ran it off the slide. A text budget is a claim about a renderer — render it, in the
  renderer the operator will use, or in the nearest one you have, and say which.
- **A test tool's strictness is not the page's behaviour, and the difference must be measured, not assumed.** Playwright
  refused to click a bar whose label sat at its centre; the operator's pointer picks it (the label is inside the item's
  group). The check was a coordinate click, the proof a mutant that disables the pick handler — red by name — and the
  helper now performs the operator's gesture instead of the tool's.
- **Show the renders before asking for the ruling.** The brief said "render 3 / 10 / 40 / 144 in all four themes, SHOW
  the operator, and ask before capping" — the cap shipped as a NAMED provisional constant with the renders delivered,
  not as a silent choice and not as a blocking question.

### 2026-09-29 (a) — A waiter that matches itself, a fragment that needs its module, and a recount that must reproduce the headings first (ADR-0538)

* **`pgrep -f` matches the shell that runs it — again.** Session 6 wrote this trap down for `pkill -f`; session 7
  walked into the `pgrep -f` form: three "wait until the previous run finishes" loops each contained the pattern they
  polled for and waited on themselves for 40 minutes. Kill by PID; write the pattern so its own text cannot match it
  (`run\.py A0923-CPM-04[0]` matches `run.py A0923-CPM-040` and not itself). A monitor that greps its own verdict
  lines for "Error" has the same shape — it killed itself on `AssertionError=True`.
* **A test fragment is not a test until it is in its module.** IMP-011's fragment NameErrored when appended alone
  (its three imports lived in the assembler's tree module); the strict marker with `raises=AssertionError` reported
  FAILED, not XFAIL — the guard working as designed, and the lead's own fresh-tree teeth caught it where the
  assembler's tree could not. Integrate from the assembler's whole module, or make the fragment carry its imports.
* **A recount is a claim about a convention.** The coverage census's per-lane heading counts keep a file in its
  oldest PROBED bucket when a later S-mark is prepended; a naive first-token recount disagreed on three lanes. The
  integration script's self-check — "recount the untouched file and reproduce its own headings, or abort" — is what
  caught it before any write. Every generated statistic about a document needs that self-check.
* **A dry-run tree is a population choice too.** Without `src/` beside the copied tests, ruff read the package as
  third-party and flagged I001 on every module, including the pristine ones CI passes. Symlink `src/` first.
* **A provider limit is a wave-killer with a memory.** Ten of eighteen assemblers died on a weekly limit; the resume
  replayed the eight finished ones from cache only because they were backed up first and the journal was read to
  confirm it. The charter's stop-spawning rule and the operator's "Try again" were in conflict; the operator wins
  (§2) and the conflict is written down — a rule overridden in silence is a rule that no longer exists.
* **The lead's independence has two edges.** A lead cannot verify its own hypothesis (P8 / P6 second verifiers), and
  it also must not pre-test a lead it hands to a finder (R13 was left UNVERIFIED on purpose; both route leads became
  classes without the lead's reading in the finder's context).
### 2026-09-29 (b) — A fix is only as done as the mutant it kills, a targeted battery is not the suite, and the brief's own premises need attacking too (ADR-0539, resumed)

- **What happened.** The resumed session finished the review the first one stopped: five lenses and three skeptics,
  every finding re-reproduced RED by the lead on a clean worktree of the prior head, fixed, mutation-proven
  (ADR-0539's third table).
- **"Fixed and pinned" was half true, measurably.** The skeptics reverted each prior fix in a scratch copy: five
  mutants (tag spot 2, rebind at the upload sites, the Compare note, gone_reason's text, scan-after-parse) and six
  more claims (PATCH / OPTIONS, the 408 deadline, the stopped page, the member list, the CRLF build) left EVERY test
  green. A pin that no mutant can turn red is decoration; "pinned" means "a named mutant goes red".
- **The fix's own fuzz agreed with the fix; an independent one did not.** "0 of 600" held on the first session's
  generator and failed 35 / 32 on a reviewer's; the router's invariant is now checked on a generator that shares no
  code with it (QC-1: an oracle must be independent of the thing it judges).
- **A targeted battery is not the suite.** 1,099 targeted tests were green; CI's first full run found a ledger
  (`test_axis_titles`) that no targeted test read. Run the full suite before calling a feature done.
- **Attack the brief, not only the code (QC-3).** The lead's own briefs carried three false premises the agents
  refuted by measurement before building on them: base.css's CUI colours (hud.css renders), `sysconfig` inside
  `_isolate` (not loaded at start; importing it searches the uncleaned path), 6 units for the pick tag (the dark
  views' rail shrinks the slide: 7). And a reviewer's claimed consequence (a startup crash) was refuted — it happens
  in the interpreter's runpy on either tree.
- **Build shipped artifacts from a clean worktree of the commit.** With agents editing the tree, the .pyz and the
  installers were built in `git worktree add <commit>` and copied back — never from the live tree.
- **Every push cancels CI in flight** (`cancel-in-progress`): four quick pushes meant no head finished a full run.
  Batch pushes; one validated push beats three.
- **An open PR can be merged between two of your pushes.** The operator merged #724 at a head one minute older than
  the last push; the merge is the TREE at that head (compare `git rev-parse origin/main^{tree}` with each pushed head,
  never the title). The unmerged commits were replayed onto `main` unchanged (tree-identical) and went out as a new
  draft PR on the operator's word — never a reopen, never a force-push over merged history.

### 2026-09-29 (a) — A header word that is also a data value is not header evidence, a track is judged by where it DRAWS, and a typed TRUE is not the text "TRUE" (ADR-0539)

- **What happened.** One session built three operator asks: the One-Pager intake moved to C start · D finish · E
  complete (the older C date · D status layout auto-detected), operator-drawn logic links (FS / SS / FF / SF) on both
  One-Pager pages and in their PowerPoint exports, and LODESTAR — the two pages as a single-file std-lib program
  (`lodestar/LODESTAR.pyz`) carrying the SAME modules byte-for-byte. The plan was red-teamed on five lenses before the
  first edit (ADR-0539's table); the build was then attacked again by independent test writers and reviewers.
- **A word that can be a header AND a value is not evidence of a header.** To catch header rows whose only
  recognisable words sit in D or E, the new `_is_header` accepted an exact header word there — and "Complete" / "Done"
  are ALSO what a header-less sheet's first data row holds, so that row vanished without a word (the pristine parser
  had named it). **The lesson:** when a classifier's evidence set overlaps the value set it classifies, the overlap
  must count for neither side — and the failure direction to prefer is the one that NAMES (a row refused as data is
  seen; a row mistaken for the header is not).
- **A typed TRUE is not the text "TRUE".** The plan added "true" to the completion words and the ADR said so — but
  Excel stores a typed TRUE (and a checkbox) as a boolean cell, `t="b"` `<v>1</v>`, which the shared reader returns
  as `"1"`: the vocabulary change served only a formula or text-formatted TRUE. Found twice, independently (the
  lead's own read of the reader and the intake test writer). **The lesson:** a claim about what a user TYPES must be
  tested through the bytes the application WRITES for it, not through the string the author imagined.
- **Judge a track by the height it draws at, not by its offset.** The router stacked parallel legs by comparing
  offsets from each channel's centre — but each link's centre is measured over its own x-range, so two links at
  "offset 0" landed 0.4 pt apart and read as one line (7 undisclosed pairs at 36–64 items). Comparing drawn heights,
  and letting a link fall back to the next free gap between its two items before declaring "crowded", took the
  undisclosed overlaps to 0 and the crowding note from "fires on a 6-item Compare" to "fires at 60+ / 144+ items".
  **The lesson:** a warning that fires on a small input is noise, and noise gets the warning ignored — measure WHEN
  a disclosure fires, not only THAT it fires.
- **A std-lib HTTP server is not "http.server plus our gates".** On HTTP/1.1 a refused request's unread body is parsed
  as the next request — past both gates; `rfile.read(n)` allocates `n` before reading; a joined static path serves
  `../` from a filesystem package. Each was measured by the red team, not assumed; each is now a test.
- **Verbatim packaging forces honest seams.** Carrying the One-Pager byte-identical into a `.pyz` meant cutting three
  leaves out of the web monolith (`tableset`, `htmlkit`, `security`) and one out of the page modules
  (`onepager_actions`) — the `X as X` re-export idiom made each cut free for every old import path, and the lockstep
  test makes drift loud. The recurring cost is named where it bites: edit a carried file, rebuild the `.pyz`.
- **A server built from the standard library owes every response the same headers — including the
  ones the standard library writes itself.** `send_error` (an unknown method, a long URI) bypassed
  the one send path; completing the headers in `end_headers` covers every writer at once. And a
  shared state lock must never be held while a client's body arrives: one stalled client froze
  every page until the body was read BEFORE the lock was taken.


### 2026-09-28 (a) — The corpus is a population choice, a resume is a claim, and the lead's own hypothesis needs a second verifier (ADR-0537)

- **What happened.** Session 6 continued WP-CPM: 31 candidates → 28 claims → 27 reproduced and 1 held, plus UI-001 —
  28 classes confirmed, mostly in drag, the path counterfactual and the driving-slack trace. Mid-session the container
  restarted, the workflow's resume redid finished work, and orphans kept running.
- **The corpus is a population choice.** The plan's Q6 said the project day is 480 minutes on 44 of 44 files — true of
  the 44-file corpus (goldens + intake `.mpp`), false of the committed tree: the intake's MSPDI `.xml` files include
  `TP2_Bridge_4x10_Calendar.xml`, a 600-minute day, on which the Path Analysis's fixed 480 is live (CPM-018). **The
  lesson:** when an instrument answers "is this shape in the repo?", census the tree the operator can load, not only the
  population the instrument was built from.
- **A workflow resume is a claim.** Resumed from its run id after the restart, the workflow missed its cache and re-ran
  three finished assemblies over their own evidence. **The lesson:** read the journal (which runs finished, where their
  records sit) before trusting a resume; name the canonical run explicitly (the one the lead validated).
- **Assembling per claim, with every result written to disk first, survived a container restart.** Scratch outlived the
  process; every finished record was intact and the lead finished the rest with plain sub-agents. The design that paid
  off is "one agent, one claim, one directory", reconciled from disk rather than from agent replies.
- **Lock contention on the one suite lock was the bottleneck,** not CPU or agents: blast-radius suites queued behind
  each other (and behind orphans holding the lock after the restart). Budget a wave by lock-holding time.
- **Lead-originated hypotheses need a second verifier.** Four classes grew from the lead's own observations (LD-1 / 2 /
  4 / 7); the lead cannot independently verify its own lead, so each got a second claim-only verifier (P8). P1 and P8
  agreed that CPM-010 is latent on served pages, and that reading was adopted over the finder's "live". The finders, for
  their part, refuted two other lead starting points outright: LD-5 (half-to-even rounding is ADR-0515's rule) and LD-1's
  cited line (`drag.py:177` does not exist). A lead's observation is testimony, like anyone's.
- **Traps paid for.** `pkill -f <pattern>` matched the lead's own shell (exit 144, twice) — `pgrep`, then kill by PID. A
  scratch tree with `src/` symlinked turns a patch's fallback into a write to the checkout — give any tree a patch may
  touch a real copy of `src/`. A restart leaves orphan processes holding locks, and an orphaned test's headless Chromium
  attempted two CONNECTs to www.google.com:443 despite `--disable-background-networking` (denied by the proxy) — list
  and stop orphans after a restart, and read the proxy's log.

### 2026-09-26 (a) — The engine can be right while the page is wrong: measure the page, and treat a fix sketch as a claim (ADR-0536)

- **What happened.** On Hard_File_updated3 the engine's `project_finish_wall` reproduced MS Project's Saturday finish to
  the minute. 22 presentation sites never read it, so every page printed Friday. The parity oracle pinned
  `project_finish_wall or offset_to_datetime(...)`, and `PARITY-REPORT.md` called the finish "exact". The claim was
  proven on a number no page prints.
- **The lesson.** Where a figure exists in two representations, the oracle belongs on the one the analyst reads. Render
  the page, which is QC-1's own rule; the engine value is an intermediate.
- **A fix sketch is a claim too.** The first sketch for CPM-001 answered the reproducer and 500'd the dashboard through
  a cached struct (`_DashCore`) that did not carry the field. A blast-radius run over tests/web caught it (34 red). A
  sketch that passes its own reproducer has shown nothing about its neighbours.
- **A documented rejection is testimony.** ADR-0522 rejected "the delay belongs on finish-type anchors" on a "+7 low"
  measurement. Re-running its rejected variant at its own commit showed those rows were an early-date residual of the
  engine at that time, not the rule. At HEAD the variant is exact (CPM-003).
- **An instrument's helper is a population choice.** Rendering starts with `offset_to_start_datetime` instead of the
  product's `span_start_datetime` added 858 phantom Start differences. Measure with the helper the product uses, or
  say why not.
- **Metamorphic relations earn their keep on latent defects.** A redundant SS0 link that CPM math says cannot matter
  moved the project finish by two working days (CPM-005). No committed file carries the shape, so no stored-value
  census could have found it.

### 2026-09-25 (e) — A number that is free on `main` is not free, and a package's own checklist is not the gate (ADR-0535)

- **List the OPEN pull requests before you number anything.** The package checked "ADR-0534 must still be free" against
  `main`, and it was — while draft PR #719 had already claimed 0534 and the entry label "2026-09-25 (b)". The
  uniqueness guard (`test_adr_numbers_are_unique`) would have fired on whichever pull request merged second. The fix
  was cheap because it was caught before the first commit. The check that caught it was the one no checklist listed:
  what else is in flight.
- **A cited sentence is testimony until its file is grepped.** Five documents credited `.claude/skills/README.md:47-49`
  with a sentence that lives at ADR-0344:85-86. The ledger had recorded the misattribution, and the documents built on
  it never picked the correction up. When a correction lands in one record, grep every sibling for the same claim.
- **A package's own pre-push checklist is not the full gate.** The charter's fast guard set is what an audit session
  runs. CLAUDE.md's full gate still binds any commit that adds 45 tests to the suite.
- **Read code cut from a document before executing it.** The harness refused to run the document's extractor until
  its source had been read in full. That is the right default for any script that arrives inside a file someone
  uploaded.
- **Path length is a portability claim.** A 209-character ADR filename would have been the tree's longest path by 25
  characters, and that is a Windows MAX_PATH hazard for anyone cloning into a deep folder. Keep new paths under the
  tree's current longest.

### 2026-09-25 (d) — A refutation pass that refutes nothing is only trustworthy where it narrowed something, and a package that waits must be re-based every time the base moves (ADR-0535)

- Forty-seven findings went to fresh-context refuters told every one was false, with eight mandatory attacks each and a different reproduction method from the prosecution's test. None was refuted outright. **That zero is only worth reporting because the pass produced narrowings:** IMP-002's population qualifier was wrong in the letter (one committed synthetic fixture has the single-block shape, no shipped number moves), DOC-004 lost one of six statements to a dated heading, TST-003 turned out to describe a documented deliberate decision and was withdrawn, and DOC-014 was already fixed on `main`. A pass that changes nothing has not been run hard enough; write the narrowings first and the zero last.
- **A package built against a base that moved must be re-based, file by file.** Three upstream commits landed while the operator held session 1's package: the campaign ADR number (0527 → 0532), six register rows (closed upstream), every kickoff prompt's §0 line, the queue, the DOC-014 marker step and README-APPLY all changed. Re-run `git fetch --prune origin` before touching any deliverable, then grep every file for the old numbers.
- **A package that waits will be re-based more than once, so make the re-base a procedure, not an event.** Session 3 found `main` one commit past session 2's base: #718 took ADR numbers 0532 and 0533 and closed R-48 and R-51, so the campaign ADR moved a second time (off 0532), two rows left the queue, and every §0 line changed again. The second re-base was done by a script that asserted the count of every replacement, then proved by re-running the reproducers, the mechanism checks and the whole apply procedure on the new base; the package's `README-APPLY.md` now carries that procedure for the next time.
- **A census instrument is itself a claim.** Session 1's MSPDI count (42) came from a filter that looked for the namespace in each file's first 4,096 bytes; one fixture's comment header pushed its root element to byte 4,616. The refuter counted 43 by a different method and the discrepancy exposed the instrument. Control every census with a second method, and record the window the instrument used.
- **A documented deliberate decision is not a finding, even when the sentence describing it is stale** (charter §4): withdraw the class, keep the one true sentence as a scope note, and withdraw the ask that assumed the decision was open.
- **A fixed-upstream finding keeps its evidence and loses its marker — and the un-marked pin must be shown to fail by name on the old tree**, or it pins nothing. DOC-014's pin read `1 failed` on the `8c71c639` clone and `1 passed` at `f1b691f3` (and again at `6bc3138b`) before it was accepted.
- **The model a session ran on is a fact to verify, not to assert:** the harness transcripts record a model id on every message; read them rather than repeat what the prompt said.
- Session 1's lessons (2026-09-23, recorded now because that package was never committed): **a gate is only as wide as its tokenizer** — 1,212 numeric code points (1,242 under Python 3.13), nine dash forms, number words and zero-width splits never reach the AI figure gates, so audit the tokenizer before the rule it feeds · **validate the thing that is used** — the Law-1 loopback check judges an endpoint's text while the transport connects wherever the resolver points · **compute the overlap before promising order-free work** — 14 of the 21 repair units share a file · **pin a predicate, not a count** — a population counted on one interpreter is a different number on another · **a truthful state document can close a finding** — plan for a document rewrite to be a fix · **re-derive every figure before it reaches a deliverable**, including the ones a colleague wrote down · **a plan that can only run from the tree is a plan that can be lost** — in a read-only session each kickoff prompt carries its finding's claim and authority.

### 2026-09-25 (b) — A carried "wart" is a claim too: its two halves were different defects on different entry paths

- **Probe every entry path the claim names, not the one it implies.** "The notice is a print the icon never shows, and it prints port None" read as one defect. The probe split it: "port None" happens only on the console entry point (no port passed), whose print IS visible; the icon passes 8321, prints the right text, and shows it to no one. One fix per mechanism, and only one was a code defect.
- **An interpolated argument is not the value the code used.** The notice printed the caller's `port`; the launcher had already replaced it with an ephemeral pick. Name the variable the decision was made on.
- **The mutant that "almost works" is the one to run.** Capturing the port after the relocation also removes "None", and it names the wrong port as busy. Both parametrized cases caught it; a test that only asserted "no None" would have passed it.

### 2026-09-25 — A register row is not re-read when the evidence that settles it lands elsewhere; a metric's population is half its definition

- **Read the artifact the row cites before pricing the row.** R-48 said the library carries `IncludeComplete=true` on the "8. High Duration" tile. Both committed `.aft` snapshots say `false` in both filters, and neither file has changed since its upload — the premise was false on the day it was written (ADR-0473), and it sat as a priced T1 row for eighteen days. Ten minutes with a regex over the library settled what the row priced as "S, needs a Fuse ribbon".
- **When you pin an oracle, grep the register for the rows it answers.** R-48's own "first executable step" — a Fuse ribbon on a file with a completed activity over 44 baseline days — was executed by ADR-0518's 87 / 927 pin eleven days before this session, on a file that carries 77 such activities (164 / 1,569 if the tile admitted them). Nobody re-read R-48 because the pin landed under R-76. A row must name the oracle it waits on, and the session that lands that oracle owes the register a grep.
- **A count that matches is not yet a metric; the population is half the definition.** R-51's count reproduced Fuse's 68 / 65 / 47 / 41 under the planned-or-in-progress rule with or without milestones in the population; only the RATIO (0.80 against 0.62 on Hard_File) separated the two populations. Pin the ratio beside the count whenever the reference prints one.
- **Name the instrument that sees the clause a surviving mutant hides.** Dropping the milestone clause left the whole parity oracle green — no committed save carries an estimated milestone — and only the hand-built unit test went red. The right response was to record which instrument guards the clause, not to fabricate a fixture so the oracle could "see" it.
- **A citation cap turns set-equality into subset-and-count.** The health check cites at most 50 offenders; the 65-mark sheet cannot be compared as a set. Assert what the cap allows (subset, equal count, set-equal where the count fits) and say why in the docstring, rather than raising the cap for a test.
- **Fuse's writer omits `r` on consecutive cells** (ADR-0516 M10, re-paid): the first X-mark extractor crashed on a `<c>` with no reference. A document-order reader that slides columns is the only correct shape; the committed oracles already carry it — copy it, do not rewrite it.
- **Check the binary, not the exit code (again).** `ruff` on PATH here is 0.15.8; CI resolves 0.16.9, which also formats fenced python inside Markdown. The full-gate skill names the trap; the ADRs were written without python fences and checked with the absolute path.

### 2026-09-24 (c) — A register row's PREMISE is testimony: three of five rows were wrong about the mechanism, and the file's own stored fields settled what the plan could not

- **Read the row's mechanism before its remedy.** R-22 said "wbs.js builds the table and is byte-frozen" — it builds no table and only one call site is pinned. R-32 said "hold a static asset" — there are no web fonts and a held stylesheet moves nothing; the race is a two-frame seat-and-extend chain inside the page. R-21 said "stripping the sticky cells measured 50" — on this box stripping reaches 86–115 on the only sequence that discriminates. Each remedy would have been executed correctly against a false premise.
- **Reproduce a race from INSIDE the page, then hold the thing that races.** Four Playwright sampling scripts and CPU throttling × 20 saw nothing; a MutationObserver installed at document start showed the 137 → 216 header flip on every load, 50–110 ms wide. The induced delay that makes the mutant deterministic holds `requestAnimationFrame` per hop — the CI-03 method's spirit (hold, then prove the hold bit) applied to frames instead of bytes.
- **A substring locator is a test that passes by accident.** `filter(has_text="6")` matched five rows and clicked WBS 1; the overlay read 7 against 6 and the count caught it. Match a row by its header exactly.
- **When the plan needs a rule the corpus stores the answer to, read the stored field, not the derivation.** Whether MS Project's Total Slack on started work is min(start, finish) or the finish slack alone was settled by two elements nobody had censused: StartSlack 0 and TotalSlack == FinishSlack on 1,159 of 1,159. The derivation (restart ≥ AS) agreed, but the file is the evidence.
- **One counter-witness refutes a rule; it does not become a residual.** The clamp reproduced 22 of 23 negative-finish-slack started activities; UID 187 stores LF 3.5 days below EF with the same negative slack. "22 of 23" is not a rule with an exception, it is an unknown rule — leave it unbuilt and name the witness.
- **A settle criterion without its instrument, sequence and box is not a criterion.** "p95 ≤ 50 ms" was already met on the wheel sequences without any change and unreachable on the re-aim sequence with every sticky cell stripped. Commit the probe first; then price.
- **When two rulings combine, say what the combination does before it lands.** "Keep `is_critical` pure" (ADR-0527) plus "the record's slack is zero" (R-71) makes the pure flag read True on every finished activity. Nothing reported moves (every product figure is effective or incomplete-only), but the raw-flag census had to be re-scoped and the operator told — in the ADR, as a question, not buried in a floor.
- **A rule you change in the engine is spelled again in the tests.** `is_critical` consumers in `src/` were censused before the R-71 edit (none raw); a TEST helper spelled "driving tie" as `total_float <= 0` on both ends and, once finished work read zero, picked a 100 %-complete tie — one red in 5,979, identical in all three CI jobs. Census the tests' spellings of a changed predicate too, not only the package's.
- **Write the test name you cite, then grep it.** A docstring named `test_hard_file_ribbon_ev_ac_from_bookings`; the real test is twice as long. Caught by an `awk` over the file, not by the suite.

### 2026-09-24 (b) — "Contains no identifying text" is not "derived from nothing"

- R-13's run id had a test asserting it contains no user, host, home or pid. A mutant that set it to `sha256(hostname)[:16]` passed that test: a hash of an identifier contains none of its text. Only the test that spawned two real interpreters — and required their ids to DIFFER — killed it.
- **The lesson:** to prove a value is random, test the property randomness has (independence across draws), not the absence of the strings you fear. Absence checks are necessary and never sufficient.
- The writer census before the edit (one writer, one caller) is what made a two-key change safe to call complete.

### 2026-09-24 — A clamp is not a floor, a green census can be blind by construction, and the render found what 23 tests did not

- **Clamp order matters.** "Cut every bar to the chart, keep the 3-pt minimum" drew 88 of 3,751 fuzzed bars BACKWARDS past the left edge — the ones ending exactly on the window's first day — because the floor ran after the cut. A property fuzz (every shape inside `[X0, X1]`) found it in one run; no hand-written case did.
- **Render before you believe the layout tests.** Every window test was green and the Compare slide still printed "Overall GTA Window" over the "BobbySon" lane name: ADR-0526 only lets a row with NO prior side carry its label inside its bar, and a window makes full-width unchanged bars common. Rendering through the real form in Chromium found it; a fuzz census then priced it (378 → 20 of 7,161).
- **A census can be blind by design.** `test_ui_control_effect_census` stayed green after two new forms landed — it harvests zoom/fit/pan families only. Read what a guard harvests before counting its green as coverage.
- **Inherited docstrings are testimony.** A re-baselined test's docstring asserted "the corpus no longer holds a finished activity on the critical path"; the golden census named four. Correct the prose in the same commit that moves the pin.
- **A rule moved upstream strands its downstream copy.** Once `critical_path` itself excludes recorded-complete work, DCMA-12's copy of the filter can be reached by no product path — delete it and say why, or it becomes the next surviving mutant.
- **Delegated mutation batteries pay when the harness is proven first.** The subagent printed `module.__file__` under its PYTHONPATH before any mutant, refreshed its snapshot when the lead edited mid-run, and re-ran the whole battery — its two survivors were one real missing test.

### 2026-09-23 — "pair what is left over" sounds like tidying and is a fabrication; a green test can be one whose example never touches the rule (ADR-0526)

- The obvious extension of "same name + same date = one item" was to pair the copies left over. The skeptics built a rolling monthly review (1/1, 2/1, 3/1 → 2/1, 3/1, 4/1) and it produced a +90-day slip that never happened, promoted to the headline's worst slip. Elimination pairing is a guess wearing a rule's clothes: leftovers stay NEW / REMOVED / DUPLICATE NAME.
- Two tests passed under a mutation that should have broken them. One used "Completion pending" to prove a word boundary — but "completion" never shares the letters of "complete"; the example could not reach the rule. The other exercised a summary strip on a lane that was never dense enough to hit the floor. **Lesson: when a test goes green on its first run, mutate the exact line it claims to guard — the defect is often the EXAMPLE, not the code.**
- A number I wrote mid-session ("33 Excel files omit rows") was a count of files with gaps across ALL producers; the Excel-only figure is 18 of 51. Re-derive a figure before it reaches a doc.
- A PR landed on `main` mid-session and took the ADR number I was about to use: fetch `main` before numbering, not after.

### 2026-09-22 — R-77 / ADR-0523: the axis pair, and four traps paid for in one session

**The provenance rule applies to the ORACLE, not just the value — and I broke it.** QC-2 says know
where a number came from before trusting it. I applied that to R-77's *figures* and not to its
*instrument*: I measured the engine's RENDERED WALL INSTANT against MS Project's stored instant,
found the row's classes reading 104 / 0 / 11, and published that "the 212 and the 25 reproduce under
no constructible measure" in the ADR, the handoff, the kickoff, the roadmap row, the commit message
and the PR body. R-77's figures are measured on the **AXIS** — the engine's working-minute OFFSET
against the stored instant projected segment-aware. On that oracle, re-measured on a proven-pristine
worktree with a projection written independently of `engine.cpm`'s own helpers, the row's started
decomposition reproduces EXACTLY (1,144 / 11 / 4) and **its 25 reproduces exactly** (34 completed in
the +54..60 band, 25 with an agreeing start). Only the 212 fails to reproduce (323). Two surfaces,
both real, both named by the row — and I declared the row's numbers unreproducible while measuring
the other one. **Before declaring a claim's figures irreproducible, reconstruct the instrument that
produced them; an oracle mismatch looks exactly like a refutation.** The tell was available and I
walked past it: the row's own decomposition ("15 starts inexact in all, 11 the holiday / clamp
class") is a fingerprint of its instrument, and a measure that reproduces one of a row's numbers
exactly while zeroing the rest is far more likely to be the wrong ruler than a wrong row.

**The corpus could not have found it; the adversarial sweep did.** A 53-agent blast-radius sweep,
run against the naive shadow while the guarded version was being built, reported that the change
"breaks the origin contract `datetime_to_offset(start, start) == 0` on any schedule whose
project-start time-of-day is not the calendar's first segment start." That claim was about the
NAIVE shadow, but re-scoped to the shipped version it still held — and it was **already pushed**.
ADR-0312's precondition bounds only `start_tod + mpd <= 1440` and returns a legal 09:00 start
UNCHANGED, so anchoring the intraday term at the segments read that origin as 60, and an 08:00
start on a declared 24-hour day as **480** — an axis shifted by a working day. All 44 corpus files
start at 08:00 on an 08-12 / 13-17 calendar, where the start's worked position is 0, so **every
measurement in the unit was blind to it by construction** and CI would have stayed green forever.
The lesson is not "run more agents": it is that **a corpus is a sample, and a contract is a
quantifier**. `f(x, x) == 0` is a claim about ALL x; no number of files can establish it and one
counter-example refutes it. Properties of a function get property tests, not corpus censuses.

**A shadow copy of `src/` is not the tree.** The standing recipe (`cp -a src <scratch>/vN/src;
PYTHONPATH=<scratch>/vN/src`) silently breaks every MPXJ-dependent path, because the vendored-MPXJ
discovery walks up from the PACKAGE's `__file__` and a shadow that holds only `src` has no
`tools/mpxj`. The first suite run under the shadow reported **22 failures and 3 errors** in
`tests/importers` — Java discovery, conversion, sidecar views — every one of which read as a
consequence of the change under test. The pristine control was **486 passed**, and symlinking
`tools/` into the shadow root turned 22 failures into **382 passed with the code unchanged**. A
session that skipped the control would have spent the day chasing regressions that did not exist.
**The recipe should be: `cp -a src <scratch>/vN/src` PLUS symlinks for `tools/` and
`00_REFERENCE_INTAKE/`.**

**`schedule_forensics.__version__` reports the INSTALLED distribution, not the imported source.**
It is resolved through `importlib.metadata`, so a shadow-copy measurement that checks the version to
confirm which tree it loaded gets the wrong answer every time — the v1.0.281 worktree reported
**1.0.286**. Probe for a SYMBOL instead (`_succ_free_start_wall` exists only from ADR-0522), and
prove the probe with a named positive AND a named negative.

**A pin that is projected and rendered by the same ruler cancels its own error.** The first census
compared the engine's rendered instant against MS Project's stored instant and found R-77's class-1
population to be ZERO — because a stored date read through `clamp()` and written back through the
same `clamp()` round-trips exactly. The defect was invisible to the measure and visible only at the
PROJECTION, where the row's four reproduced exactly. **When a claim is about a conversion, measure
the conversion, not the round trip.**

**Never run two suites concurrently when either binds a port or spawns a JVM.** Three suites were
launched at once and the MPXJ/JVM family failed; later two web runs were launched side by side and
one Chromium audio test failed in the v2 run and not the pristine one. Both passed alone. The rule
QC-1 already states — never measure a tree a battery is mutating — extends to shared *resources*,
not just shared files.

**And the row was right about the mechanism, wrong about its numbers and its witness — again.** R-77
named 212 / 25 / 4 and EVM2 UID 23. Only the **4** reproduces, and only under a measure the row's
prose does not state. EVM2 UID 23 is exact on both axes. The class the row does NOT count —
**15,224 of 22,105** rendered finishes sitting one lunch gap early — is the defect. This is the third
consecutive unit (R-74, R-09, R-77) where a register row's arithmetic survived and its population
did not. **Re-measure a row's population before pricing its remedy; the row's own filter is a claim.**

### 2026-09-22 — an oracle's POPULATION is a claim: the filter that built R-74's evidence excluded exactly the rows that could have refuted it (ADR-0522, R-74 closed)

* **"0 of 3,315" was true and meant nothing.** R-74 proved MS Project never stores a free slack above
  its total slack by counting the activities that store BOTH elements. But the MPXJ writer omits a
  zero duration (ADR-0490's own bytecode fact), every one of the 1,230 rows with a NEGATIVE stored
  total has its `FreeSlack` omitted, and **the inversions live exactly in those dropped zeros**. Read
  with the writer's rule, MS Project inverts the pair on 1,227 rows. *A population defined by "carries
  the field" silently excludes every case whose value was zero — and zero is rarely a neutral value.*
* **The repo already owned the inference and did not apply it.** ADR-0490 and R-62 established
  "absent == a dropped zero" for `TotalSlack` from the same writer. Nobody carried it across to
  `FreeSlack`, so an audit row built its whole case on the un-inferred half. *An inference proved for
  one field is a candidate for every field the same writer emits.*
* **Both prescribed remedies failed, and the mechanism that mattered was unnamed.** Measuring free
  slack to the successors' LATE starts collapsed the exact count 2,471 → 963. "Bounded by the total"
  as literally written manufactured 1,239 negative free floats the corpus never stores — it needed the
  bound floored at zero, which the row does not say. And the second real mechanism was not in the row
  at all: ADR-0474 had put a leveled successor's delay INTO its early start and OUT of the need it
  presents backward, but never out of the free-float measurement. *A row's remedy is a hypothesis with
  the same standing as its finding, and a plan that only tests the remedies it was handed cannot find
  the one it was not.*
* **A pin moved to accommodate a defect looks exactly like a pin moved by a fix.** ADR-0474 moved
  `float_free_0` on Project2 71 → 68 and wrote the reason down — "the leveled successors start later,
  so three more predecessors carry free float" — which is the bug described as a feature. MS Project's
  own stored values say 74. *When a change moves a parity pin, ask what the REFERENCE TOOL says the
  number is, not whether the movement is explainable.*
* **Two keys collapsed a 29-file corpus to 25 and then to 28.** Converting the intake `.mpp` files by
  basename lost four (`Project2`, `Project5_TAMPERED`, `SRA Large Test File2` repeat across
  directories); flattening `/` and spaces to `_` still collided `Large Test File.mpp` with
  `Large_Test_File.mpp`. And a `*.xml` glob saw 4 of the 15 goldens, because 11 are `*.mspdi.xml.gz`.
  *Every naming scheme is a hash function; verify it is injective on the actual inputs, and count the
  population before believing a census built on it.*
* **A consumer census keyed on the attribute name cannot see a consumer keyed on the metric id.** The
  same defect-accommodating pin lived twice: `test_float_bands.py` (found by grepping `free_float`) and
  `test_forecast_views.py` (keyed on `data["float_bands"]["float_free_lt10"]`, invisible to that grep,
  found only by RUNNING the suite). *Sweep the identifier space the consumers actually use — the field
  name AND the string key — or run the suite and let it tell you.*
* **Never measure a tree a battery is mutating — this is what ignoring it costs.** A background full
  suite overlapped this session's version bump, doc rewrite and installer rebuild, and produced 17
  failures of which **16** were the version chip, settings receipt and wheel lockstep re-reading a tree
  that had moved. Exactly one was real, and it was sitting inside the pile. *A batch of failures you
  have to triage is worse than no run at all, because the real one hides in it.*

* **The honest statement of a fix is the one that isolates it.** Raw counts said the change cost 41
  newly-low figures. Restricted to the 2,926 rows whose TOTAL float already matched exactly, exact went
  79.5% → 97.7% and the low count did not move at all — all 41 sit on rows whose own total is still
  wrong, which is the new bound faithfully propagating a *different* defect. *Report the measure that
  could separate your change from the residual it inherits, or you will be arguing about the wrong
  number.*

### 2026-09-21 (c) — every crude filter under-reports, and it under-reports in the direction that makes the work look done; a kickoff is testimony and this one was another project's (ADR-0521, R-09 closed; R-80 registered)

* **Seven instruments under-reported in one unit, all the same way.** A zero-arg `render();` regex said
  7 of 13 sites where the truth was 13 of 13 — `curves.js` passes `render` by reference, which the
  regex could never see. A `fetch("` grep missed `fetch(buildURL())`. A route census that excluded
  `{param}` routes lost four modules. A "dependency called inside the span" test confused *defined*
  with *called* and read 4 of 13. A `src="/static/X.js"` matcher returned empty where the tag was
  plainly present. And **the repo's own ledger literal** — `"Failed to load the"` — hid three
  modules behind a definite article, which is why R-09's population was registered as 13 when the
  class is **16**. **The lesson: a filter's population is part of its claim; measure the filter
  before trusting the count, and prefer the execution to the grep.** Every one of these six was
  wrong in the direction of "fewer sites, less work".
* **The seventh instrument was mine, and it made me tell the operator a pin did not exist.**
  A search for `read_bytes|st_size|getsize|hashlib` FILTERED to lines mentioning
  `static`/`.js`/`script` found no byte pin over the vendored JS, so R-09's phrase "each
  byte-frozen script re-baselined and dated" was reported as prose about care rather than an
  automated guard. It IS a guard:
  `tests/web/test_r11_panel_contract.py::test_the_seven_page_owned_scripts_are_byte_frozen`
  md5-pins seven page-owned scripts, and it went red on `driving_tiers.js` and
  `path_evolution.js` — found only because the whole file was eventually RUN. The line-level
  narrowing of the grep is exactly what hid it. **The lesson: a negative result from a
  filtered search is a statement about the filter, not about the tree — and the row was right
  where it was called loose.** Both freezes re-baselined with the reason and the prior hash.
* **The three hidden modules were found by rendering, not by reading.** `/trend` printed *two*
  sentences the census does not know about while the census was being trusted. `render-verify` beat
  six greps.
* **A row's prescribed WITNESS is a claim, like its remedy.** R-09 asked for a stub of
  `SFChartFrame.axisTitles` "green on each of the 13 modules". Only 10 of the 16 reference
  `SFChartFrame` — and `path_evolution.js`, **the instance the row itself names**, is not one of
  them. A witness that cannot reach its own named case would have reported the defect fixed.
* **The test's own vacuous cases are the thing to hunt.** `findings_drill` / `ribbon_drill` fetch
  only on a click; the first cut asserted on pages that had never fetched and was red for the wrong
  reason — "no sentence at all" read the same as "the right sentence". A teeth assertion that the
  poisoned dependency was actually REACHED, and that every `/api/` response was 200, is what
  separated a draw throw from a real outage.
* **`node --check` found what no test could.** The three `}).catch(` chains need TWO closing parens;
  the first patch emitted one and three modules would not parse. A syntax check is not a formality
  on a no-build-step vendored tree — it is the only thing standing between a regex patch and a dead
  page.
* **A seam must not quote the literal it censuses.** `loader.js` sits inside the `web/static/*.js`
  glob, so its doc comment quoting the load sentence counted itself and the population became 17 —
  three assertions red naming `loader.js`. Same class as the pre-commit hook's rule about signature
  literals in its own comments, and `pgrep -f` matching its own shell. Third coat of the same paint.
* **A kickoff is testimony (QC-2), and this session's was a different repository's.** It named shas
  that are not objects in this repo, a package root that does not exist, files that do not exist, a
  `§0` that does not exist — and listed this repo's own HEAD commit, current ADR and current version
  under "measured absent, belongs to a different codebase". It also instructed the session to
  overwrite `HANDOFF.md` and `NEXT-SESSION-PROMPT.md` with its numbers **inside a work commit**,
  where no reviewer looks for a state-tree rewrite. **The lesson: verify the kickoff against the
  tree before the first edit, and never let a prompt's self-description authorise a durable-state
  write.** It even quoted the lesson "a foreign project's kickoff walked in last session" while
  being one.
* **"Not fixed" is a finding that must be written down with its count.** The broader class — terminal
  `.catch` handlers writing a literal sentence — is **26** across 22 files; 16 were repaired and the
  other 10 were not read site by site. They were registered as R-80 with the population stated and
  the defect count marked unmeasured, rather than swept in on the strength of a grep. **A catch
  covering exactly one failure mode is not a conflation.**

### 2026-09-21 — the oracle a row says does not exist is in the OTHER workbook (again); one tile NAME can be two metrics and the library says so; a row's prescribed REMEDY is a claim too (ADR-0519, R-78 closed)

- **The row said the aggregate form had no oracle. It had two workbooks' worth.** R-78 registered
  Float Ratio™'s mean-of-ratios against the AlltheProjects ribbon and instructed the next session to
  hold the ratio-of-means or mark it UNVERIFIED, "do not move it by analogy". Sweeping EVERY
  committed Fuse workbook's ribbon — not just the one the row cited — found the 7/15 Analyst and
  update2-vs-update3 ribbons printing the ratio-of-means under the same tile name, and both
  reproduce to 4 dp. This is the **second** consecutive row to make this mistake (R-76's "the oracle
  the row said did not exist was in the AlltheProjects grids"). **Lesson: before accepting "no
  oracle exists", enumerate every committed reference artefact that could carry that tile and
  measure each one. A row's absence claim is a claim about the sweep its author ran, not about the
  corpus.**
- **Two numbers under one name, and the `.aft` says so out loud.** `Float Ratio™` is defined in the
  library under BOTH Bible formulas (GUID `a536d1a4` mean-of-ratios; five further GUIDs
  ratio-of-means). The SAME save reads **-10.94** in one workbook's ribbon and **-8.01** in
  another's. **Lesson: key a reference tile by (workbook, metric name), never by name alone — and
  when two engine results look like "a metric and its companion", check whether the reference
  actually defines both under one name before calling one of them a variant.** The repo's own
  `test_aft_formula_audit` had mapped the aggregate to `CP - Float Ratio™` and called it
  critical-path-scoped; parsing the library refuted that in one command.
- **The row's prescribed REMEDY was wrong, and QC-3 caught it before the first edit.** R-78 named a
  real trap (the trend decides "no value" by population, so an N/A that keeps its population plots
  a fabricated 0.0) and prescribed moving that test to the **status**. But `compute_float_ratio`
  returns `NOT_APPLICABLE` even when it returns a figure — the metric is informational and carries
  no threshold — so the prescribed fix would have blanked the entire trend chart. **Lesson: a plan's
  REMEDY is as much a claim as its finding. Run it against the artefact before implementing it.**
- **A field that already means two things cannot carry a third.** `NOT_APPLICABLE` was spent on "no
  threshold", so `population == 0` was the only "this carried no figure" signal every consumer
  already reads. The honest N/A therefore does **not** keep its candidate count — and that cost is
  disclosed rather than smuggled. **Lesson: when a new state needs a carrier, first read what the
  existing fields already mean to their consumers; inventing a third meaning for an overloaded enum
  is how a chart starts lying.**
- **A refuted blanket sweep does not refute a single site.** ADR-0515 refused R-04's sweep of
  `round()` toward `round_half_up` *because no reference display was known at that precision*. Here
  one was found: the `.aft` declares `FormulaFormat='{0:N}'` (two decimals) for this metric where a
  sibling ribbon metric with `FormulaFormat=''` writes `0.045833333333` raw, and the ribbon's ONLY
  tie — `TP4_DataCenter_v1`'s exact 5/8 — is WRITTEN 0.63. **Lesson: "measured-false, do not
  re-chase" attaches to the CLAIM that was measured. New evidence about a different claim (one site,
  with a display) is not a re-chase — but say which claim you are answering.**
- **Write the witness from the measurement, not from the prose.** The kickoff named UID 389 as the
  24-hour file's zero-remaining witness; the test asserted exactly `[389]` and went red on the
  measured `[267, 302, 385, 389]`. The code was right and the assertion was narrow. **Lesson: a pin
  copied from a handoff's example inherits the example's scope. Re-measure the set before pinning
  it — and be glad when a too-narrow pin fails, because that is the pin proving it can.**

### 2026-09-20 (f) — a ribbon's ratio block is a denominator oracle; two grids with one label are two metrics; price a "site" by its consumer's own figure

- **What happened.** R-76 asked which duration DCMA-08 reads and how Fuse divides its duration
  fields — a divisor question, priced S. The `.aft` answered the basis in one read (`Baseline
  Duration > 44` over `Baseline Duration > 0`), but the POPULATION rule — does "> 0" read the
  whole-day field on the activity's own day? — has no detail grid that states it: a grid lists
  offenders, never the denominator. The ribbon's second block does: "7. Negative Float" **0.92** on
  the 24-hour Hard_File is 11 / **12** and only 12 (11 / 14 prints 0.79), "9. Invalid Forecast Dates"
  0.08 is 1 / 12, and the tile's own detail grid lists UID 267 alone where a same-labelled Quick-Add
  grid lists 267 / 302 / 385. Two activities with a 480-minute baseline on a 1,440-minute calendar
  had sat in every parity population since ADR-0280; the engine's DCMA-09 read 3 for Fuse's 1.
- **The lesson.** A 2-dp ratio beside a count is a denominator to within a handful of activities —
  and a handful is exactly the class a population rule moves. Read the ratio block of every ribbon
  when a population is in question, and derive the denominator's range before choosing a rule.
- **Two grids, one description.** "All activities with planned work in the past" appears twice in
  the 7/15 workbook: the DCMA tile's (filtered, [267]) and the Quick-Add metric's (unfiltered, [267,
  302, 385]). A reader that keys grids by label merges them into one population. Key by position
  and by the metric that owns the grid, and treat an equal label as a claim to test.
- **Price a "site" by its consumer's figure.** The row said "then `duration_days_axis`". Its only
  consumer is Float Ratio™, and the AlltheProjects ribbon — a workbook the repo already held —
  carries Fuse's Float Ratio™ for 17 projects. Recomputed from Fuse's OWN displayed fields, the
  formula is the mean of the WHOLE-DAY fields with N/A on any zero divisor (−10.9446 → −10.94 to the
  digit; N/A ⇔ a zero field on 9 of 9); the engine averages minutes and skips zeros (−11.85; a
  number for N/A on three files). Changing the divisor alone would have been a wrong number with a
  better-looking reason. Registered as R-78 instead of half-fixed.
- **Match the save by measurement, and print enough of the path to see which one matched.** The
  AlltheProjects "Hard_File_updated3" is the rev-5 save, the update2-vs-update3 report's is rev 2;
  both goldens share a basename, the first pass printed only the basename, and the wrong save
  surfaced as 12 wrong floats in the Total Float check — the save check must run before a single
  duration cell is scored, and its output must name the directory.
- **The surviving mutant names the unverified claim.** Seven cuts went red on the oracle; the
  eighth — compare raw minutes at the tile instead of the whole-day field — went red only on the
  synthetic pin, because no oracle activity sits in 44 < d < 44.5. That is not a weakness to paper
  over; it is the sentence "UNVERIFIED at the tie" written by the battery itself.
- **The oracle the row said did not exist was one folder up.** "Jacked Up Schedule 1.mpp 20's
  remaining 96 → 32 has no Fuse oracle" — the AlltheProjects grids display UID 20's Original 96 and
  Remaining 32, the second elapsed activity after 146 and the one that separates the two rules.

### 2026-09-20 (e) — an instrument that projects both sides with the same wrong ruler reads agreement by construction; the stored slack is the oracle no ruler touches; the axis is working minutes and only the PROJECTION of a mid-day instant is wrong (ADR-0517, R-73 closed; R-77 registered)

- **What happened.** R-73's remedy said "decide the stored instant's projection first". The plan's
  first candidate did the obvious thing under ADR-0322's wall→int rule: walk the remaining on the
  calendar's true segments from the Resume and project the FINISH contiguously. The census read 335
  more started finishes "exact". The same census read **1,247 fewer stored slacks exact** and 326
  fewer free slacks, and the Large Test File2 oracle floor dropped.
- **Why the instrument lied.** Its "exact" compared the engine's finish offset with
  `datetime_to_offset(stored finish)` — the SAME contiguous ruler on both sides. Two wrong projections
  of one instant agree with each other. The pristine "776 exact" was the artefact too; re-baselined
  with a segment-aware projection the pristine engine already had 1,050, and the honest ceiling of the
  unit was ~60 finishes, not 335. **The stored slack is a working-minute quantity that no projection
  touches** — it is the oracle that caught it, and the one to keep beside every date measure.
- **The mechanism, once seen.** The axis IS working minutes: `start + duration` counts them exactly,
  and every started activity whose actual start is a day boundary was already on the true
  working-minute finish. What is wrong is `datetime_to_offset`'s clamp on a mid-day instant (15:00 on
  a 08-12 / 13-17 day is 420 there, 360 worked) — and `offset_to_datetime`, its inverse, renders the
  same hour early. So the Resume is read SEGMENT-AWARE and the remaining added on the axis; a
  segment-aware read is only ever a FLOOR under `max()` against the link bounds, which is why
  ADR-0322's two-offsets trap (a successor placed before its predecessor's finish) cannot bite it.
- **A tie is a supported date.** 35 "dates not supported by logic" disclosures vanished: after-lunch
  Resumes that tie their finish-to-finish bound (the pair scheduled to finish together) had been read
  past the tie by the gap. A floor that binds by the width of a ruler's error is not a floor.
- **The dropped zero has two shapes and no single reading fits both.** All ten absent-remaining
  activities store `ActualDuration == Duration`; on two the Stop / Resume sit at the actual start, on
  two at the finish. "Read it as zero" fixes two and finishes two the morning they began. The rule
  reads only a STORED remaining, and the class keeps the record's plan — stated, not inferred.
- **The lesson.** Before trusting an agreement count, ask what BOTH sides were measured with; if the
  answer is the same instrument, the count measures the instrument. And a candidate that lifts every
  date while dropping the slacks is not "mostly right" — it is wrong about the one quantity that is
  independent, and that quantity is the verdict.

### 2026-09-20 (d) — a reader must never filter the value it judges; a writer that skips a cell says so in the cell reference; the divisor is the task's OWN calendar, not the crew it is scheduled on (ADR-0516, R-75 closed; R-76 registered)

R-75 asked which day Fuse divides its whole-day Total Float by, and the obvious candidate — the
calendar the engine actually schedules the work on (the crew's, or the task ∩ crew intersection of
ADR-0474 / ADR-0503) — was refuted by the reference's own grids on the first population read: UID 14's
16-hour crew would print −4 for the displayed −3, the intersection would print 3 for UID 94's 2, and a
task with no calendar of its own stays on the project day even when its crew works 24 hours. Fuse's
field divides by the TASK's own calendar, 1440 raw for an elapsed duration, else the project's — 771 of
771 displayed rows once each workbook was matched to the save it was made from.

* **A reader must never filter the value it judges.** The first grid reader kept only integer cells,
  dropped the one non-integer float in 771 rows (UID 146 at −13.333333333333334) and read "140 of 140"
  for the elapsed case — which would have shipped a ROUNDED elapsed field the reference visibly does
  not apply. The population pin (141, not 140) is what caught it; keep the value as the emitter wrote
  it and let the comparison decide.
* **A writer that skips a cell tells you so in the cell reference.** Fuse's xlsx omits `r` on
  consecutive cells and writes it only where it skipped a column — an empty ratio at a zero 'before',
  every date-sheet row. ADR-0515's document-order reader slid such rows one column left and dropped
  them as non-numeric: 70 Hard_File float rows and the (1, 14) divisor assertion were never exercised
  while the oracle was green. Place a cell at the column its reference names; a positional reader that
  "works" is one emitter quirk from a silent no-op.
* **Match a workbook to its SAVE by measurement, never by name.** Two `updated3` goldens exist (rev 2
  and rev 5); the 7/9 and 7/15 workbooks each reproduce exactly one (110 / 110 vs 104 / 110; 141 / 141
  vs 129 / 141). A single "updated3 → golden" map would have read six phantom misses as a rule defect.
* **Two figures with the same name are not the same metric.** `schedule_quality.negative_float`
  (every incomplete activity with a stored slack) reads 49 / 15 where the ribbon's DCMA-style tile reads
  40 / 11 (baselined only). The first draft asserted them equal; the honest pin is "unmoved by this
  change", with the population difference stated.
* **Measure the neighbouring field while the grid is open.** The same rows showed Fuse's DURATION
  fields on the task's own day too, with an elapsed asymmetry (original on the project day, remaining
  on 1440) — registered as R-76 with its two corpus crossings priced, not folded into R-75.


### 2026-09-20 (c) — the reference tool's own REPORT is the oracle for its rounding; a "measured" example can be an illustration; and a row the rule does not reproduce can be a divisor, not a rounding (ADR-0515, R-04 closed; R-75 registered)

R-04 was priced as a sweep: 330 `round()` sites outside `engine/metrics`, banker's rounding at every
displayed tie, to be moved toward `round_half_up` family by family. ADR-0514 had already amended the
row to "measured per figure, never assumed" — and that amendment is the whole unit. The reference tool
ships three Forensic Analysis Reports that print, per changed activity, a whole-day field before and
after, the change, and a 2-dp ratio; read against the goldens' exact values every one of those
figures is half-to-even (2,822 whole-day rows, 11 of 11 discriminating ratio ties), the change is the
difference of the ROUNDED fields, and the date change is truncated calendar days. The sweep would have
moved the tool away from the reference on the one figure class where a reference display exists.

Three things generalize.

**A "measured" example in a docstring is testimony until the population is found.** MF-08 rested on
"the one Fuse-measured place (logic density, 2.625 → 2.63)". ADR-0141's own text says no golden value
sits on an exact half; the parity pin is 2.79 / 2.81; and the reports store those metric values RAW
under Excel's General format, so there is no Fuse-displayed 2.63 anywhere in the intake. The example
was an illustration of the spreadsheet rule, and three later documents cited it as an observation.
When a rule's basis is one number, find the population that decides it or write UNVERIFIED beside it.

**A row the rule does not reproduce is a mechanism question before it is a rounding question.** Three
Hard_File floats read −3 / −1 / 2 where half-even on the project day says −9 / −3 / 5. Half-up does
not fix them; truncation does not fix them; the activity's OWN calendar day (1,440 / 1,440 / 930
minutes) reproduces all three exactly. That is R-75, registered with its oracle — the 24-hour ribbon's
High Float 0 that the engine currently reads as 2 — and with the case that refuses the obvious
mechanism (UID 146 has no task calendar and is still shown over 1,440). Decide the mechanism on the
corpus before touching the helper.

**A parser's silent skip is the census's silent lie.** The first oracle draft read the "after" value
as the last number in the row; a deleted activity's empty after cell let the 2-dp ratio slide into
its place, and the population read 1,510 rows instead of 1,436 while every rule still passed. The
population pin caught it, not the rule pin. Read the emitter's layout (a day sheet has a ratio column,
a date sheet does not) and read positionally; then pin the population, because a rule that passes on
the wrong population is the exact failure QC-1 names.

Two smaller ones. Ties at the tool's displayed precisions are not hypothetical — 292 stored floats and
74 durations in the goldens sit on one — so "no tie in the corpus" must be measured per figure, not
inherited from the last unit. And the model's integer-minute grid manufactures ties the file does not
have (`PT107H59M36S` is 13.4992 days, carried as 13.5): an oracle comparison must name that row rather
than widen a tolerance to swallow it.

### 2026-09-20 (b) — the reference's exports already held the oracle: read what the tool DISPLAYS before asking the operator for a run; a tie nobody occupies is decided on the 196 ties others occupy; an audit row's remedy can duplicate a fixture the repo already owns (ADR-0514, R-03 closed)

- **What happened.** R-03 said dcma14's two parity roundings were a banker's-rounding defect at an
  exact half day and prescribed a fixture plus an operator's Acumen run. The fixture for the negative
  side had existed since PR #576, was never run, and its ask had silently fallen off the operator list;
  the audit row that "found" the residual never looked. The corpus, censused with dcma14's own
  population, holds 772 exact half-day floats and none at the tie — and, unnoticed until now, nothing
  that separates rounding from truncation either.
- **What settled it.** Fuse prints a Total Float beside every activity of its detail grids. Thirteen
  Large Test File workbooks, 1,140 grids, 3,637 distinct activities: every displayed value is the stored
  slack rounded half-to-even, and the 196 half-day floats of the first snapshot split 118 odd-part UP /
  78 even-part DOWN — only Python's ``round`` reproduces all of them. The complete "6. High Float" /
  "7. Negative Float" sets are UID-exact against the engine on both snapshots. The row's remedy —
  ``round_half_up`` — would have introduced a parity defect on every future tie.
- **Lesson 1 — read the intake's DISPLAYED values before asking a human for a run.** A licensed-tool
  run is the most expensive oracle in the repo and the slowest (this one waited months). The exports
  the operator already delivered print per-activity fields; a rule visible on thousands of other
  activities decides a case the corpus never shows. The ask is the last resort, not the remedy's first
  line.
- **Lesson 2 — grep ``tests/fixtures`` before building a fixture.** The remedy's first sentence
  described a file that was already there. An audit row is written from the code it names; the
  fixtures and guards around that code are part of the artifact and must be read (QC-2).
- **Lesson 3 — say which pin has teeth on what.** The set oracle (814 / 35, 660 / 112) stays green
  under BOTH mutants because the population has no tie; only the display oracle and the synthetic pin
  go red at the tie. A battery result that reads "2 of 3 red" is fine when the ADR says why the third
  cannot be, and dishonest when it does not.
- **Trap paid for.** Fuse writes the grid's Id column as a STRING; the first extractor required a
  number and read 0 rows under every header — and printed it confidently as "0 rows". A reader that
  finds nothing must be suspected before the data is.
- **Unverified, said so.** The filter's reading at the exact tie is inferred from the field's rule and
  the set identity, never observed. The probe fixture (now carrying the 44-day side) is the direct
  confirmation, demoted to optional.
- **Twice is a mechanism, not bad luck.** The worktree full suite died unread at 57 % last unit and
  at 47 % this unit, both while the session sat idle between wakes; both times the container came
  back through a `SessionStart:resume` hook. A background process does not survive that gap. Stop
  starting one: CI's `test` jobs on the final head are the suite verdict, and a local run must be
  read within the turn that started it.

### 2026-09-20 — the trap a kickoff names can belong to the rule it rejected; a row's "floor" can be a constraint; six battery survivors were six missing wall-path pins (ADR-0513, R-72 closed)

R-72's candidate read "a floored started activity spans its REMAINING from the later of the floor
and Resume — UID 1489's 136-day swing is the trap". The rule held; the trap, the floor and the pins
each turned out to be something else.

- **Re-measure a named trap before designing around it.** ADR-0476's 136-day swing on UID 1489 was
  the FULL-duration re-span from a pinned start, not the pinned start: its stored Finish is Resume +
  remaining to the minute. The rejected variant was rebuilt (V3) and reproduced its 60 movers away;
  the remaining-based rule with the recorded start put 181 starts on their record and 1489 on its
  finish. Lesson: a trap is a measurement of one rule; it says nothing about another rule until it
  is re-measured under that rule.
- **Read the mechanism per case, not per class.** "The floor moved the start" was a LINK on 186 of
  the 192 and a CONSTRAINT on UID 4581 (a SNET after its actual start — MS Project resumes the work
  at the status date). One case, read to its links, changed the rule: constraints bind nothing once
  work has begun. And the whole-task logic start was the wrong bound for a PORTION: 1489's ten FF
  links from finished work bound its remaining 11 days, not its 229.
- **Decompose "away" by mechanism before rejecting a rule.** The wide `Resume + remaining` model's
  regressions were three unrelated things: the contiguous axis's hour on an after-lunch Resume
  (ADR-0322's designed, bounded cost — not to be "fixed" with a second ruler), an SS / SF need
  bounding a started predecessor's late START (a real finding, shipped alone-measured: 13 toward, 0
  away; UID 5535's 2027-07-02 for the stored 11-05 was the pristine engine's own error), and a
  completed activity's record. Rejecting the model wholesale would have hidden the second.
- **Write every pin on BOTH paths from the start.** Six battery survivors across two runs were all
  wall-path cuts no fast-path pin could reach — an FF need, a later Resume, a start-type need, a
  free-float anchor — and one first attempt (Resume > Stop) was an equivalent mutant under ADR-0309's
  older floor: the discriminating shape was Resume == Stop past the logic. Lesson: a fast-path pin
  proves nothing about the crew's legs; and a pin whose shape an older rule already covers cannot
  kill a cut of the newer one.
- **Derive from the calendar, verify against the file, never from the engine's answer.** Three hand
  derivations were wrong: an actual start before the project start (the axis clamps it), a weekday
  miscounted, and 1489's slack carrying the axis's hour. Each was re-derived from the file's own
  calendar and stated as such in the pin; the engine's figure was the check, not the source.
- **A count needs its mechanism.** The probe's "Resume > Stop on 1,119 of 1,159" looked like MS
  Project rescheduling nearly everything; it was the status date's night and weekend. And a
  space→underscore key skipped one of the 29 conversions (`Large Test File.mpp` and
  `Large_Test_File.mpp` collide) — the 43-file count caught it; key by PATH with a lossless encoding.
- **`pkill -f <pattern>` matches its own shell.** Use `[p]attern`; the first relaunch killed its own
  command chain and nothing after it ran.

**Addendum, after the PR's first CI read — a CPM change must run the counterfactual's consumers,
and a suite that was never read is a suite that never ran.** The push went out with
`tests/engine` + `tests/parity` + the new module green and the full suite "running in a worktree".
That worktree run died at 57 % (`test_airgap`, its log without a `PYTEST_EXIT` line) and nobody
read it; CI read the whole tree and found three `+12 wd` pins of the 188→187 counterfactual — in
`tests/web`, where `compute_change_effects` is consumed — that ADR-0513 had legitimately moved to +6
(UID 187 resumes its remaining three project days after the restored link instead of re-spanning
its 8-day plan). The figure was RIGHT and the pins were WRONG, which is the benign case; the lesson
is the method. (1) `grep -rl compute_change_effects tests/` before pushing a CPM change — the
engine's consumers are not where the engine's tests are, and the counterfactual re-solves the
network with the shipped rule. (2) A `PYTEST_EXIT` line that does not exist is a verdict that does
not exist — read the log's tail before calling a suite "running", and never let a push ride on a
run that has not been read. (3) The standing-down comment named the wrong first hypothesis (187's
float); the probe that refuted it (TF 240 on both engines, one line) was cheaper than the comment —
run the probe first, comment second. And a Law 2 note filed under R-04: the effect cell renders
3,120 min as "+6 wd" because `round()` is half-even at exactly 6.5 — the exact minutes ride on the
`ChangeEffect`, but nothing renders them above a day.

### 2026-09-18 (e) — a row's remedy can be half right: measure the class beside the row before adopting it; the probe's own arithmetic is a suspect; and a battery survivor found a hole in the pins on the third unit running (ADR-0512, R-70 closed)

R-70's remedy read "drop a recorded-complete successor's need; a started successor's remaining work
needs its own measurement first". The first half held on 40 of 40; the second half was the unit.

- **The class beside the row decided the rule.** "Drop a started successor" scored 138 of 222 on
  the population and lost to one witness — the logic-reestablished 188, stored at 187's RESUME. Four
  candidates were then measured (217 / 215 / 195 / 193); the winner separated from the runner-up by
  ONE binding link and from the losers by the 22 SS links that never bind. A rule chosen from the
  row's witness alone would have been the runner-up. Lesson: when a row says "measure first", the
  measurement is every candidate on the whole population, and the discriminating cases are often
  the links that do NOT bind.
- **Two "misses" were the probe, and one "beats" was the probe.** Sixty-minute and ten-minute
  free-slack misses, and the EVM1 case where the floored form "beat" the unfloored one, were my
  offset arithmetic (lunch hours, a golden whose calendar and stored times disagree), not MS
  Project's. The engine's own arithmetic on a shadow copy was the instrument that settled them.
  Lesson: a file-only probe chooses the rule; only the engine measures the rule.
- **Every miss was read case by case, and each was a different thing.** The five late-finish misses
  were ONE activity (five copies) whose stored LateFinish equals its EarlyFinish while its slack keeps
  −209,147 minutes — MS Project clamps the date, not the slack (R-71's clamp, 22 across the corpus).
  Had the five been counted and not read, the rule would have been "217 of 222, three-quarters of a
  percent short" instead of "222 of 222 on what it governs".
- **"Away" needs a class column.** 6,176 late finishes moved away from the stored value — all
  completed activities, whose stored late dates are their actuals and never were the engine's
  (18 coincidences before, 0 after). Without the split by progress class the census would have read
  as a regression. The instrument was changed to count what the rule can govern (ADR-0507's own
  decision, applied to the late dates), with the reason in the test.
- **A survivor, again.** M11 (the carried-late binding check reading the whole task) survived the
  battery's first run: the milestone-between-crews shape was pinned nowhere. Third unit in a row where
  the survivor was a missing pin, not a code hole — and the pin took a hand derivation on two
  calendars to write. Lesson (promoted from ADR-0510's): run the battery BEFORE declaring the pins
  complete, and treat each survivor as a pin to derive, not a mutant to explain away.
- **What R-70 exposed that it did not cause.** The logic-reestablished chain now reads +4 days where
  the file stores 0 (it read −8): the engine re-spans a floored started activity for its full duration.
  The old wrong sign agreed with the stored Critical flag by accident; the new wrong magnitude does
  not. Registered as R-72 with its census (7 of 192) rather than patched in passing — a fix of the
  span is ADR-0476's territory, where a variant once moved a task 136 days.
- **Kickoff shas go stale within an hour.** The kickoff named `839f955e` as PR #700's final head and
  the handoff `3a6b3c63`; the real final head was `f193522a`, one docs-only push later. Read the PR's
  commits, never the prose.

### 2026-09-18 (c) — attack the plan before the first edit: two of four assumptions fell, and a survivor is a missing pin as often as a code hole (ADR-0509 / ADR-0510)

The operator's directive arrived mid-session — *assume the plan is all wrong, double-check it and
prove it correct before making changes; make this a rule* — while R-67 sat between its research and
its first edit. It became QC-3, and R-67 was the first unit run under it.

- **What the attack found that the plan did not say.** The row said "carry a leveled successor's
  late-start need"; the census said the 24-hour snapshot's chain head is a milestone with NO
  successor — its late instant is its DEADLINE. A successor-gated mirror (ADR-0505's gating,
  mirrored by reflex) would have left the row's own witness (156's −4,320 vs −4,740) untouched and
  read green on the base snapshot. The row's one milestone was 155 milestones; the arithmetic below
  the row held; a second class (the block-end late-start form) surfaced. Two of four fell before a
  line changed. **The lesson: the plan's PREMISES are where the cost lives — its steps are cheap to
  execute correctly against a false one.**
- **Measure every candidate on the population, then choose.** Two rules were prototyped on shadow
  copies with the SAME patch script later applied to the working tree (no drift between what was
  measured and what shipped): identical late-date movement, one gains four exact slacks and loses
  none. A rule chosen by reasoning would have been the weaker one.
- **A survivor is a missing pin as often as a code hole — twice in one session.** QC-3's own pin
  battery: dropping "refute" from the binding sentence stayed green because a bullet's "refuted"
  matched the bare token (ADR-0393's lesson, paid for again on the rule that cites it — pin the
  PHRASE). R-67's battery: dropping the "binding need" check stayed green because no test exercised
  a NON-binding successor; the check protects a lagged non-binding link from blocking the carry and
  a non-binding crew successor from forcing a rendering-bound milestone to carry. Both times the
  code was right and the test set was incomplete; both times the fix was two pins and a full re-run.
- **Key an oracle by PATH, never by project name.** The stored late finishes were first looked up by
  `Schedule.name`; the five Hard_File snapshots share one name, so four rows silently compared
  against the base file's late finishes and went red for a reason that was not the engine's. A
  wrong-file oracle looks exactly like a regression.
- **Read the count, not the chain.** A `sed` rename that matched nothing (ruff had wrapped the line)
  left `grep -c` at 0, exit 1, and the `&&` chain stopped before the battery — the battery "ran" for
  zero rows. A re-run was cheap; an unread chain is not.
- **Say what moved and why.** "The integer offsets are untouched" was false as written: ten fast-path
  milestone minutes moved. Each traced to a wall-path successor retreating from a corrected instant
  — the CARRY moves no minute, the successors' retreat does. The sentence in the ADR is the precise
  one, because the dump was diffed field by field and the ten were named.
- **A stale kickoff steers a fresh session at finished work.** This session's prompt named R-52 and
  ADR-0497 as current; the committed handoff was eleven ADRs ahead. `git log origin/main` before
  trusting any sha — including the prompt's — is the rule that caught it.

### 2026-09-18 (d) — the oracle the row said did not exist was three files away; a scalar the file writes beside a record it also writes is the one to distrust; and the unit-level match is decided at the file's resolution, not the model's (ADR-0511, R-45 closed)

**"No per-task oracle in the export" was a claim about columns nobody had opened.** The Detailed Metric
Report has none; Fuse's field map and its Forensic Analysis Report — in the same folder — have the whole
mechanism: which MS Project field each ribbon figure is, and every per-activity value that changed
between the snapshots. Read every artefact the reference tool wrote before asking the operator for one.

**A ribbon's population is the workbook's, not the file's.** 121,800 was never a definition of BAC; it
was five monthly ribbons built around the previous snapshot's finish. The tell was arithmetic: four
figures fell by the same 11,600 / 160 h while the actuals stood still — the signature of not-started
activities leaving a window. Reconcile a reference figure to the population it was summed over before
pricing a rule for it.

**The scalar and the record disagree only in the tampered file, and the reference follows the record.**
UID 290 says 31 h in `ActualWork` and 22 h in its time-phased blocks; MS Project's BCWP and ACWP, and so
Fuse's EV and AC, are computed from the blocks. The engine had been reading the field a manipulator can
type; the reference reads the one the work leaves behind. That gap is now disclosed beside SPI — the
tool's whole purpose, found by chasing a parity residual.

**"Integer minutes keep the unit match" was measured on the wrong form and fell on the shipped one.** The
per-block rounding that happened to land on 64,105 was not the rule; the per-booking rounding-once the
importer shipped read 64,104.17 and printed 64,104. QC-3 says attack the assumption on the tree you will
ship, not on the probe that suggested it. The record went to seconds — the file's own resolution.

**A patch script that asserts each match and aborts on the first miss leaves the rest silently unapplied.**
Twice this session a later edit never happened because an earlier anchor had been reflowed by the
formatter. Assert per step and report per step; and never `.replace` without counting.

### 2026-09-18 (b) — a residual's range is the range the last census printed; a wall-clock census lies at a day boundary; and a rounding is chosen by measuring every candidate on the population, not by the one that reads right

R-65 arrived as "1–28 minutes short on ~100 bookings" with three suspects. The four checks the
kickoff demanded ran before a line changed, and each moved the row (QC-2).

**Count the class beside the one you were told about, again.** Fresh conversions of all 29
`.mpp` files: 239 split bookings, 173 differing from their window — and only 102 are the row's
class. The 70 others have windows SHORTER than the occupancy by minutes to days at seconds
resolution: completed records (ADR-0476) and ADR-0502's absorbed delays. A fix measured against
"the ~100 that differ" would have chased 70 bookings that were never the mechanism. The honest
count is 102 rows = 24 distinct bookings, because four saves of one schedule carry the same 19.

**A residual's range is the range the last census printed.** ADR-0501 wrote "1–28" because those
were the bookings it happened to list; the class runs to 62 (UID 5278, 69 gaps). Print the
distribution, not three witnesses.

**Name the mechanism at the resolution the file speaks.** All 3,742 split boundaries in the
corpus are multiples of six seconds — MS Project's tenths of a minute — and every gap read 0.0 to
0.9 minutes short, never long, because `hour * 60 + minute` drops both ends' seconds. The other
two suspects were refuted by reading (the share places a gap, it does not size it) and by
measurement (the block boundaries are the file's own instants — 217 of 239 windows begin and end
exactly on the pieces).

**Measure every candidate rounding on the population before choosing one.** Per-gap rounding
"reads right" and drifts up to half a minute per gap: six minutes on UID 5316's nineteen gaps.
Rounding the CUMULATIVE gap at every boundary puts 67 of 98 bookings within 30 s of the stored
finish from the stored start and every one within 72 (the start's own truncated seconds). The
first idea would have shipped a smaller residual with the same sign problem.

**A wall-clock census lies at a day boundary.** The first goldens diff reported 20 "away" movers
on the leveled golden and 2 on Large Test File: milestones whose finishes now land exactly at a
day's end render as the next morning's first instant, 16 wall-hours "later" and 0 working minutes
off. Counted in working minutes of the task's own calendar the leveled golden reads 96 toward /
4 away, and the 4 are one chain (5306) whose leg is now 0.4 minutes from MS Project's behind a
start that is a day late for its own reason.

**A probe that crashes behind a `sed` filter reports the pristine number.** The patched census
"showed nothing moved" because it still called a helper the patch had renamed; the traceback went
to stderr, the filter dropped it, and the TSV it compared was the copy it had never overwritten.
The direct probe of one witness (5,077 for 5,073) was what exposed it. Assert the run wrote its
artefact, never the exit of the pipeline around it.

**The one residual left is the model's, not the arithmetic's.** UID 5268: duration .8 up, gaps .5
up, whole .3 down — one minute long, exact before by the coincidence of two truncations. The
duration's seconds do not survive import (integer minutes are a Law of the model). Pinned by
name; the next reader knows it is deliberate.

**A full suite that dies with SIGBUS has measured nothing, and the first two mechanisms that fit
were both wrong.** Run 1 of the gate died at 83 % with `Fatal Python error: Bus error` at the
SQLite cache's WAL switch — a memory-mapped write. "Two processes shared the cache" was refuted by
the conftest (a per-test `SF_CACHE_DIR`); "pytest pruned the running session's basetemp" was
refuted by the listing (its directory survived; two finished ones were pruned). What is left is a
candidate, not a mechanism — the session's fixed disk allowance at the instant of an mmap write,
with three concurrent pytest sessions and 1.6 GB of scratch beside the suite — and it is written
down as UNVERIFIED. The operating rule that costs nothing: run the gate ALONE, free the scratch
first, and give any concurrent pytest its own `--basetemp`.

### 2026-09-18 — a getter that answers 0.0 for "none" may be computing, not reading; and "no metric reads it" is a census, not a sentence

R-62 arrived with two inherited numbers and one inherited absence. The numbers: "786 zeros in
memory on Large Test File2, 634 of them completed tasks". The absence: "census every metric that
reads a completed task's slack first (today none does)". All three were testimony, and this unit is
what happens when each is treated as such (QC-2).

**The provenance of a computed field is the reader's field map, not the getter.** ADR-0490's probe
read `Task.getTotalSlack()` and reported "0.0d, NULL for none". True — and the getter is a
*calculated* field: the MPP reader maps `START_SLACK` and `FINISH_SLACK` from the file and never a
total, and `MicrosoftSlackCalculator` derives the total at read time. Read cached-first, the total
slack's cache is null on all 17,402 rows. The file's statement about a finished activity is
therefore not "0.0" but "(0, 0)" — two stored zeros — and MS Project's documented rule (the smaller
of the two differences) reads 0 on them. That is a stronger oracle than the getter's answer, and it
is the one the ADR stands on. The generalisation is ADR-0506's, one hop further: *a number's
provenance can be a stored field the getter ignores* — and it can be TWO stored fields the getter
combines.

**Count the class you are told about, and the class next to it.** 786 − 634 = 152, not 62. The
gap was 90 completed milestones the earlier probe had excluded from "tasks". The census that found
it took one column (`milestone`) and one line of arithmetic; an ADR that repeated "634" would have
been wrong by a round number nobody would have questioned.

**"No metric reads it" is falsified by running the metrics, not by reading them.** The sandboxed
family snapshot (the importer patched in memory, 18 families × 15 goldens) found float erosion by
WBS moving on every golden with finished work. Reading the module would have found the same — the
loop is `non_summary(schedule)` — but reading is what produced "today none does" in the first
place. And what the metric was reading for finished work was not the file's zero (dropped) but the
engine's recomputed float, so two 24-hour snapshots showed four WBS groups RED on completed work
alone. The fix was not to let the zeros flow (measured: every group with a finished activity goes
amber — a fabricated warning) but to give the metric the population every sibling float metric
already had. A census that stops at "which metrics read the field" has not asked "and what do they
read there".

**A render diff lies until every per-process value is normalised.** The first two-tree render
diff reported 130 of 260 routes moving, with identical byte lengths on every one — the version
string, then the launch token, then the process id in `/api/whoami`, then live CPU telemetry in
`/api/system`. Each was found by diffing ONE page, not by reasoning about the count. The honest
figure was 12 of 250, three routes per golden, each with a mechanism.

**A wrapper that exits 0 around a pytest that exits 4 has measured nothing.** The first
full-suite launch died in thirteen seconds on an unknown config option (`-o cache_dir=`), and the
background task reported "completed (exit code 0)" because the subshell's `echo` was the last
command. The log's last line — `PYTEST_EXIT=4` — was the verdict; the notification was not.

### 2026-09-17 (d) — a row's first step can already be true: measure the artefact under a faked clock before pricing a converter change, and a survivor in the battery is a hole in the CODE as often as in the tests (ADR-0506, R-63 closed; R-68 registered)

- **The row's remedy was testimony, and its first step was already the case.** R-63 said "write the
  availability and cost-rate tables themselves". `javap` on the vendored jar showed `MSPDIWriter` already
  calls `writeAvailability` and `writeCostRateTables`, and the goldens already carried the tables beside
  the clock's scalars. The whole fix belonged to the importer and the engine. **Read the bytecode of the
  thing you are about to change before you change it.**
- **Fake the clock; don't reason about it.** `apt install faketime` + `LD_PRELOAD` moves the JVM's
  `LocalDateTime.now()`. Converting ONE save under three frozen clocks turned "the converter depends on
  the date" from an inherited claim into a diff: 07-09 reproduces the committed golden to the second;
  09-14 and 11-01 change exactly the scalar elements; every table, task, assignment and calendar
  byte-identical. The probe is committed (`tools/conversion_clock_probe.py`) so the next session can
  re-run the measurement instead of re-reading this sentence.
- **A number's provenance can be a stored field the getter ignores.** The `.mpp` stores MS Project's
  own current-row `MaxUnits` at save time (100 / 100 / 50 / 25 for updated3's four tabled resources);
  MPXJ's `getMaxUnits()` recomputes it from the table at the reader's clock and returns null outside
  every row, which the writer prints as the default 1. Neither the stored value nor the printed one is
  "the file's capacity" — the TABLE is.
- **A surviving mutant exposed dead code, not a missing test.** The first battery's start-bound cut on the
  "row containing the instant" check survived because the "latest row begun" fallback reconstructs the
  same answer on every contiguous table — two code paths, one outcome. The check was deleted and the
  rule reduced to one sentence; the re-aimed cut on the surviving comparison went red by name. **When a
  mutant survives, ask first whether the code it cut could ever change an outcome.**
- **A cut can be malformed and print no verdict.** M08's replacement string omitted the leading
  indentation, left an `IndentationError` in the shadow copy and returned pytest's usage exit (4) with
  no `[mutcheck]` line. A battery row without a verdict is not a red or a green; it is a broken
  instrument. Read the stderr of every non-red row.
- **Write the corpus figure AFTER the census, never before.** A docstring drafted before the census said
  the FX saves' single rows "contain every loaded day of their resources"; the census counted 113 / 179
  / 113 loaded days outside them. The sentence was corrected with the measured figures and the gap
  registered as R-68 rather than asserted away.
- **A shell variable set inside a backgrounded list is not set in the foreground.** `SCR=… && (…) &`
  left `$SCR` empty for the next command; `bandit … > /bandit.log` failed on the redirect and reported
  exit 1 with no log — a false red that cost a re-run. Set the variable on its own line.

### 2026-09-17 (c) — a register row can be RIGHT about the arithmetic and WRONG about the mechanism twice over: the "external link" was a resource placeholder, and the head was nine links higher (ADR-0505, R-64 and R-66 closed)

- **Read the activity's own XML before pricing the rule — again.** R-64 said milestone 387 hangs on
  `PredecessorUID` −65535. One dump of 387's element showed its only link is UID 386; a census of every
  `PredecessorLink` in the 44 corpus files (33,588 links) found no external link anywhere. −65535 is the
  `ResourceUID` of MS Project's unassigned-work placeholder on the milestone's own ASSIGNMENT — a number
  ADR-0278 had already named in July. The row read an assignment as a link, and three documents (an ADR,
  an oracle's comments, the kickoff) repeated it. **A number that appears in the file is not evidence of
  the mechanism it is attached to; the element it sits in is.**
- **Walk the engine's own network to the first disagreement; never trust the row's head.** The chain
  400 → 404 was a day early as the row said, but so were 384, 386, 385, 148, 184, 187, 188 and 189 above
  387 — the first activity to disagree with MS Project was milestone 181, nine links above 387 and
  fifteen above 404.
  Printing engine-vs-stored for every predecessor upstream (the "print the plan, sorted" lesson applied
  to a chain) found it in one pass; the row's "milestone 387" would have had a session patching the
  wrong node.
- **A lost wall instant is a class, not a file.** The project axis cannot tell Friday 17:00 from Monday
  08:00; a project-axis milestone driven by a crew that finished at 08:00 handed its crew successor the
  17:00 rendering. Censused on the engine's own plans: 230 such milestones over the corpus, 111 rendered
  off their stored instant, 22 crew successors started wrong — and R-66 (381 → 396 → 398, filed as
  "snapshot-specific, upstream of leveling") was the same class. **Two rows, one mechanism: close both,
  and say so in both.**
- **A test that cannot fail on the pristine tree is a control, and must say so or be rebuilt.** The
  free-float pin was written on a CREW task, whose slack axis is the project calendar — on which the two
  instants are one minute, so it was green before the fix. Rebuilt on a TASK calendar (the axis is the
  crew's) it went red by name. The two gating cases (`dur == 0`, `finish == start`) are controls by
  construction and are labelled as such: they exist for the mutants that drop the conditions.
- **Never edit an instrument a measurement is using — paid for in cash this session.** The mutation
  battery was launched in the background and the oracle re-pinned in the same round; the battery's
  control went red and its rows carried two generations of parametrize ids. The whole run was
  discarded and re-run after every test edit was final. Sequence the edits BEFORE the battery, or run
  the battery on a snapshot of the tests too.
- **A guard that provably cannot change an outcome is dead code — delete it, and say why in the
  docstring.** The projection guard (`_wall_to_offset(carried) == es`) holds for every candidate by
  construction; the stored-start FLOOR candidate needs a task without predecessors while the carry
  needs one with. Both were removed before shipping; the docstring records the invariant that makes
  the guard unnecessary.
- **Name every "away" mover's mechanism before the ADR.** 41 finishes moved away from the stored
  instant across the corpus: 7 are two milestones now sitting ON their predecessor's finish instead of
  the lunch hour after it (the contiguous projection's documented drift), 34 are one chain below an
  activity MS Project starts out of sequence (ADR-0391's floor keeps the logic start, by design). A
  toward/away count without the mechanisms would have read as a regression.
- **A milestone sits at the driving instant, unsnapped — from the corpus, not from belief.** updated2's
  387 at 23:00 on the Standard calendar, updated3's at 22:24, the 24-hour snapshot's 156 on a Sunday:
  the rule was written from stored instants no snap or rounding would produce.

### 2026-09-17 (b) — a disclosure predicate that reads one field cannot see a rule that reads another, and a rig built on the engine's own maps still owes the population filter, every time (ADR-0504, R-59 closed)

- **An over-claimed LIMITATION is as false as an over-claimed rule.** The Working-calendar panel
  said, for seven weeks after ADR-0322 / ADR-0474 / ADR-0503, that the base CPM "models the single
  project calendar … a single-calendar approximation". Nothing about that sentence was true any
  more, and an expert reading it would have discounted every date on the page for nothing. R-59
  was filed as "incomplete"; the first measurement was that it was wrong. **The lesson: a
  disclosure is a claim about the engine and is re-verified when the engine changes, the way a
  parity pin is** — ADR-0474 changed the engine and left the page describing the engine before it.
- **A predicate that reads a task's `calendar_uid` cannot name a calendar that reaches the plan
  through the assignment's resource.** `off_project_calendars` was correct about the question it
  answers and structurally blind to the one the row asks. The fix was not a wider predicate but a
  listing read off the engine's own execution plans — and the tempting middle path, listing
  `booking_calendar` over every assignment, OVER-CLAIMS against the plan (`24 Hours` on nine
  bookings no leg runs on; a crew on an elapsed task). **Read the plans, not the inputs to the
  plans**: only the plan builder knows which bookings it dropped.
- **The rig was refuted three times before the engine was, and all three were the same defect:
  an unstated population filter.** (1) The XML derivation counted crews whose calendars the
  importer does not register (their pattern equals the project's) — the registry is a PREMISE
  and the test now asserts it; (2) it excluded the elapsed task before the booking loop and then
  asserted the crew had booked it; (3) the shape map covers EVERY task and the derivation met a
  SUMMARY task with a material leg (UID 5334). ADR-0491's "the rig can be wrong before the engine
  is" and ADR-0503's "twice" are now "three times, and it is always the population". **Write the
  population of a derivation as its first line, and assert it.**
- **Probe the pristine tree before writing what the red run "would show".** The web module's
  docstring first said the pristine panel "still carries the single-calendar sentence"; probed,
  the pristine panel is SILENT on the crewed schedule the test uses (no notice at all) and carries
  the sentence only on the task-calendar variant. A docstring's red-first claim is testimony until
  it is observed, and the cost of observing it was one script.
- **The seam is a decision, not a reflex.** "Never touch `engine/` for a UI change" protects
  calculations; the listing changes none (the API payload is byte-identical on three goldens) and
  the alternative — `web/` importing a private engine name for the first time in the repo — is the
  worse engineering. The ADR argues it and names the operator's right to overrule; the move is
  trivial either way. Write the tension down rather than pick silently.
- **The version bump and the handoff's version pin ride ONE push.** The stop hook pressed for
  a push while the docs waited on the suite's figures; the code commit carried the bump to
  1.0.270 and not the rotated handoff, so `test_state_docs.py::test_handoff_top_section_pins_
  the_current_pyproject_version` went red on that tree — locally in the worktree run, and on
  CI for the first push, a wasted cycle. The drift guard is part of the SUITE: every pushed
  commit's tree must satisfy it, not only the final head. Hold the push until the handoff's
  top section carries the new version, or write that section BEFORE the bump (the figures
  can follow in the docs-only commit; the pin cannot).

### 2026-09-17 — a row's WITNESS is testimony too: read the activity's own XML before pricing the rule it is said to prove (ADR-0503, R-58 closed)

- R-58 named Hard_File UID 14 "on `Standard+Sat.` with the 16-hour crew". UID 14 is on `24 Hours`
  in every snapshot — the one intersection the engine already modelled exactly, which is why the
  kickoff itself warned it "already spans its stored dates". The task on `Standard+Sat.` is UID
  94, an activity nobody had looked at. **The lesson: a register row's named activity is a claim
  about the file, and the census that finds the real witness costs one XML dump.** R-61's row was
  right about the arithmetic and wrong about the mechanism; R-58's was right about the mechanism
  and wrong about the activity. Both cost nothing to check and both had been repeated verbatim
  through four ADRs and three kickoffs.
- **A five-value oracle is worth more than a finish.** UID 94's stored Start, Finish, LateStart,
  LateFinish and TotalSlack on `updated` are five independent readings of the same rule, and the
  late finish was the decisive one: the task calendar alone put it on a Saturday the crew never
  works. A rule that only had the 16:30 → 17:00 finish to show would have been thirty minutes of
  evidence; the Friday-not-Saturday late finish is the weekday intersection observed.
- **The rig was wrong twice before the engine was, and the first run said so.** "150 minutes" was
  the start-slack gap, not the finish-slack gap (120); "301 non-24-hour tasks" was 294 plus UID
  14's seven. Both expectations were hand-computed from a mental model of the numbers; both were
  recomputed from the rig's own values and pinned as computations. ADR-0491's "the rig can be
  wrong before the engine is" is not a one-off.
- **A survivor that is not dead code is a missing pin, and the case it names is the finding.**
  M06b — the identity shortcut for a task calendar that *contains* the crew's — survived the first
  battery. It is not inert (a Monday–Saturday task calendar over an ordinary Monday–Friday crew
  fires it) and its effect is real (the leg is the crew's real calendar object, the thing R-59's
  disclosure will name), but nothing pinned it. The pin that killed it is also the only test of
  that ordinary case.
- **An instrument's own name-collision is the corpus lesson wearing new clothes.** ADR-0501 warned
  that `Large Test File.mpp` ≠ `Large_Test_File.mpp`; the first conversion loop sanitised both to
  one name and silently skipped the second. Counting artefacts (28 for 29 inputs) caught it —
  ADR-0498's "assert the artefact exists, never the exit code" — and the census was re-run on all
  29. Every sweep's population is part of its claim.
- **Name the residual with its mechanism, not its symptom.** UID 94's 150-minute float gap on the
  base snapshot is not "R-58 partly done"; it is milestone 147's Saturday late start on the elapsed
  axis, inherited through 157, and ADR-0474's backward arithmetic reproduces the stored value the
  moment it is fed the Saturday. That is a row of its own (R-67) with a first step, not a footnote.

### 2026-09-16 (c) — a residual must name the POPULATION it was measured against, or it will be read as a statement about the world (ADR-0501, R-61 settled)

- ADR-0500 closed R-61 on the **15 goldens** and wrote its residual as *"only a production IMS can
  settle it"*. The operator answered in one line — *use the .mpp files in the repo* — and the repo
  turned out to carry **29** of them, including whole families no golden was made from. The
  residual was true of the goldens and false of the world, and nothing in its wording said which.
  **The lesson: write the population into the residual.** "No oracle in the 15 goldens can settle
  this" would have been correct and would have pointed straight at the other fourteen files.
- **The wider census upheld the rule anyway** — 369 of 483 candidate legs byte-identical, the rest
  differing by 1–28 minutes — so the close was right and the reasoning under it was not. Those are
  different things and both get recorded.
- **A completed task cannot adjudicate a scheduling rule.** ADR-0500's refutation witness (UID
  5231) is recorded-complete, so its stored Finish IS its ActualFinish: a record of what happened,
  not the scheduler's output. ADR-0476 established exactly this and the ADR that cited it still
  picked the wrong witness. *Before a task is used as an oracle for a RULE, ask whether its date
  is a schedule or a measurement.*
- **And that witness hid a second error:** ADR-0500 said the engine's leg "gets it right" there.
  The leg alone is **eighty days late**; only ADR-0476's pin makes the solve exact. A claim about
  a leg was validated against a number the leg never produced.
- **Four cuts of one census, each correcting the last, and the corrections were the finding.**
  Masking is whichever leg finishes LAST (computed, never counted). Pairing a leg to its booking
  by CALENDAR IDENTITY silently reported "no window" for all 483 — a leg on a task calendar
  matches no resource's calendar object; pairing by index with `assert len(pairs) == len(legs)`
  lets the instrument detect its own failure instead of under-reporting. And comparing a GAPLESS
  leg against a window that spans the gaps hands every split booking to the window by
  construction — the same apples-to-oranges error caught earlier in the same unit and
  reintroduced. *An instrument that cannot detect its own failure will report a confident zero.*
- **A survivor is only a survivor once the cut is proved to be a mutation.** N3 inserted a stub
  BEFORE the real definition, so the real one won the name: a non-mutation logged as a survivor
  would have been a lie. Re-cut so the stub wins, it survived for real — which is how the actual
  mechanism (`date_driven` places UID 5263, not the leg, not ADR-0391's floor) was found. *The
  refuted explanation was refuted before it was written down.*
- **A leg-alone probe is not the engine.** 18 tasks matched neither candidate rule; the shipped
  solve was within a day on 17. Judge the product by the product.


### 2026-09-16 (b) — a register row can be RIGHT about the arithmetic and WRONG about the mechanism: measure which leg PLACES the finish before fixing the leg that looks wrong (ADR-0500, R-61)

- R-61 said a FIXED_DURATION leg on an off-pattern crew spans the duration in crew minutes "where
  MS Project keeps the task's window", named `Hard_File_updated3` UID 210, and said the defect was
  masked by ADR-0476's completed-window pin and ADR-0487's material leg. Every number in that
  sentence checks out — 1,920 crew minutes against a 7,740-minute recorded window — and the
  conclusion is still wrong.
- **The census the row itself asked for was the whole answer, and nobody had run it.** Across all
  15 goldens the population of FIXED_DURATION × off-pattern-crew is **five rows = one task in five
  snapshots of one file**. A row whose population is one witness, and whose witness is completed
  AND carries a material leg AND carries a project-calendar co-booking, has no oracle at all. *Run
  the census before pricing the fix: a row is only as real as its population.*
- **Neither named mask was the mask.** Cutting ADR-0476's pin reads 210 **+1,260 min LATE**, not
  four days early; cutting ADR-0487's material leg moves it **not at all** (though the same cut
  moves the file's project finish 12-12 → 12-06, so it plainly has teeth). The finish-placing leg
  is a `Standard`-calendar WORK leg nobody had looked at. *A leg that computes wrong is not a
  defect until it is the leg that PLACES the finish — print the plan, sorted, with each leg's
  finish, before believing a diagnosis about any one of them.*
- **The proposed fix fires and changes nothing.** Implemented exactly as written it moves the leg's
  ratio 1.0000 → 4.0312 and its finish four days later, and every figure on all 15 goldens stays
  byte-identical. *Proving a patch inert requires proving it FIRED — an unchanged corpus is
  otherwise indistinguishable from a patch that never ran.*
- **Generalized, the hypothesis is refuted 315-to-0.** MS Project has no separate scheduler for
  FIXED_DURATION, so "the window is the rule" is a claim about every ratio-1.0 WORK leg. Applied
  there it moves 315 activities away from their files' own stored finishes and none toward, because
  a split booking's window spans the leveling gaps ADR-0491 honours separately. *When a row states
  a rule about a vendor, test it at the scale the vendor works at, not at the scale of the one
  task that suggested it.*
- **The battery caught this unit's own hole.** The first census re-implemented the plan builder's
  three leg-calendar lines inside the test, and it was **green under the mutant that breaks exactly
  that resolution** — it was measuring the re-implementation. *A parallel implementation in a test
  is an oracle for itself; route the census through the engine's own entry point, and let a mutant
  prove it.*
- **The deliverable of a refuted row is a pinned measurement, not a shrug.** 10 pins ship (the
  population, the witness, the corrected premise, five stored-finish oracles, the refutation
  witness, one tripwire), with the residual named: only a production IMS with such a task and NO
  project-calendar co-booking can settle it, and a sixth row in the census test is the signal.


### 2026-09-15 (f) — (ADR-0498) an error message is a statement by the INSTRUMENT, not about the file: one control run refuted eight days of a filed defect

- **What happened.** The audit register carried R-52 since 2026-09-07: the exported `.pptx` "does not load in
  LibreOffice 7 headless — source file could not be loaded", with a repair step naming three missing OOXML parts.
  The unit began by reproducing it rather than by editing the writer, and the refusal reproduced exactly.
- **What was tried.** Before diagnosing our package, the same install was handed a deck **PowerPoint wrote** (a
  committed, non-CUI intake file) and a Microsoft-authored `.xlsx`. It refused both with the identical sentence.
  `dpkg -l` finished it: `libreoffice-core` + `libreoffice-common` and **no `libreoffice-impress`** — an install with
  no import filter for presentations. With the filter added, both decks load and render every shape.
- **What worked.** The gate that now pins this loads a PowerPoint-authored **control** deck before it will judge
  ours, and SKIPS — naming the reason — when the instrument is unusable. Only "the control loaded and ours did not"
  is a failure. CI installs the filter and treats a skip as a failure, so the gate cannot go quietly decorative.
- **What did not work.** `soffice` **exits 0 when it refuses a file**; a gate reading the exit code would have
  called every refusal a pass. And the first local proof of the CI fragment exited 0 on a collection error because
  the subshell lacked `-e` — GitHub's shell is `bash -e {0}`. The harness was wrong before the step was.
- **Also paid for.** A mutant that does not change the thing under test proves nothing: emptying the CUI marking
  took three cuts (one call site of two; then the top strip while the bottom still carried the text). Both earlier
  runs were recorded as **non-mutations**, never as survivors.
- **The lesson.** When a tool refuses an artifact, the first executable step is not "what is wrong with the
  artifact" but "does this tool accept a known-good one?" — a control the reference implementation authored, run
  through the same command, in the same environment, before any diagnosis is written down. A register's repair step
  is a hypothesis about the mechanism; run it only after the mechanism is measured, and if it survives, ship it for
  what it is (here: the removal of a variable, PowerPoint being unreachable) and say so in every place it appears.


### 2026-09-15 (e) — (ADR-0497) a model's diagnosis of its own error is testimony: one probe on the real IMS refuted "the focus finish was the network finish", and the real defect was two dates on two axes in one shape with no label

- **What happened.** Asked for the driving path to UID 152 across 32 versions, the model tabled a "driving-path finish"
  656 days past the Finish MS Project shows for one file, then wrote a confident memo blaming a routine that "populated
  the focus finish with the network CPM finish — byte-for-byte identical in all 32 versions" and prescribing a
  re-anchored backward pass. The operator asked for the root cause, pass-and-fail tests, a sandboxed fix, and proof the
  tool's numbers match SSI / Fuse / MS Project.
- **What was tried.** The memo was read as testimony (QC-2) and the claim measured on the one save of the operator's own
  IMS in the repo: the builder read the focus's OWN early finish (two years from the network finish), SSI's export
  matched the tool's stored dates on 76 of 76 members — refuted. The census that followed found the real class: the
  engine's logic-only early finish disagrees with the file's stored Finish on 50 of 1,723 activities (up to 106 days),
  and the series printed that logic-only date beside drivers measured on the stored axis, unlabelled, next to a
  network-finish series of the same shape. The first threshold rule for "do they disagree" used a wall-clock window and
  called a Friday-17:00 / Monday-08:00 milestone a day apart; the same-instant test was red-first on it.
- **What worked.** Red-first by name (8 of 10), the fix on the stored Finish with the disagreement measured on the
  CPM's own ruler, two SSI oracles on the real IMS in `-m parity`, a 7 / 7 mutation battery (the memo's allegation as a
  mutant → both oracles red), and `-m parity` 118 / 0 as the executable answer to "prove the numbers match".
- **The lessons.** (1) A model explaining its own mistake will produce a mechanism that fits its story, not the code —
  measure before adopting it, and build the alleged defect as a mutant so the test that would have caught it exists.
  (2) Two per-version date series in one prompt must differ in shape and say whose date they carry. (3) Drivers and the
  finish beside them must sit on one axis; the census says how often the other axis bites. (4) "Do two instants
  disagree" is a question for the project working-minute axis, never a wall-clock window. (5) The answer to "prove
  parity" is the gate's own count and its stated scope — not prose. (6) Rebuild the wheel after the LAST edit.

### 2026-09-15 (d) — a verdict quoted on the page is evidence: a server cannot call an unrecognised credential "expired", so one line settled the key path and the key's state; and "replaced" for an identical paste is a false statement of change (ADR-0496, OR-19)

- **What happened.** The v1.0.262 screenshot carried the gateway's own reason — *Expired Key, expiry 2026-09-12
  20:36:47 UTC, current time 2026-09-15 17:05:33 UTC* — under a receipt that read "replaced — 25 characters", and
  the operator asked for the tool to be fixed. Three days of OR-16 / OR-17 work had been spent making the page
  say exactly this; the page said it, and the reader still went to the tool.
- **What was tried.** The competing hypothesis (a stale in-memory key after a Save) was read out of the code and
  then refuted on the wire with a re-paste in ONE process — ADR-0493's wire test had only ever driven a fresh
  process. Then the two things on the page that pointed the wrong way were fixed: the receipt now compares the
  posted credential with the held one and calls an identical paste a re-paste (a warning), and the banner leads
  with the expiry date and the one remedy when the server names an expiry.
- **The lessons.** (1) Read the quoted reason as evidence before re-testing the tool: a server's *expired* implies
  *recognised*, which proves the transport, the store and the field in one line. (2) A receipt that says
  "replaced" without comparing to the held value asserts a change that may not exist — compare, and say
  "identical" when it is. (3) A diagnostic that quotes a verdict and then offers the generic guess reads as
  uncertainty; when the server has spoken, lead with its words and the remedy. (4) A wire test proves the path it
  drives — persistence across a launch is not the in-process re-paste; name the path in the test's name.
- **Held.** No code can renew a key; nothing pretends to. The proxy-family claims (key shape, message wording)
  are from memory and unverified; nothing is built on them.

### 2026-09-15 (c) — a register's step can name a column that is EMPTY: the discriminating number was a COUNT the workbook carries, and membership is settled by the count before any ratio is compared (ADR-0495, R-47)

- **What happened.** R-47's step read "diff the per-activity ratios against the Detailed Metric Report's SPI(t)
  column by UID". Both Detailed reports hold nothing in that column on any activity row — only the total and a
  Record Count (717 / 726). The engine's own sum of ratios over Fuse's count reproduced 8.22 / 8.14 to the
  fourth decimal before a single ratio was compared: the residual was one and three missing 0-term members,
  every one a started activity with no `<Baseline>` element, which the engine's ADR-0176 population gate
  skipped and Fuse admits (its `Completed (w/o Baseline Duration)` = 2 names two of them).
- **What was tried.** The scratch std-lib xlsx reader crashed twice on the vendor's SpreadsheetGear output —
  cells without `r=`, then rows without `r=`; the repo's oracle helper already carries both counters. Three
  candidate population rules were priced by COUNT against the Record Count (717 / 724 / 807) — only one fits.
- **What the corpus cannot settle.** File2's total at 2 dp is the same whether its two completed-unbaselined
  members score 0 or ≈1 (two of 726 move the third decimal). The ADR pins the formula's own blank-as-0 reading,
  says exactly that, and registers the discriminating measurement (a Fuse run on a small file with a
  completed, never-baselined activity) as the operator's — it does not build on the assumption.
- **The lessons.** (1) When the register names a per-row column, check the column is POPULATED before
  building the join; a report's aggregate rows (total, Record Count) can be the whole oracle. (2) Pin the
  POPULATION from the reference tool's own count, not only the 2-dp figure — a figure can match by accident of
  rounding, a count to the activity cannot. (3) A figure an ADR repeats is testimony until a test reads the
  cell — 8.24 / 8.22 had none. (4) A branch another live session is stewarding can move under you: `git fetch
  origin` before every base decision (the docs follow-up landed on #678 an hour into this session).

### 2026-09-15 (b) — a surface promised from memory is a claim: read the stylesheet before saying "it prints"; anchor placement pins on the exact tag; a new public name in an extracted module owes the contract its re-export (ADR-0494, OR-18)

- **What happened.** The operator asked for the version at the top of the launch page and agreed to the same
  chip in the header. The chat reply said the header chip "prints and exports" — base.css hides the header in
  print, so it does not. The placement pin first anchored on `id=sfBoot`, a substring that occurs earlier in the
  head, and read the line as misplaced. The new `chrome.tool_version` fired the monolith-split contract because
  `web.app` did not re-export it.
- **The lessons.** A promise about a rendered surface is a claim under QC-1 — grep the CSS (print rules included)
  before making it. A placement pin anchors on the exact tag, never a substring. Every new public name in an
  extracted view module needs its `X as X` line in `web.app` BEFORE the suite runs, or the contract is the
  first red. And the brand subtitle is hidden in three of four themes — a chip's host is chosen by measuring
  all four, not by reading one.

### 2026-09-15 — the words on a screenshot pin the build when the page carries no version; "the tool's path is verified" means nothing until the REAL transport meets a socket; and a battery's green can be the environment's, not the code's (ADR-0493, OR-17)

- **What happened.** The operator's 401 came back three days after OR-16 shipped its diagnostics. The
  kickoff said "establish the version from the banner" — the page has no version anywhere (only static
  asset URLs carry `?v=`). The screenshot's own strings settled it in one `git show` per release commit:
  the placeholder and banner wording exist only at v1.0.255 / 0.256. Everything ADR-0488 shipped had never
  been installed. **The lesson:** when a diagnostic must be read off a screenshot, the page has to state
  its build; and before diagnosing "a regression", diff the photographed strings against the release
  commits — wording is a version fingerprint.
- **The first hypothesis was refuted by a fake, not by reading.** The DPAPI branch is `pragma: no cover`
  and every store test injects a lambda; the ctypes marshaling had never run under a test. A fake
  `crypt32` that reads the input blob through the real pointer (with a `gc.collect()` inside the read)
  proved the buffer lifetime, the length, the flags and the free — and six mutants prove the fake can
  tell. The Win32 call itself is measured where the repo runs on Windows (installer-smoke), with a
  tamper leg so the step can fail. Reading the two functions and concluding "looks right" was the
  temptation; QC-1 says run it.
- **"The key path is verified" (ADR-0488) had never put the real transport on a socket.** Every prior
  pin injected an opener. A loopback fake of the gateway behind the REAL `_urllib_gateway_opener` —
  the approved host rewritten to loopback inside a shim, the allowlist pinned to still refuse loopback
  at construction — is what proves the header, the persisted key and the fresh-launch chain. An
  injected opener verifies the caller; only a socket verifies the transport.
- **A masked field cannot show where a paste landed; a receipt can.** Two masked fields one above the
  other on the installed build, blank-keeps on both: a fresh key in the wrong one is invisible. The fix
  is not a smarter field, it is the page saying, once, what the save did with each credential — and
  refusing to move a secret between fields silently.
- **A green in a battery can be the ENVIRONMENT's.** The proxy-consulting mutant survived because the
  build container's `NO_PROXY` excludes 127.0.0.1 — the test read its environment, not the code. Delete
  the exclusion in the test (the corporate-laptop shape the opener exists for) and it reads red. And a
  by-name matcher that ignores parametrized ids reports "red (other)" for a test that failed exactly by
  name: read every non-by-name verdict as a finding about the instrument first.
- **A kickoff can point at a document that is not on the tree.** "Full entry: OR-17 in
  OPERATOR-REQUESTS.md" was true of an unmerged draft PR (#676), not of `main`; the branch had to be
  merged in before the entry existed here. Grep for the entry before trusting the pointer.

### 2026-09-15 — a register's "first executable step" is a hypothesis about the mechanism: check whether the file already records the answer before re-deriving it (ADR-0492); and a mutant below a guard is equivalent, not a survivor

- **What happened.** R-46's row said "prorate the straddling activity on its crew's calendar". Summing
  the goldens' own Type-5 baseline-cost blocks — written by ADR-0491's converter, read by nothing —
  reproduced Fuse's 16,000 / 64,240 / 110,440 to the unit BEFORE any code changed: the file records
  MS Project's BCWS distribution, and the tool had been re-deriving a shape MS Project had already
  written down. The crew-calendar re-derivation would have matched UID 187 (72 of 120 crew-hours)
  and missed every contour the file records. The unit became "read the series" (ADR-0487's line,
  extended from spans and splits to planned value), and one task moved in the whole corpus.
- **The lesson.** Before modelling a reference tool's behaviour, check whether the file carries that
  behaviour's OUTPUT (the metric-parity skill's own line: "check whether it wrote it down"). The
  register's step was priced before ADR-0491 made the series available and nobody re-priced the row.
  Re-price every open row against what the LAST unit made available, before taking its step.
- **110,440 was testimony.** ADR-0473's "exact on updated3" was pinned by no test; the ribbon that
  carries it (`Hard_File_update2 vs update3_Fuse - Excel`) had never been opened. One loop over the
  intake workbooks' sheet XML for the figure itself found it. Grep for the NUMBER before trusting a
  number's provenance.
- **A number written mid-session is not a measurement.** "18 / 18 mutants red by name" went into the
  audit row while the battery was still running. It held — but only because the row was re-read
  against the log before the docs were closed. Write the row after the log, or write "recorded in the
  follow-up"; never before.
- **A mutant below a guard is equivalent, not a survivor.** "A missing cost reads as zero" came back
  GREEN because the guard two lines above refuses a missing cost first — the mutated line never ran.
  Read the survivor's position in the control flow before calling it a test gap; re-cut it AT the
  guard (red on exactly the strictness test). Boundary mutants (`<=` vs `<` at the status date) were
  equivalent by arithmetic and are named in the ADR instead of counted.
- **A mutant that fails broadly can still be a finding about the CONTRACT, not the fixture.** Reading
  the baseline-WORK series as cost failed twenty tests because ISO durations fail `parse_float` loud —
  the importer's rule for every numeric field. The breadth said "this crashes the import", which is
  the behaviour the module promises; read the failure's mechanism before discounting a wide red.

### 2026-09-14 — "honour what the file records" is not a rule until the corpus says WHOSE fact it is: a gap one booking records and another works through belongs to the booking, not the task (ADR-0491); and a golden's save is proven by section diff, not by testimony

- **What happened.** R-60 (leveling splits) was built as specified — the converter writes the
  timephased data, the importer reads a WORK booking's zero-work blocks as its pieces, the engine
  honours the gaps — and the first corpus census read updated3's UID 403 exact, every Hard_File
  snapshot's finish exact, and **24 activities on Large_Test_File2 three weeks LATE**. The chain
  head was UID 5308: a fixed-duration task of 228 h with eight bookings, one of which records a
  three-week zero window the other seven work straight through; MS Project's Duration already
  spanned it. UID 5265 — one booking, daily gaps excluded from its duration — landed exact under
  the same rule. The discriminator is not the booking's data but the TASK's: a gap nobody works
  is the task's split (Duration excludes it), a gap another booking works through is that
  booking's own contour (Duration includes it). Two unit tests now pin both sides; 18 / 18 mutants
  red by name.
- **The lesson.** A file's timephased fact has an OWNER. "Read what the file records" answered
  what the gap was; it did not answer whose duration it lived inside. Census the whole corpus
  with a per-task before/after and a stored-finish direction (toward / away) BEFORE writing the
  ADR — a golden-level count ("finish within a day 1589 → 1605") hid 24 regressions behind 80
  improvements on the same file. The away-mover whose predecessors are not away-movers is the
  rule's counter-example, and it is found by derivation, never by reading.
- **Provenance is a diff, not a report.** ADR-0487 settled the fixture's save by the Fuse
  report's figure and wrote "the same save is not available". `git log --all` found it (blob
  `1908d073`); converting every historical blob of every intake `.mpp` and diffing the task and
  assignment sections matched 14 of 16 goldens to one save each — and showed the converter's
  `CurrentDate`, `MaxUnits`, `AvailableFrom` / `To` and rates are wall-clock artefacts (R-63). A
  golden regenerated by SPLICE (the old file plus the new `<Assignments>` section, with the proof
  that nothing else moved inside the tool) inherits none of them.
- **The rig can be wrong before the engine is.** The first green refuted the TEST: two pieces
  declared as 240 minutes over a 480-minute window; the engine trusts the work minutes. Recompute
  every expectation from the rig's own numbers before touching the code.
- **`--follow` invents history.** `git log --follow` on the intake path listed two commits that
  never carried the file (rename detection); `git log -- path` without it did not. Address a
  save by its BLOB (`git cat-file blob`), never by a path at a commit.
- **The compiler is the API reference.** `getSplits` / `getTimephasedWork()` / `getAmountPerDay`
  do not exist in MPXJ 16.2.0; `javac` refused them in one second, `javap` gave the real names
  (`getWorkSplits`, `getRawTimephasedRemainingRegularWork`, `getAmountPerHour`). Never write a
  probe from memory of a library.

### 2026-09-14 — a "teeth" pin ages with the engine, and a register's red-first can be impossible on every fixture you own (ADR-0489 / ADR-0490)

- **The register said "red-first on Fuse's Zero Days Float 66 / 2"; the tree said no.** On every one of the 28 MSPDI fixtures the 109 Critical activities with an absent `TotalSlack` already recompute to exactly 0 minutes, so the stored-preferring rule and its fallback agreed to the minute and the Fuse figure was exact before a line changed. A pin written against that figure would have been green on both trees and proven nothing. What was done instead: a census of the whole corpus for the case that DISCRIMINATES (Hard_File UIDs 241 / 249 — pure logic 480 / 360 where MS Project stored 0 — the only two in 28 files) plus a synthetic file where the bases disagree by three days. **Before writing a red-first pin, ask whether any fixture you own can go red; if none can, build the one that can and say so.**
- **ADR-0430's "teeth" had fallen out two months ago and nobody noticed.** Its pin asserted that Hard_File carries 34 Critical activities with no stored slack "so that a reintroduced recompute fallback re-counts 34 negatives" — true on the 2026-07 engine. ADR-0474 (crew calendars) made those 34 recompute to 0 (32) and +480 / +360 (2): never negative, so a reintroduced fallback would count nothing and the pin could not fail for its stated reason. It stayed green because green is silent. **When an engine rule changes, re-derive every pin that cites the OLD behaviour as its reason — a pin's justification is a claim about the engine, and it goes stale like any other.**
- **Settle a converter's behaviour on the binary, not on its output — again.** "MPXJ omits a ZERO `TotalSlack`" was a hypothesis about a writer read off its XML. One `javap` and a 40-line probe against `org.mpxj` on the intake `.mpp` answered it in a minute: the reader holds `0.0d` for all 62 (NULL for none), so absent ⇒ zero is the writer's rule and not a guess — and the same probe showed the rule is wider than the fix (completed tasks too), which became a registered row rather than a silent widening.
- **The mock's chips had to be DRIVEN before they could be named.** The DOM census called them "status-date chips"; clicking one re-pointed every KPI tile. A row of chips that SELECTS is a functionality claim, not a layout, and it changed the port from "the family's cursor" to "navigation to where that state is set". A census records what is there; only a driver records what it does.
- **Two of my own probes were weak before the tree was, and only the red run said so.** A chip-effect test that LOOPED over the chips it found passed on a page with no chips; `"Where it lands" not in page` failed on the pristine page because the chrome's story spine names that chapter. Neither would have been caught by the green run. Red-first is not ceremony; it is the only run in which an instrument's own defects are visible.
- **A fixture rewritten with `json.dumps` is a 870-line diff.** The first append to `case.json`'s note re-serialised the whole file; the fix was to re-detect the committed indent and `ensure_ascii` and write in the file's own format (one line changed). **Look at the diff of a golden before you commit it, every time.**
- **Stop before the unit that will not fit.** The token guardian read 65 % before the close; R-60 (converter + importer + engine + regenerated fixtures + corpus) was handed off with the facts found rather than started — including the one that changes its plan (the Revision-2 save Fuse analysed is in git history at `af4d154f`; ADR-0487 thought it lost). A half-built engine change in a PR is worse than none.

### 2026-09-12 — the "contour" was a booking the engine SKIPPED: check what the engine ignores before tuning what it computes (ADR-0487); and one request made OUTSIDE the tool settled a fault in one step (ADR-0488)

- **What happened.** Two ADRs described R-56 as a duration-contour defect on the WORK bookings of
  UIDs 385 / 403. The register's own first step — tally the bookings against the duration — was
  executed against the `.mpp` through the vendored MPXJ, because the committed MSPDI carries ZERO
  `TimephasedData` (MPXJ's writer never emits it). The work legs were exact to the minute; MS
  Project's finish was the finish of a MATERIAL / COST booking the engine never looked at (non-WORK
  resources contributed no leg since ADR-0474).
- **What was tried and refuted.** Quantity ÷ rate, rate × duration, the duration on every calendar in
  the file, the work legs' spans — each reproduces one head and fails the other (302's two bookings
  with different quantities share one 36 h span; 385's span 24 h and 125 h). A data-date floor,
  again. Regenerating the fixture from the intake `.mpp` — refuted by provenance: it is a later
  re-save than the file Fuse analysed (the Fuse report's own figure for UID 403 decided it).
- **What worked.** The one fact the file carries for such a booking — its recorded window — read as
  a plan leg, measured on a scratch copy across the whole corpus BEFORE a model field existed:
  updated3's finish −13 d → exact, 60 → 103 of 110 within a day, nothing else moved. Then the
  segment-aware span (the contiguous ruler was one lunch gap late), then the perf count-gate caught
  the first cut hashing the frozen `Calendar` (420 per 20 solves) — identity keys.
- **The lesson.** A residual that survives two rules may not be in the thing the rules touch. List
  what the engine deliberately IGNORES (resource types, fields, elements) and check whether the
  reference tool ignores the same things, before refining what it computes. And "the XML cannot
  explain it" is a statement about the converter's output, not about the file: read the source
  binary through the converter's own library before calling a rule unrecoverable.
- **The other lesson (OR-16).** The operator's "can't log in with the key" could have consumed a unit
  chasing the tool; one request outside the tool — the same probe from PowerShell — returned the
  same 401 and settled tool-vs-gateway before a line was written. Build the discriminator first;
  then fix what the tool got wrong (it had thrown the gateway's own reason away).
- **Instrument findings, three, each recorded in its ADR:** a page-wide substring matched a field's
  TITLE text (the handoff had warned; it recurred); a mutation rig with only project-pattern legs
  cannot see a disclosure mutation; a 4 KB read limit dropped a long reason instead of bounding it.

### 2026-09-11 (e) — a fixed bug is evidence against the hypothesis it lived under (ADR-0486)

- **The mislabel I fixed was the mislabel that misled me.** ADR-0485 found that the Ask panel's note
  printed the OpenAI endpoint (`127.0.0.1:1234`) for EVERY non-Ollama backend, fixed it — and still
  shipped a diagnosis built on that endpoint being LM Studio. The operator's backend was the
  approved gateway; nothing listens on 1234 on that machine (they measured it). The unit was real
  (a genuine capability gap for LM Studio users) and it was not the operator's fix. Rule: the moment
  a defect is found in the instrument that produced the evidence, re-read every conclusion drawn
  from that evidence before building on it. QC-2 says inherited claims are testimony; a claim
  inherited from a bug is worse than testimony.
- **A diagnostic's mislabel costs the next diagnostician a unit, not just the operator a click.**
  Every note now names its own backend, and the ledger records the correction in the same OR entry
  it corrects, not in a footnote.
- **"Raise the limit to the max" has no number.** Every model and server has its own output
  ceiling, so a constant "max" would turn every answer into an HTTP 400 on the first stricter
  server. The design that honours the directive is a bounded default at the form's ceiling PLUS a
  disclosed fallback (a 400 that names the parameter → one retry without it → the panel says the
  server's default cut the answer and to LOWER the field). The fallback is what makes "max" safe to
  default to — unlike `num_ctx`, nothing allocates on the value.
- **The battery found a FALSE claim, not a weak check.** The e2e's docstring said it exercised "the
  deployed wrapping (ADR-0315)"; with the wrapper's forwarding removed it stayed green — because the
  deployed app wraps only a routed Ollama. A green mutant is read, not counted: the test now states
  what it measures, and the wrapper's own unit test pins the forwarding for the day the wrapping is
  extended.
- **Read a completion as evidence, never coerce it.** `str(content)` shipped the word "None" as an
  answer for as long as the backend existed; `finish_reason` was on every response and nobody read
  it. Two answers that stop at the same length are a measurement of the server's output cap, and
  an empty third is the same cap landing earlier — the shape was diagnosable from the pastes alone
  once the tool's blind spots were listed.

### 2026-09-11 (d) — a diagnostic that names a PAGE instead of a FIELD is true and useless (ADR-0485)

- **The operator's note was literally correct and could not help.** *"…was reachable, but the
  generation itself failed: server returned HTTP 403. AI Settings shows its live status."*
  "Reachable" meant the availability probe passed — so AI Settings read ON, and the note routed the
  operator to a page whose every signal was green. The fix is not a better sentence about the code;
  it is naming the FIELD that resolves the refusal, and stating the cause the tool cannot see
  (authentication off → the server itself, or something in front of it). A hint conditioned on
  "unreachable" as a catch-all (*"Start your local server"*) is exactly wrong for a server that
  ANSWERED — condition it on what the transport proved (`is_auth_refusal`), never on the absence of
  a happier branch.
- **The same defect class landed twice, a month apart.** ADR-0403 closed "no credential dimension"
  for the remote gateway and deliberately left the local backends' 3-arg opener alone ("a loopback
  Ollama never has that dimension"). True for Ollama; false for the OpenAI-compatible server, whose
  vendor (LM Studio 0.4.0) shipped token authentication after the integration was written.
  Generalisation: every OpenAI-compatible surface needs the credential dimension from day one, empty
  by default — an integration built faithfully to a spec with no auth dimension fails in the field
  the day the vendor adds one, and the field is where you learn it.
- **Reproduce on the wire before writing a line.** Three plausible causes were refuted on the code
  in minutes (a corporate proxy the client already bypasses with an empty `ProxyHandler`; a wrong
  model id, which is a 404/400 shape; the Ollama path, never touched). The loopback stub that then
  produced the note verbatim — port and all — became the end-to-end test: the red run IS the
  operator's screenshot as a measurement, and the green run is the operator's next click.
- **A page-wide substring assertion cannot fail when the page's own form carries the string.**
  `FIELD in page` was satisfied by the field's `<label>` before the hint existed; the test reads the
  `notice err` element now and also pins the WRONG advice absent. Caught while writing the test —
  the cheapest moment; the battery would have reported it as a GREEN mutant an hour later.
- **Negative pins are green on the pristine tree by construction — expected, then prove them with
  a mutant.** 2 of the 25 new tests passed in the red run. Four mutants (a regex that also matches
  404, an unbounded regex, an Ollama branch that receives the token note — twice, once per note)
  turned each red by name.
  Without those mutants the two greens would have been the repo's most-repeated defect: a test that
  could never fail.

### 2026-09-11 (c) — two sessions closing in parallel collide on the state docs BY CONSTRUCTION

- **A green PR went conflicted without anyone touching it.** #668 sat 8/8 green and `mergeable_state`
  clean across three check-ins; then the sibling session's docs-only #667 merged and the same three
  durable-state files — HANDOFF, NEXT-SESSION-PROMPT, SESSION-LOG — came back as conflicts over the
  still-green checks. **This is not a mishap and not a race to merge first: every session close
  rewrites exactly those three files, so any two closes in flight collide by construction.** Budget
  the merge as expected work at the end of a parallel session, not as an incident.
- **"Take mine" is the wrong reflex; ask per file whether it is a RECORD or a POINTER.** The
  SESSION-LOG is append-only history — BOTH sides survive, in time order, and dropping either would
  destroy the record the file exists to be. The kickoff prompt is a pointer — the newest wins
  wholesale, because #667's pointed at `/scorecards` and `/scorecards` is what #668 delivered. The
  HANDOFF is a pointer that must ABSORB: the other side's live residual (a width-racy browser test)
  was carried forward verbatim, or it would have been silently deleted by a "my section wins" merge.
- **An archive should hold a section's FINAL form, not the snapshot you happened to take.** #668 had
  archived the 2026-09-10 handoff section; #667 then amended that same section on `main`. The archived
  copy was refreshed from `git show fda4fa06:…` rather than retyped — a stale archive is a quiet lie
  about what the prior session actually said, and the git object is the only trustworthy source.
- **Fold known-stale facts into the merge commit you already owe.** Two shas in the handoff were
  knowingly stale (the PR head, recorded one commit before the commit that recorded it; and `main`).
  A separate commit to fix them would have moved the head and burned another ~45-minute CI cycle for
  nothing; the conflict resolution was the cycle that was already being spent.
- **Verify "docs-only" before skipping the rebuild.** `git diff <base> <new-main> -- src tests
  installer pyproject.toml` was run and came back EMPTY, so the embedded wheel stays in lockstep and
  no version bump was owed. The installer pin compares every packaged file byte-for-byte; "it was
  called a docs PR" is testimony, and the diff is evidence.

### 2026-09-11 (b) — a green mutation is a finding about the instrument, and this unit had three

- **The battery found three of my own instruments weak, by name, before any of them could pass over
  a defect.** A grid test sliced the page up to the reserve card's own `<div class=panel>` shell — so
  a reserve card pulled INSIDE the grid ended the slice before it could be seen, and the mutation
  walked through green. A class extractor (`class="?([^" >]+)"?`) stopped at the first space, so a
  quoted `"cd-score-bar ok"` read back as clean. A prose word-search for `pass|fail|ok|warn|bad`
  flagged the bar's own aria-label "checks pass" — a false RED, the mirror defect. **The lesson is
  the one ADR-0475 recorded and this session re-paid: a battery that only mutates the subject
  cannot tell a working oracle from a lucky one; run it, read every green, and rebuild the
  instrument, not the assertion count.**
- **Grep the artifact FIRST for any string you are about to assert absent.** `assert "cal d" not in
  page` failed on the PRISTINE page: the CUI notice says "techni**cal d**ata". A probe that already
  occurs in the artifact can never prove the thing absent — the same trap as the `OLLAMA_NUM_PARALLEL`
  / `262,144` collisions of 2026-09-09, now on the negative side.
- **A rect cannot see text spilling inside a fixed table cell, and a panel's `scrollWidth` sees the
  theme's decoration.** The geometry pin first read `panel.scrollWidth <= clientWidth` and failed
  jarvis by exactly 1 px — that theme's corner brackets sit at `right:-1px` on every panel by design.
  Re-aimed at element rects it was decoration-proof but blind to an unbreakable token overflowing a
  fixed cell; the pin now also reads per-cell `scrollWidth − clientWidth`, and the wrap-anywhere
  rule alone removed is RED through that measure only.
- **Two mechanisms that each suffice make a single-rule mutation behaviourally equivalent, not a
  weak test.** `table-layout: fixed` removed alone stayed green because `overflow-wrap: anywhere`
  gives a cell a one-character min-content and even an auto table shrinks to its card. The battery
  now mutates both together for the geometry pin; the fixed layout is kept for the column split it
  controls, and the ADR says so instead of pretending the green meant something.
- **A mutation can be case-equivalent.** `scorecardsPanCursor` stayed green because the control
  census's `_FAMILY` regex is case-sensitive — `Pan` is out of family for the census too, so the
  page was never at risk from it; lowercase `pan` is RED. Read the oracle's own rule before calling
  its mirror weak.
- **The mock's grid was right and its content was wrong for THIS page: measure before accepting a
  layout.** Three cards side by side at 1440 px held four-column tables 449 / 585 / 466 px wide
  inside 374-px cards (daylight's card scrolled 463 against its 453), and apollo scrolled the document sideways — the exact defect class
  ADR-0477 had just retired, reintroduced by a faithful port. The census caught it because it
  measured `document.scrollingElement.scrollWidth` AND per-table widths in all four themes; a
  console-only look would have shipped an apollo regression.
- **A remedy can satisfy the tool and fail the guard that watches the tool.** The kickoff's cheap
  shallow-clone fix (`git fetch --depth 1 origin <true MPXJ sha>` + `SF_MPXJ_REF`) let the installer
  builder verify the pinned tree — and wrote that very sha into `.git/shallow`, so the suite's
  graft-boundary guard refused the correct pin three times over. Two checks, one fact, opposite
  verdicts, because one reads the tree and the other reads the clone's graft file. The remedy that
  satisfies both is the full unshallow, after which `git log` derives the pin itself.
- **The "exactly once" guard in the battery harness aborted a mutation whose anchor text occurs in
  both branches of a function** — that is the harness doing its job (ADR-0483's rule that a
  testing tool needs its own guard rails); anchor a mutation on the branch's own text.

### 2026-09-10 — a diagnostic filter is an assertion, and mine hid the bug for hours

**The operator lost a day because I never gave them a verify step.** ADR-0482 shipped in v1.0.252.
They re-ran the install and reported it still broken. They were on **v1.0.251** — one
`print(s.__version__)` would have caught it in the first minute. **Every "go install this and try
again" must end with a command that prints what actually got installed.** A fix the operator
cannot confirm they are running is not a fix; it is a request for them to do unpaid QA on the
wrong binary.

**Then the diagnostics I wrote hid the real bug.** I asked for
`Get-Process pythonw` and `Get-NetTCPConnection -LocalPort 8321 -State Listen`. Both came back
empty while a server was demonstrably running and holding that port. **A filter in a diagnostic is
an assertion about where the answer lives** — `pythonw` asserted the process name, `-State Listen`
asserted the connection state, and the evidence that cracked the case was a connection in
**`FinWait2`**, which my own filter excluded by construction. When a check returns "nothing", the
first question is not *what does that mean* but *could this instrument have seen it at all?*

**Four theories died on measurement before the fifth held**, and the discipline that mattered was
refusing to write code after each one: the CSRF gate refusing `sendBeacon` (killed by a real
Chromium run — beacon sent, accepted, server stopped in 5 s), an Ollama-manager hang (killed by the
server still answering `/api/whoami`: it never left `serve()`), the `browser_seen` gate (killed —
the operator had used the app), and a surviving tab cancelling the fuse (killed — every window
closed, 20 s, still alive). **Each refutation narrowed the space; a shipped guess would not have.**

**The root cause was one layer below everything the fix touched.** `serve()` never passes
`timeout_graceful_shutdown` to `uvicorn.Config`, and its default `None` means *wait forever*. So
the tool decided to stop and then could not — which is also why the 600 s idle rule had never
worked, a fact sitting in plain sight for months as "a server legitimately outlives its browser".
**Generalise: when a mechanism reports success but the observable effect never arrives, stop
auditing the decision and go audit the execution.** Detection and exit are different subsystems and
this repo had tested only the first.

**And the honest one: I closed OR-12 on a node stub and a TestClient.** The real-browser test I ran
today — Playwright, the vendored Chromium, the actual beacon over the actual CSRF gate — takes
about ninety seconds and I had the browser available the whole time. `render-verify` exists as a
standing skill in this repo precisely for this, and I skipped it because unit tests were green.
The unit tests were right and still proved nothing about the operator's machine.


### 2026-09-09 (c) — an oracle read out of the state under test cannot judge that state

**The green mutation, third species this arc, and the worst of them.** The check said: arm the
fuse, record `armed = app.state.closing_at`, probe `/api/whoami`, assert the value is unchanged.
The mutation cleared `closing_at` on *every* request. So `armed` was **already** `None` when it
was read, the post-probe value was `None`, and `None == None` passed — while the feature was
comprehensively broken. **A "before" value read out of the same state a mutation corrupts is not
an anchor; it is a second victim.** QC-1 states the general form ("an oracle must be independent
of the thing it judges"); this is what it looks like in a three-line test nobody would flag on
review. The remedy is an **absolute** assertion first — *is it armed at all?* — and only then the
relative one.

**And the mutation that proved nothing at all.** Another entry in the same battery had `old ==
new`: the sandbox applied a no-op replace, the named test passed, and the harness reported it as
a finding only because it was *expecting* red. Had it been in a battery I skimmed, it would have
read as one more confirmation. **The mutation harness now refuses any mutation whose replacement
is identical to its anchor** — a testing tool needs its own guard rails, because it is exactly
the instrument nothing else is checking.

**A red that proves the instrument, before the instrument is trusted.** The node harness for
`heartbeat.js` failed on precisely the three assertions about the new behaviour while its other
five passed against the unmodified file. That shape — *some* pass, *the new ones* fail — is worth
engineering for deliberately: a harness that fails everything might simply be broken, and one
that passes everything proves nothing. Five green plus three red says the stub world is sound and
the gap is real.

**A design note worth generalising past this unit.** The fix had to distinguish "the window
closed" from "the operator clicked a link" in an app where *both are the same DOM event*. The
resolution was not a better event — it was to make the signal **cancellable**: `pagehide` arms a
fuse, the next page's heartbeat cancels it. Where two situations are indistinguishable at the
moment they occur, stop trying to tell them apart at that moment and let the *next* few seconds
disambiguate them. The cost is a constant that must exceed another constant (`CLOSE_GRACE >
HEARTBEAT_INTERVAL`), which is cheap to pin — and was pinned, including reading the JS literal
back out so the vendored file and the Python constant cannot drift apart silently.


### 2026-09-09 (b) — a status API that reports "pending" because it has nothing to report

**`get_status` says `pending` on a fully green PR, and it is not lying — it is answering a
different question.** `pull_request_read` method `get_status` returned
`{"state":"pending","total_count":0,"statuses":[]}` on #659 while all EIGHT of its check runs
were `completed`/`success`. That endpoint reads the **legacy commit-status** API; this repo
posts no legacy statuses at all, and GitHub rolls up an empty set as `pending`. A session that
took that at face value would have "waited for CI" on a PR that finished, or worse, started
diagnosing a failure that does not exist.

**The rule this belongs to is already in the playbook, one level up:** *know what produced a
signal before believing its colour.* The repo learned it as "a red cell on `main` for a tree
identical to a green PR head is the runner's claim, so compare tree hashes first." This is the
same defect wearing green-turned-amber: an aggregate over an empty set is not evidence of
anything. **`get_check_runs` is the authoritative signal here** (GitHub Actions posts check
runs, not statuses), and `total_count` is the field that gives the lie away — zero rows cannot
be pending.

**Second, smaller: a check-in interval is a cost, and a no-op poll is not free.** Five
consecutive hourly steward check-ins on a green PR waiting purely on a human merge each burned
~2.4% of the session context wall to learn nothing. The interval was stretched 60 → 180 → 360
minutes on the reasoning that PR-activity **webhooks are the primary signal** and the check-in
is only a backstop for a missed one. The merge then arrived by webhook, ~2 h before the next
backstop would have fired — so the stretch cost nothing and saved the context that the
post-merge tree verification and branch restart actually needed. Poll at the rate the watched
thing can change, not at the rate a rule's example happened to name.

### 2026-09-09 — an assertion is only as strong as the text that was NOT already there

**The green mutation, in a new species.** Two of twenty mutations came back green, and the
diagnosis was neither of the two shapes 2026-09-08 recorded. The check asserted that
`/settings` contains `OLLAMA_NUM_PARALLEL` and `262,144` — reasonable words for a note about
KV-cache cost. Both strings were **already on that page for other reasons**: the multiplier
from ADR-0315's `OLLAMA_* ` environment report, and `262,144` from the new input's own `max=`
attribute. So a mutation that deleted the entire cost note, and one that gutted its text, each
left every asserted token satisfied by text the mutation had not touched. The check read as
thorough and could not fail.

**The generalisation, and it is cheap to apply.** *Before asserting that a new string is
present in a rendered artifact, grep that artifact for the string first.* If the page already
says it, the assertion is measuring the OLD text, and the new thing has no check at all. The
remedy that works is compositional: assert the **producer's own return value** carries the
content, and separately assert **that exact output is a substring of the page**. Deleting the
call fails the second; gutting the text fails the first. Neither can be satisfied by a
coincidence elsewhere in the document.

**A hypothesis died on its own probe before any design rested on it — which is the point of
QC-1.** I was confident a blank `<input type=number>` would 422 a FastAPI `int = Form(0)`
handler, and was about to write a defensive `str`-and-parse handler that diverged from the
`gen_timeout` field beside it. Measured in ten lines: blank AND absent both fall back to the
default with 200; only literal garbage 422s, which `type=number` will not submit. The
divergence was unnecessary. Cost of the probe: under a minute. Cost of the belief: a
permanently odd handler and a false residual filed against `gen_timeout`.

**A red from an instrument you just wrote needs a CONTROL, and this one paid.** The new
`/settings` render measured `scrollWidth` 1877 against `innerWidth` 1440 — which contradicts
ADR-0477's closed R-20 / UI-03. A pristine `HEAD` worktree measured **byte-identical** figures
in all four themes, so the overflow predates the change; the widest element is the `AI answer
mode` `<select>`, which Chrome sizes to its longest option. The finding that survives is about
SCOPE, not about a regression: ADR-0477's guard renders **four** routes and fixed the
**hint-bubble** mechanism, so "every page measures 1440" is a generalisation past what was
measured. Two claims that sound identical — "the fix regressed" and "the fix never covered
this page" — demand opposite responses, and only the control tells them apart.

**I walked into the lockstep trap the kickoff names, by a route it does not.** The rule is
"start the full suite AFTER the version bump and the wheel/installer rebuild." I did — and then
verified a sourced number against the primary issue, found my own wording imprecise (the issue
says 52 GB of **VRAM**, not "a 52 GB machine"), and fixed three source files while the suite ran.
Correct fix, invalid run: the wheel no longer byte-matched `src/`, so the measurement was of a
tree that no longer existed. Killed it, rebuilt, restarted. The rule generalises past the version
bump: **the suite measures the tree as it was at second zero — any source edit during the run
invalidates it, including a docstring.** Freeze the source, THEN build, THEN run; a late
improvement is worth its cost only if you pay for the re-run.

**Deepening a shallow clone is not one command, and a partial deepen looks exactly like
success.** `git fetch --deepen=25 origin` (no refspec) did nothing. `--deepen=<n> origin main`
moved the graft boundary, and `git log -1 -- tools/mpxj` then resolved to the NEW boundary —
the same artifact, one commit further back — twice in a row. Only a cumulative `60 + 200 + 400`
(742 commits) surfaced the true last touch. A deepen that "worked" and still reports a boundary
commit is indistinguishable from a deepen that worked and reports the truth, unless you know
the answer in advance. Budget generously and verify against the expected sha.

### 2026-09-08 (d) — a source pin cannot see behaviour, and a test that never runs the deployed path proves nothing

**Two green mutations, two different species, both mine.**

**C8 — the test never exercised the shape that ships.** Every endpoint test patched in a bare
`OllamaBackend`. In the deployed app `_active_backend` WRAPS it in `_UseMarking` whenever the
launcher hook is set. So the mutation that made the wrapper swallow the measurement broke
production and left the suite green. The generalisable rule: **when a value has to cross a
wrapper, decorator or adapter that only production installs, one test must install it too.**
Patching the inner object is convenient and it is exactly what hides this class of defect.

**C9 — a source pin is not an execution proof.** `assert "evidence_warning" in js` survives
`if (false) { …render… }`: the string is still in the file. Greps prove a name exists, never that
a branch runs. Anything about what a page SHOWS needs the harness, and the harness assertion
should pin ORDER too (here: the warning must precede the answer — a caveat under a confident
paragraph is a caveat nobody reads).

**Resolve an UNVERIFIED from the primary source, and keep the parts still unresolved out of the
design.** This unit turned entirely on `prompt_eval_count` existing — taken from ollama's own
`docs/api.md`, not memory. The truncation SEMANTICS are still unconfirmed, so nothing depends on
them: the detector compares two numbers we can both observe. A design that needs an unverified
fact to be true is a design that will be wrong the day it changes.

**Evidence can forbid the obvious fix.** The instinct was "send a bigger `num_ctx`". The same
issue that documents the new defaults documents a 52 GB machine going unresponsive under them.
So the unit MEASURES and DISCLOSES and leaves the knob to the operator. The obvious fix would
have traded their machine for a longer prompt without asking.

**One-sided by construction, and say which side.** The bound is deliberately generous, so the
detector under-fires rather than crying wolf — and the docstring states that silence means "no
evidence of truncation", never "verified complete". A reassurance that can be wrong is worse than
a warning that can be missed.

### 2026-09-08 (c) — a green mutation is a finding about the test, and the shape repeats

**The same trap, two sessions running.** ADR-0478's battery returned 8 RED / 1 GREEN; ADR-0479's
returned 11 RED / 1 GREEN. Both greens were the same species: an assertion aimed at a sentence's
WORDING rather than its VALUES. Here the movement fact's check was `"membership" in text` — and a
re-wire census hard-wired to zero still emits every word of that sentence. The generalisable rule:
**when a fact's payload is a NUMBER, assert the number.** Substring checks on template prose are
satisfied by the template.

**And pair it with a control in the opposite direction.** Asserting `1 changed WHICH activities
drive it` catches a census stuck at 0; it does not catch one stuck at 1. The fix is a second
fixture — two identical-logic versions — that must report **0**. Two tests, opposite directions,
and no constant survives either. Neither test alone has teeth; together they are a measurement.

**Verify the FIXTURE before trusting the test built on it.** The synthetic workbook claims "the
path is re-wired while the focus's finish is held". That claim was run through the engine first:
v1 `{1,2}`, v2 `{3}`, zero overlap, focus early finish 12,000 minutes in both. Had the durations
not lined up, every assertion above would have been fiction that happened to pass. A fixture is an
instrument; an unverified instrument measures nothing.

**Re-pair by identity after any reorder.** `order_versions` returns a NEW ordering; zipping CPMs
positionally after it silently measures one version's network against another's timings. It has
its own mutation and its own test because the failure mode is invisible — every number still
looks like a number.

**A test that is green on the first run is not automatically weak.** Four of seven endpoint tests
here passed before the fix, by design: they pin what must NOT change (a scoped request, a
single-version session, an unrelated question, an unknown UID). The way to earn confidence in a
never-red test is a mutation that makes it red — N8 and N10 do exactly that. "Red before green"
governs the tests that assert the NEW behaviour; the blast-radius guards are proved differently.

**Measure the budget before adding to it.** The instinct was one fact per version. The 32-version
sheet is 32 facts against a 48-fact cap: 32 more would have crossed it and started evicting the
pinned frame — silently, since nothing reports an eviction. One pinned series line costs one slot
and carries all 32. The cap was measured, not assumed, and the measurement changed the design.

### 2026-09-08 (b) — a failure that cannot name itself is a failure the operator cannot fix

**What happened.** The Ask panel told an operator "No local model is active" while their AI Settings
showed a configured model. Driving `/api/ask` against a real loopback fake-Ollama showed why: five
materially different failures — nothing routed, an unreachable server, a refused generation (HTTP
404 because the selected model was never pulled), a timeout, an empty completion and a strict-mode
discard — returned a **byte-identical payload**. The client had one `else` branch and had to guess.

**The generalisable lesson.** *A boundary that collapses distinct causes into one value has thrown
away a diagnosis the code already made.* Every one of those five returns had the reason in hand: the
backend's own name, the caught exception, the gate's verdict. `return None` erased it. Two symptoms
mark this class: (a) the single error string names more than one cause with "or"; (b) the string
offers a cause the current configuration cannot produce (here, a strict-mode discard in annotate
mode). Both were visible on the operator's screenshot before a line of code was read.

**Second lesson — a written diagnosis on the wrong page is not a diagnosis.** `settings._ai_status_note`
has said "could not reach Ollama at …" and "the selected model … isn't installed" for months. It was
never reachable from the point of failure, and the operator hitting the Ask panel had no reason to
go and look. Diagnosis belongs where the failure surfaces, not where the setting lives.

**Third — an availability probe answers the question it asks, not the one you meant.**
`OllamaBackend.is_available()` GETs `/api/tags`. It proves a SERVER is up; it says nothing about
whether the CONFIGURED model exists. That gap is the whole 404 case, and it is why "the backend is
available" and "the ask will work" were never the same claim.

**Fourth — a green mutation is a finding about the test, again.** 8 RED / 1 GREEN on the first
battery: the "no non-strict cause ever blames strict mode" check only ever walked the `ollama`
branch, so the leak planted in the AI-switched-off sentence passed it. Sampled negatives do not
prove a named positive is caught — the remedy was a census over every cause × every backend
selection, straight at the composer.

**Fifth — over-specify a census and it fails for the right reason at the wrong altitude.** The first
version asserted "five causes ⇒ five distinct CODES". False by design: *AI switched off* and *server
unreachable* are both `no_model`; they are separated by their SENTENCE. Assert the contract (five
distinct sentences), let the code name the class.

**Environment lesson (container).** `python -m pip install -e '.[dev]'` read-timed-out twice against
`files.pythonhosted.org` while `curl` to pypi answered 200 in 0.08 s; `uv pip install --system`
completed first try. And the installer build REFUSES a shallow clone (`git log -1 -- tools/mpxj`
resolves to the graft boundary): the whole remedy is `git fetch --depth 1 origin <true last-touch
sha>` + `SF_MPXJ_REF=<sha>` — the script verifies tree-identity itself, so the override is checked,
not trusted.

### 2026-09-08 — A fixture whose progress data the engine could never read: 41 green tests over a contradiction

**What happened.** ADR-0476 took the synthetic `clean_program` battery from 41 passing to 9 failing.
The instinct was to suspect the change. The fixture was the problem: its three completed leaves each
record an **8-working-day window against a declared 10-day duration**, and each **starts before its
predecessor finished**. Its docstring claimed the program was "progressed consistently".

**Why nothing caught it for months.** The pre-ADR-0476 engine ignored `actual_finish` entirely, and
ADR-0391's actual-start FLOOR never bound because an out-of-sequence start is EARLIER than logic. The
fixture's progress data was **inert** — 41 tests passed over data the engine never read.

**What was tried.** Three redesigns of the fixture, each measured: the first (fewer completed tasks +
a wider stagger) produced 16 failures, the second (stagger only) 16, the third (in-sequence, faster
execution) 7 — all worse than leaving it at 3, because every one moved the completed work and cascaded
into the EVM and forecast pins.

**What settled it.** The oracle, not the argument. Out-of-sequence completed work is rare in the real
corpus (2 / 2 / 1 / 3 cases) and in **8 of 8 MS Project's stored Start equals the ActualStart** — the
reference tool honours the record. And the pin adds **zero** new negative float on any real golden
(269 engine-negative against MS Project's own 423, sign agreement 4,369, identical before and after).
The engine was right; the fixture is an artificial configuration; its expectations were re-measured
with the reason recorded at each one, and its docstring now states what it actually is.

**The lesson.** A green test suite is not evidence that the inputs are consistent — only that nothing
reads the inconsistent part. When a change makes a long-green fixture fail, ask first whether the
change has made the engine read something it previously ignored. And when you do change a fixture,
measure the blast radius before committing to the design: "make it correct" has several shapes and
most of them are worse.

### 2026-09-08 — Reading a record makes previously harmless code wrong: two defects the pin exposed

**What happened.** Pinning a completed activity's window broke two things that had been fine while
completed work was scheduled by logic. (1) The **backward pass** still retreated by the PLANNED
duration while the forward pass placed the RECORDED window, so `LS − ES` and `LF − EF` disagreed and
ADR-0463's `min()` produced **negative float on work that was already finished** — −13 working days,
which also dragged it onto the critical path. (2) **DCMA-12** injects a delay into the lowest-UID
critical activity and requires the finish to move; once a completed activity is pinned it is
immovable, so the check failed for a reason with nothing to do with logic continuity.

**What worked.** Fixing both in the same change, each scoped by measurement rather than by category:
the backward pass retreats by `early_finish − early_start` (and by `_retreat_wall` over the recorded
span on the execution-plan path), and DCMA-12 excludes `is_recorded_complete` — **not**
`percent_complete >= 100`, because the disqualifying property is *immovability*, which only the pin
confers. Both were verified against the nine goldens: byte-identical, except DCMA-12's chosen target
on Project2 (UID 26 → 29), with the verdict unchanged.

**A wrong claim in shipped code, caught by measuring it.** The comment justifying that scoping said a
completed task "WITHOUT actuals (Project2's UID 26)" stays a valid target. UID 26 carries **both**
actuals. The reasoning was right and the example was invented; measuring it produced a better comment
that names the one golden the filter actually moves.

**The lesson.** When a change makes the engine honour an input it used to ignore, sweep for code whose
correctness silently depended on that input being ignored — a backward pass, a metric that perturbs
the schedule, anything that assumes an activity can move. And never let an example into a comment
without executing it.

### 2026-09-08 — Two errors can cancel: removing one makes a headline number look WORSE, and that is the finding, not a regression

**What happened.** R-55 pinned completed activities at their recorded windows. Every per-activity
fidelity measure improved — engine-LATE disagreements 68 / 31 / 13 → **0**, completed activities
scheduled past their own recorded finish 50 / 21 / 13 / 11 → **0** across the corpus, Critical
62 → 70 and 96 → 103 of 110, Project2 / Project5 completely unmoved — and yet
`Hard_File_updated3`'s **project finish moved further from MS Project's**, −6 d to −13 d. The old
engine was pushing 31 activities on that file LATER than the reference tool, and that spurious
lateness was partly cancelling an understatement underneath it. Fixing one error exposed the other.

**What was tried.** The temptation was to treat the widened gap as a regression and hunt for a
compensating rule. Instead the residual was TRACED: of 52 remaining disagreements, seven are chain
heads (every predecessor already agreeing) and 45 are inherited from them.

**What worked.** Naming the second defect precisely, and pinning the improvement so the relaxation
is not free — the oracle row's tolerance moved 6 → 13 d, but its finish-within-a-day floor moved
42 → 60 and its Critical floor 96 → 103 in the same edit, and its docstring says closing R-56 is
what tightens the 13 back down.

**The lesson.** A composed number (a project finish) can be right for the wrong reasons. When a fix
that improves every constituent measure makes the composite look worse, the composite was being
propped up by a second bug — say so, quantify both, and pin the constituents so the composite
cannot be quietly re-fitted later.

### 2026-09-08 — An inherited attribution is testimony; the report named the smaller of two drivers and one head out of seven

**What happened.** The audit report and the kickoff both attributed updated3's residual to "UID 403's
contour and the milestone snaps". Measured on the tree: there are **seven** chain heads, and the
largest is **UID 385**, not 403 — MS Project spreads its 5,664 minutes over ~17 working days
(333 min/d) where the engine's booking rule gives ~6 (944 min/d); UID 403 is 137 vs 384 min/d.

**What was tried.** A data-date hypothesis was constructed first and **refuted by its own probe**:
updated3 carries `StatusDate 2026-10-12T17:00`, and the engine starts only 5 of 68 unstarted
activities before it (MS Project: 0) — 1 of the 50 disagreeing rows. A data-date floor would have
closed one row in fifty and been reported as the fix.

**What else it corrected.** The "milestone snaps" are **not milestone-specific**: a recorded instant
at a day boundary or on a non-working moment cannot round-trip the working-minute axis at all
(UID 292 is not a milestone and loses an hour; UID 323's `Wed 08:00` and UID 300's **Sunday** instant
lose a whole day).

**The lesson.** QC-2 is not a formality on residual rows. A residual that no one has re-measured
since it was named will be described in the vocabulary of the session that found it, and the next
session will fix the wrong thing confidently. Trace a residual to its chain heads before quoting it.

### 2026-09-08 — Four of twelve mutations came back GREEN, and the corpus census explained why: the fixtures could not express the case

**What happened.** The R-55 mutation battery caught 8 of 12 on the first run. The four survivors —
the own-calendar start-pin, the `percent_complete >= 100` test, the window-order guard and ADR-0309's
resume precedence — were not passing tests, they were tests that could not fail.

**What was tried.** Rather than assume the fixtures were merely thin, a census counted the conditions
across **every** committed MSPDI golden: **zero** part-complete activities carrying an `ActualFinish`,
**zero** completed activities with `resume > stop`, **zero** inverted actuals. Three of the four
branches are not reachable by any fixture in the repository.

**What worked.** Hand-authored synthetic rigs for the three unreachable branches (each saying in its
docstring that no committed fixture can reach it), and a genuinely out-of-sequence own-calendar case
for the fourth. Battery re-run: **12 / 12 red by name.** One of the new tests was itself wrong first
time — the "inverted actuals" fixture was not actually inverted, so it asserted a condition that
never occurred; the fixture was fixed, not the conclusion.

**The lesson.** "The mutation was not caught" has two very different causes — a weak assertion, or a
fixture corpus that cannot express the input. Counting the population tells you which, and the answer
changes the remedy from *re-aim the pin* to *build the case by hand and say so out loud*.

### 2026-09-08 — Playwright's virtual mouse survives goto(); a hover probe that does not park it measures an already-hovered page

**What happened.** The R-20 verification sweep reported the tooltip BROKEN on nine of twelve
page/theme states. It was not: the virtual mouse persists across navigation, so each new route
loaded with the pointer already resting on a hint host, and the "resting" measurement was of a
hovered page.

**What worked.** `page.mouse.move(0, 0)` before every resting read — and, when three states still
looked wrong, running the identical probe against the **pristine** stylesheet. It reproduced the same
3-of-4 theme pattern and the same 15.34 px width, which exonerated the change and identified the real
cause: a hint host inside the Gantt's own horizontal scroll container, whose hover reachability is
theme-dependent (the same trap `test_r11_panel_contract` documents for the 359 px daylight nav).

**The lesson.** Before believing a red from an instrument you just wrote, run the control. An
instrument that has misbehaved once has no credibility left in the same session until it is
re-validated against a known-good tree.

### 2026-09-07 (d) — A solver called a thousand times per request cannot carry per-solve work that depends on the schedule alone; never key a hot memo on a frozen pydantic model

**What happened.** ADR-0474's draft PR (#649) went red on the browser job's `/sra` caption sweep:
the page loaded, nothing errored, and the SRA data had not arrived inside the proof's caption wait.
`compute_cpm` on the leveled goldens had gone 1.3 → 3.7 ms and `GET /api/sra` — one thousand solves
of the selected schedule — 1.58 → 4.27 s. The previous head had passed the same module once and
failed it twice: a timing failure right at the edge of the wait, which is the least legible kind.

- **Profile the SRA, not the solve.** A 2.4 ms regression on one solve is invisible in every unit
  test and on every page but one; the Monte-Carlo multiplies it by a thousand. An engine change is
  priced by `python -m cProfile` on `compute_cpm` over a leveled golden BEFORE the PR, and by timing
  `GET /api/sra` on the served golden pair (the browser proof's own fixture) — 1.6 s was the number
  to keep. The three mechanisms found were all "work that is a function of the schedule alone, done
  per solve": the execution plans re-derived from every assignment (~300 pattern keys per pass), the
  network and the stored-date bounds rebuilt per pass, and the day tests behind every wall helper.
- **A memo keyed on a frozen pydantic model pays a full-model hash AND equality on every hit.**
  `lru_cache` on `Calendar` looked free ("frozen, hashable, bounded") and cost ~1.1 µs per lookup —
  8 607 `__hash__` calls across twenty solves. The fix is to find the object by IDENTITY (`id()`,
  re-checked against a weak reference so a recycled address cannot serve a stale entry) and let a
  `weakref.finalize` retire the entry with the object — nothing outlives the schedule that owns it,
  and the lookup is a dict get.
- **Byte-identity is proven by a dump, not by the test suite.** The test suite pins what someone
  once thought to pin; a pure-performance change needs every field of every result on every fixture
  in the repo, before and after: 31 schedule files × three solves (plain, required finish, halved
  durations) + the DCMA-12 injection surface + a fixed-seed SRA = 7.7 MB, compared byte for byte
  after each round. Two rounds, two identical dumps — and that dump is what let the second, bolder
  round (memoizing the network and the date cores) ship the same day.
- **A ratio gate that compares against a moving baseline proves nothing.** The first draft asserted
  "the leveled solve costs < 2× the same schedule with its delays stripped"; the fix made the
  stripped (fast-path) solve faster too, so the ratio stayed above two on the fixed tree and sat at
  2.05 on the broken one. The gates that shipped are COUNTS in the perf file's own doctrine — the
  shapes, the network and the rulers are derived once per schedule object — red on the pristine
  engine and on the ADR-0474 head by name, red on a three-mutation scratch copy, green on the tree.
  The latency itself is recorded in the ADR and read on CI's browser job, the outcome gate.
- **"Unmoved" in one measure is not unmoved.** The ADR called the Large Test Files "unmoved" on
  the finish-within-a-day count (1 558 / 1 723) and the slack-exact count — and their pure-logic
  critical SET went 2 → 33, exactly MS Project's stored `Critical` flags. A fidelity WIN, seen only
  by the dashboard's byte pin. When a change is declared neutral on a fixture, say on WHICH
  measures; a byte pin on the payload is the measure that cannot be talked past.
- **An option that EMULATED a feature goes inert the day the engine implements it.** The Driving
  Path `ignore_leveling` view got its "0-day leveling delay" by clearing stored dates, because the
  engine had no delay to clear. Once ADR-0474 honoured the stored delay, the same code left the
  delay inside the "pure-logic" re-solve — 2 of Project5's targets diverged where 33 had — and
  only the contract test noticed. After implementing a feature, grep for every toggle, flag or
  page named after it and re-read what each one actually clears.
- **A page that re-runs a seeded simulation on every load is a latency bug waiting for a slower
  runner.** The engine fix took `/api/sra` from 4.3 s to 2.0 s and the CI runner still lost the
  last theme's cells: twelve loads of `/sra` against one session, twelve identical thousand-solve
  runs. The run is a pure function of the session's inputs, so it is memoized per input set —
  identity on the scoped schedule object (the analysis tier's own anchor), value-equality on the
  frozen config / overrides / risks, single-flight on a stripe — and the served result is the
  same object, byte-identical by construction. Halving a cost that is paid N times is not the
  same fix as paying it once; measure the REQUEST PATTERN, not only the request.
- **Read the `floor` job even when the `test` jobs are cancelled.** It runs the whole suite
  without coverage tracing and finishes first; on this PR it was the only job that reached the
  seven pins a 52-minute coverage run never got to.
- **The remaining excess is the feature.** After the fix the leveled solve still costs ~35 µs per
  leveled activity over the integer fast path: that is the wall arithmetic MS Project's stored dates
  demanded, not overhead. Knowing which part of a cost is fidelity and which is waste is the whole
  of a performance decision under Law 2.

### 2026-09-07 (c) — The reference tool's stored dates are a per-activity CPM oracle; a scheduling rule proven on one file is a hypothesis on the next

- **The oracle was in the file.** R-44 sat priced "L" for a session because the parity habit here is
  Fuse workbooks, and Fuse has no per-activity date export. MS Project's MSPDI carries `Start`,
  `Finish`, `EarlyStart` / `EarlyFinish`, `LateStart` / `LateFinish`, `TotalSlack` and `Critical`
  for every activity — 110 × 5 snapshots of computed dates, plus the goldens. Diffing the engine's
  instants against them named every rule (crew calendars, the leveling delay's unit and base, the
  slack axis, the finish-role late finish, the successor's delay in the backward pass) and each
  residual, without a single new export. **When the reference tool writes its own computation into
  the file, that IS the oracle — read it before asking anyone for a workbook.**
- **A rule that reproduces one file exactly can break another exactly.** "A booking spans
  work / units on the crew calendar" fit Hard_File (80 of 87) and moved Large Test File2's
  fixed-work bookings off their stored dates (1 563 → 1 520 within a day) — those bookings are
  contoured over the task duration, and the task's `Type` decides. **Before shipping a scheduling
  rule, tally it by task type on every golden the tree carries; the goldens are free and the
  parity gate is 12 minutes.** The first measurement is a hypothesis about the file it was taken on.
- **A unit read from the model is not the raw value.** Project2's UID 37 showed `2880` in the model
  (already ÷ 10) and I read it as the file's `2880` tenths, "proving" the delay was minutes in one
  file and tenths in another. The raw `28800` settled it in one line. **Print the RAW field beside
  the derived one before calling a unit inconsistent between files.**
- **Two instants on one grid point are not the same date.** Friday 17:00 and Monday 08:00 are one
  project-axis offset, and a fast-path successor's late-start need arrives as the Monday. Taking it
  as a late finish read Large Test File's late finishes a working day late (930 → 888 within an
  hour) while every offset was right. **A wall instant carries a role (start / finish); snap a late
  finish BACK to the previous working instant before it leaves the backward pass.**
- **A re-pin must move onto the reference, and the reference must be named in the pin.** Eight
  golden tests and three parity tests moved with this unit; each was checked against the stored
  value it now equals (a finish, a slack, Fuse's −134) before its number changed, and the pin says so.
  A pin that moves toward the engine's own new output is a rumour with a test around it.

### 2026-09-07 (b) — Same name, different metric: a Fuse figure is an oracle only for the tile its own workbook section carries

- Ran every reference workbook in the repo against the engine (16 snapshots × 3 Fuse workbooks +
  the Detailed Metric Reports' X-marks). The harness raised ~20 mismatches per big file; root-causing
  each on the Bible's formula AND its inclusion flags split them into three kinds: real defects
  (the §C compliance block on actual dates where the Bible reads the CURRENT Finish/Start; MSPDI
  currency read as units when the format stores hundredths; a step-function BCWS; a −0.29 d slack
  classed negative), harness mapping errors (Actual Starts, Zero Days Float, Logic Density at two
  scopes, "Started Late" at rows 398 AND 699), and — the lesson — the library's SAME display name
  carrying DIFFERENT inclusion sets per workbook section (Insufficient Detail™ 43 vs 22, Merge
  Hotspot 156 vs 125, Lags 5 vs 2).
- Three of those were changed to the History variant, each went red on a ribbon oracle or a golden
  pin within the hour (Hard_File_updated's ribbon 2 → 1; the Project5 golden's Number of Lags 2 → 1;
  TP3's operator ribbon Lags 3 → 2), and each was reverted. The goldens did exactly what they exist
  for. **Lesson:** before a metric's rule moves, prove the oracle row is the SAME metric as the tool's
  tile — read the library's inclusion block, not just its formula — and prove it on a ribbon oracle
  that discriminates.
- Provenance again: the `ssi_uid152` Large Test File fixture is `Large_Test_File.mpp` (underscore),
  not the Fuse-scored `Large Test File.mpp` (space) — 31 vs 41 negative-float activities. A fixture is
  not the file Fuse scored until the file names AND the counts are matched.
- MPXJ writes no zero: Cost, ActualCost and TotalSlack are all omitted at 0, so "absent" on an
  MPXJ-converted file is a different fact from "the source did not provide it" (R-49).
- A 2-dp ratio must be derived from the counts (8/13 = 0.62), never from the 1-dp percentage (61.5 →
  0.61); a `<= 0.01` tolerance needs `0.0101` against float error; `git archive HEAD src` on
  `PYTHONPATH` is the cheapest pristine tree for a red-first proof.
- Question (c) got an answer nobody asked for: LibreOffice 7 refuses BOTH exported `.pptx` decks. The
  cheapest executable check available beat the intended one (PowerPoint, absent here).

### 2026-09-07 — A report that cannot go red is a rumour; a census self-matches; a hidden box still scrolls

- **A figure without a method is a rumour.** The ledger's "176 `round(` sites outside `engine/metrics`" was copied
  into three handoffs and a kickoff and reproduces under NO definition (AST calls 325 · non-engine 193 · web+reports+
  importers 175 · web 161). WP8's census table states each figure WITH its method, and a guard recomputes every one;
  the report goes red when the tree moves under it — that is what makes it a measurement.
- **A census instrument that names the literal it censuses self-matches.** The WP8 guard's own source carried
  `/chromium-1194/` and counted itself (the render-verify skill's `pgrep -f` trap, in a new coat). Exclude the
  instrument's own file, and mutate the SUBJECT to prove the count moves.
  **Third coat, an hour later:** CI's TEST-01 guard reads every test file for `chromium-<digits>/` and counted
  the WP8 guard — self-exclusion does not help when ANOTHER instrument reads the same literal. A census over
  source carries its pattern as a regex with no literal digits, the way TEST-01 itself does.
- **The family regex belongs on id and class VALUES, never on raw markup.** `pan(?!d)` matches `<span`; a "no family
  word in the strip" assertion on innerHTML was red on a correct page. Read the emitter, then write the oracle.
- **Element boxes cannot see a pseudo-element.** Every "widest element 1440" census since ADR-0451 missed that
  `document.scrollingElement.scrollWidth` reads 1719–1734 on every page: the hidden tooltip box
  (`[data-sf-hint]::after`, absolute, 340 px, `visibility:hidden`) on right-aligned Reset-view buttons scrolls the page
  sideways. Measure the document's own overflow, attribute by computed style on the pseudo-element, price it (UI-03),
  and do not change chrome-wide CSS blind.
- **The preflight's `[ok] python` is an interpreter check.** The container had no project install, no pytest, no
  playwright; the first `python3 -m pytest` said `No module named pytest`. Install the extras before measuring anything.
- **A shared helper descends the moment a second extracted module refers to it** (ADR-0351, met again on
  `_version_chips`): keep the first caller's output byte-identical through parameter DEFAULTS and prove it by a render
  diff, not by reading the diff of the source.
- **A single-card artboard's migration is the ORDER.** When the page already IS the card in verbatim panels, the
  design's contribution is the masthead-first order, the family's strip and the picker's position — inventing a
  two-column row the artboard does not have would be a design of one's own.
- **A snapshot worktree's lockstep pin fails by construction** once the installers are rebuilt after the snapshot.
  Map an `F`'s index onto `--collect-only` and read the test's NAME before calling a run red or waiting an hour for
  its summary.
- **Execute the canvas for a Library screen with its registry key** (`setScreen('wr')`, `'ic'`, `'sd'`, `'sk'`): the
  keys live in the canvas's chapter registry, not in the screenshot file names; an executed artboard's DOM census
  (h1 · buttons · selects · rows) beside the page's keeps the design's figures from being mistaken for the tool's.

### 2026-09-06 (c) — An audit record's error field needs a closed vocabulary; a boundary rule holds only where EVERY site applies it; the second lander merges on its own branch

- **`str(exc)` is not a sanitizer.** `http.client.BadStatusLine(line)` carries the peer's first reply
  line verbatim, so a "short sanitized reason" that falls back to the exception's text can write a
  gateway's reply — model output derived from the prompt — into the Law-1 audit log. Measured end to end
  through the real `urllib` opener. A durable record's free-text field gets a CLOSED vocabulary (status,
  fixed reasons, class name); the local diagnostic may keep the fuller text.
- **A boundary rule is a census, not a helper.** `_to_float` refused `nan`/`inf` everywhere — except the
  one route that called `float()` itself under a bare `suppress(ValueError)`. When a rule is "at the
  boundary", grep for every `float(` / `int(` OUTSIDE the helper; the sibling of a fixed route is the
  first place the old pattern survives (`/sra/branch` carried the exact lstrip-then-int 500 that audit L5
  removed from `/sra/conditional`, with the fix's own comment beside it).
- **Garbage that parses to a default is a fabricated figure.** `_to_float("abc", 0.0)` inside a
  three-point override stored `(0, 0, 0)` — a certain zero-duration activity the operator never typed.
  A supplied field that does not parse is REFUSED by name (ADR-0313); only a BLANK field may take a
  default.
- **Two PRs in flight, the second lander's session is dead, and the harness forbids pushing to another
  PR's branch:** merge `origin/main` + the in-flight head on the DESIGNATED branch (a merge commit whose
  second parent IS the other PR's head), rebuild the installers from the merged `src`, and hand the
  operator two doors — merge this PR and close the other, or grant the push and fast-forward the
  identical commit. Never renumber, never rebase either side.
- **`git merge-tree` old-style output prefixes every line** — a `grep '^<<<<<<<'` reads 0 conflicts on
  a merge with fifteen. `git merge-tree --write-tree` names the conflicted paths; use the instrument
  that can say no.
- **A page's `.panel` count includes the chrome's Ask panel**, and a panel head prints the project TITLE,
  not the key: two premises corrected before a pin was trusted. Excel truncates a sheet name to 31
  characters — assert an export's ROW text, never its sheet title.
- **`ls` the test path before piping its run through a filter** (the trap list's own rule, met again:
  a guessed `test_sra_risk_register.py` made a whole neighbour run "pass" with EXIT=4). The census
  module's `_FAMILY` is a raw pattern, not a compiled regex.
- **`"&mdash;"` is never a VALUE.** The view-layer guard forbids a quoted `&mdash;` sentinel anywhere in
  source (it double-escapes through `_e`); a missing figure is the character `—`. The guard reads every
  view module's source and prints the whole file when it fires — recognise that shape in a CI log
  before fetching a thousand lines. And run the source-reading guards locally before a UI push; the
  targeted modules a page's tests name are not the whole population that reads its bytes.
- **The mock's Law-1 footnote must not be ported.** "Nothing leaves this machine" is an assurance the
  observed-banner discipline derives from measured locality and withdraws when the gateway is armed; a
  static sentence on a page would contradict the banner. Name the omission in the ADR.

### 2026-09-06 — a mutation must LAND before its verdict counts; "no schedulable activity" must say whose emptiness it is

- **The battery read a mutation as GREEN that had never been applied.** M23's anchor missed the blank line
  between two functions; the patch's `assert` failed inside a heredoc, the shell carried on, and the test ran on
  an unmutated copy. The runner now aborts on a failed patch and prints it. Every "survived" mutant is first a
  question about the battery (ADR-0443's lesson, re-paid): print that the patch landed, not only where the
  shadow resolved.
- **The CPM-04 skip broke the I-01 disclosure on its first cut.** "Skip a version whose CPM has no timings"
  is two different facts: a FILE with no schedulable activity (skip it, by name) and a FILTER that left nothing
  in scope (the page's own "nothing to compare" sentence). The 108-module run caught it; the distinction is now
  a named mutation. When a guard keys on emptiness, ask what emptied it.
- **A finder's proposed fix can be wrong in the opposite direction.** MF-06 asked for
  `is_effective_critical`; that helper excludes completed work and would have emptied the Critical CEI
  numerator on every file. The validated basis stayed; the honest N/A on an XER is now said in the
  dictionary. Measure the proposed fix as hard as the claim.
- **Two byte-identical function bodies defeat an exact-match patcher** — anchor on the one line that differs
  (`cpm_scoped_for` vs `cpm_pair_for`), or the patch either fails or lands in the wrong place.
- **`pgrep -f` matched the grep's own shell** and reported a finished suite as "still running"; a long run
  that died without a summary under five concurrent jobs was re-run alone. Read `etime` and the child list,
  not the pattern match.
- **A positional zip in a contract test is a premise pin on ORDER.** The r10 performance contract zipped
  MOUNTS to served tiles; the design layout reordered the tiles, the pin fired, the tuple was re-derived and
  every per-tile assertion kept — the trap list's rule, met again on a new page.
- **Two "silent" test runs were `file or directory not found`** — a guessed module path. `ls` the path
  before a run whose output is piped through a filter; a filter hides the error line that names the mistake.
- **A served tile spans lines** when its hint attribute carries real newlines: a `.*?` without `re.S` finds
  nothing and the assertion reads `[] == [...]`.

### 2026-09-06 — Derived state follows the publication, not a proxy of the control; a CSP wait that only ever passed on poll one

- **A click proxy plus a timer is two defects wearing one line.** The /trend cursor learned "a chart
  moved" from a document click listener and then synced itself with `setTimeout(…, 0)`. The timer put
  the chip one macrotask behind the `data-frame` every stepper writes synchronously — and a runner's
  CDP read landed in that gap (the #640 red cell). The proxy was blind to every movement that is not a
  click: a chart's own ▶ Play advances through its interval, so the cursor followed only Play's first
  beat. **State derived from another element's published attribute is driven by the publication** — a
  `MutationObserver` on that attribute runs as a microtask at the end of the mutating task, so no later
  task can observe the two out of step, and it sees every writer, present and future.
- **When the scheduler will not reproduce the race, prove it by construction.** 34 local runs —
  throttled, hogged, a fresh browser each — never read the chip behind the frames across the CDP
  boundary; a state read inside the click's own task showed the lag every single time. The fix is
  judged by whether the gap is GONE (the same-task read agrees; the old code on a scratch tree fails
  by name), never by whether the luck came back. "Could not reproduce" is a statement about the
  instrument, not about the defect.
- **A wait that only ever passed on its first poll is a wait that fails under load.** Under the page's
  `script-src 'self'`, a Playwright `wait_for_function` EXPRESSION string is evaluated with the DevTools
  bypass once; every later poll re-evals it in the page and throws `EvalError`. The module's waits had
  passed for a week because the page was already ready when poll one ran; three CPU hogs turned all of
  them into errors before an assertion could run. Write `() => …` FUNCTION strings — measured to survive
  later polls — and read a red test's error TYPE before its colour: this red was not the red I was
  looking for.
- **`pkill -f` matches your own shell.** A pattern that appears in the calling command line kills the
  shell running it (exit 144). Anchor the pattern (`^python -c …`) or kill by pid.

### 2026-09-05 — Two identical captions hash identically; a missed mutant is a fixture question; a counting pin must count what it names

- **A content-keyed freeze rejects identical content, and that is a feature.** The compare painter's
  axis-caption call was copied verbatim from the One-Pager's — same L/R/T/B expression, same two
  labels — and the r11 census, which md5s each call site's argument object and asserts the digests
  are DISTINCT ("a hash collided — the freeze is not selective"), would have gone red. The fix was
  also the better disclosure: the compare caption says what the sibling's cannot ("prior as ghost,
  current solid"). **When a new call site must join a per-site freeze, it must say something no other
  site says** — a freeze cannot tell two identical sites apart, by construction.
- **A "missed" mutation is a question about the fixture before it is a question about the test.**
  Mutation L6 (the packer ignoring the ghost's extent) produced nothing red on the first data: the
  pull-in's LABEL was long enough to push the newcomer to a second row on both trees, so the ghost's
  overhang never mattered. Moving the newcomer to mid-April — past the label, under the ghost — made
  the mutant visible and the test red by name. Same lesson as the 2026-08-18 symmetric fixture, new
  shape: **the fixture has to put the two code paths on different rows**.
- **A counting pin must count exactly what it names.** Three superset counts in one session:
  `page.count("<div class=panel")` also matched `<div class=panel-head>`; `page.count("<tr><td>")`
  also matched the second table on the page; `.opc-summary` on the summary TABLE also matched the
  slide's SVG summary boxes. Each read as a page defect for a minute. Anchor a count on a delimiter
  (`<div class=panel[ >]`), scope it to a container (the drawer), or give the second thing its own
  class — and when a count is wrong, suspect the counter first.
- **A module-shared browser session is state.** The compare browser module serves ONE app for its
  four tests; a helper that uploaded "if the slot is empty" inherited the list the stray-drop test
  had left in the CURRENT slot (the twin), so the download test compared the twin with itself and
  found no slip. Load unconditionally. The failure looked like a writer bug; it was test order.
- **The unit is part of the provenance at DESIGN time, not only at repair time.** CF-01 (ADR-0462)
  was a calendar subtraction under a working-day label. The compare page was designed the other way
  round: the sheet carries no calendar, so the ONLY honest unit is calendar days, and it is written
  on every figure, header, subtitle and lede — a working-day figure here would have been invented.
- **State the operator's unanswered rulings on the page as the current rule.** Three questions the
  request left open (a swimlane move · a slip threshold · single-version slides) could not be asked
  mid-session. Rather than assume them silently, the page carries a "How the two lists are matched"
  block that states each rule as it stands today, the ADR lists the three rulings wanted, and the
  code keeps each a one-place change. Building under uncertainty is fine; hiding the uncertainty is
  not.
- **The installer's graft-boundary refusal fired again, and `--deepen=300` was enough this time** —
  the MPXJ last-touch resolved to `42d92dc9`, off the boundary; and `python -m build` is not in the
  container (`pip install build` first). Both are now in the kickoff's trap list.

### 2026-09-04 (c) — A finder's line number is a date; a floored finish must reach the float; `file://` is not an origin

- **A finder's cited line is a DATE, not an address.** All six WP6 rows pointed at line numbers three
  weeks stale (`cpm.py:1316` had become the float computation's neighbour). `git show <sha-as-of-then>:path`
  recovered what each finder actually looked at, and two claims read completely differently once the
  original line was in view. Re-derive the line from the tree as it read THEN before judging the claim now.
- **A floored finish has to reach the float.** ADR-0309 moved a task's early finish past its logic finish
  and nobody asked what its total float became: `LS - ES` with `LS = LF - duration` never saw the gap,
  so the golden EVM2's UID 20 showed 10 working days of float while MS Project flagged it Critical. The
  invariant that catches the whole class is one line per task — `total_float <= LF - EF` — and it held on
  every golden except the one that mattered. When a rule moves one date, re-derive every quantity built
  from the pair.
- **Two ends of one link must share one ruler.** The fallback axis of an undated endpoint was part of
  the measurement, and the cleanest oracle needed no reference tool at all: dating a task at exactly its
  own CPM dates cannot change its slack. An invariant that must hold by construction is an oracle that
  costs nothing and refutes cleanly.
- **"Guarded in two places" is a count, not a proof.** Enumerating every loop over `risk.affected` found
  four callers, three guarded, and the fourth LIVE behind an adapter (`_risk_events`). Grep the
  population before saying a rule is everywhere.
- **An absent figure at a formula's boundary shows up as a discontinuity.** `spent = actual or 0.0`
  looked like a rounding detail until the EAC jumped by the whole performed budget between 99 % and
  100 % complete. Probe the boundary where the two branches meet.
- **A documented swap pinned by a parity test is a measurement waiting to become exact.** The 96↔99
  membership swap had been asserted "exactly" as a known residual; the other basis was one monkeypatch
  away and made the membership UID-exact with Fuse. Try the other basis before defending the residual —
  and re-baseline THROUGH the pin's own path (the ratchet became the empty symmetric difference; the
  source-data premise stayed pinned so the ratchet keeps meaning something).
- **A finder's row can be the small half.** REC-02 was filed against the recommender; the same inactive
  UID set through the real form turned 51 of 63 routes into 500s. Sweep the whole route table with the
  hostile state against a control before sizing a defect, and fix it where the dependency lives
  (`scope()`'s presence test), not only where it was reported.
- **A test that is red on BOTH trees proves nothing.** One of the new tests failed on pristine for the
  wrong reason (a mis-typed metric id) and looked like a red-first success; it was only trusted once the
  same test was green on the fix and red again under its mutation. Red-first is a pair of observations.
- **A fixture that lost its purpose to the fix is re-baselined to keep its PURPOSE, not its number.** The
  JCL rounding-edge test's task had no actual cost; recording the actual as an explicit 0.0 kept its
  665.334 edge and made its own premise (a recorded zero spend) honest.
- **`file://` is not a browser origin.** The design canvas injects React with `crossorigin`; under
  `file://` the origin is `null`, Chromium blocks the local scripts, and the artboard section is present
  but hidden behind four blank screenshots. `python -m http.server --bind 127.0.0.1` was the whole fix —
  and the recipe now says so.
- **A premise pin on panel ORDER fires on a re-arrangement.** The r10 take test unpacked the takes in the
  old page order; the takes were byte-identical. Re-derive the order, never the assertions.

### 2026-09-04 (b) — Three "no captions rendered" strikes were ONE load-order race; a calendar subtraction wore a working-day label

- **A wait whose failure reads the same as "not yet" reports nothing.** The caption sweep's suppressed
  5-s wait made "rendered nothing" and "had not rendered yet" identical, so three CI strikes carried zero
  evidence and the ledger's diagnosis (a slow first paint) was a hypothesis dressed as a plan. Measured
  first: at 8× CPU throttle under six hogs the first caption still arrived inside 2.5 s — the wait never
  bit. A zero-caption cell now reports `readyState` / `SFChartFrame` / hosts / svgs / the page's own
  "Failed to load" sentence / page errors, so the next strike names its mechanism (ADR-0461).
- **Fix the class where the dependency lives, not the consumer where it bites.** The parse-time form of
  this defect had been fixed FOUR times per module with `defer` (resources, performance, margin_dashboard,
  volatility) while eleven fetch-callback consumers stayed exposed, because "after the fetch" felt like
  "after the script". The parser yields while it downloads a sync script; a callback can run first.
  Emitting `chartframe.js` in the layout head fixed all eleven with one moved line.
- **A `.catch` that swallows a `ReferenceError` prints a FALSE sentence, and no oracle sees it.** "Failed to
  load the bow-wave data." with the data loaded, `pageerror` empty. The deterministic reproduction was
  route interception — and the first attempt measured NOTHING because every static URL carries
  `?v=<version>`, so a glob without a trailing `*` never matched. A probe that shows no effect must first
  prove its intervention landed.
- **Premise pins earn their keep only when you re-derive on firing.** Five tests asserted `</main>` before
  `chartframe.js` as the REASON for something and each said "re-derive, do not just delete". They fired;
  each got its new reason (the DOM helpers stay in `gantt.js` by filing, not by necessity).
- **A mutation must break what the test guards, not the test's own constant.** `SLOW_MS = 0` also zeroed
  the teeth threshold and the proof stayed green; neutralising the middleware's sleep with the constant
  intact made it red by name.
- **A number's UNIT is part of its provenance.** `(cf_finish - actual_finish).days` is a calendar-date
  subtraction; the panel printed it as "working day(s)"; the table beneath it (`change_effects`) used
  working minutes; nobody had compared the two units on one page. The operator's "31 working days" were
  31 calendar days (ADR-0462). Every delta a page prints comes from the engine's working minutes over the
  calendar's day — the model's own rule, "the days conversion happens only at the presentation boundary".
- **Two dates that look like a contradiction are usually two SUBJECTS.** "The project finish" and
  "Target UID 152" are different activities; a sentence that does not name its subject reads as a
  contradiction. Name the activity, give each its own move, and say in one line that they differ.
- **The lessons log's own order is a rule too.** Part VIII says newest first; the previous entry had
  been appended at the bottom. Moved, verbatim.

### 2026-09-04 — WP5 and the third design page (ADR-0459 / ADR-0460)

- **A mutation that SURVIVES is a claim about the fixture before it is a claim about the code.** The
  margin stepper's "publish the frame" line survived its mutation and the first instinct was "the
  test is weak". The measurement said otherwise: the TP4 corpus has no task named *margin*, so the
  margin burndown renders no stepper on /trend at all — the mutated line never executed. The fix
  was a second corpus (a synthetic two-version pair whose "Schedule Margin" burns 10 → 5 days,
  `/api/margin` verified before the test was written), after which the same mutation went red by
  name. **Before calling a surviving mutant a weak test, ask whether the fixture reaches the code.**
- **A real `webkitdirectory` FileList arrives in filesystem-traversal order.** On this box Artemis
  came before Apollo. The UI now sorts sub-folders by name so the same folder reads the same way on
  every machine — and it was the test that assumed alphabetical order that caught it. A fake-entry
  fixture would have handed the names in the order the test author typed them and hidden this.
- **Playwright 1.62 uploads a REAL directory to a `webkitdirectory` input** (`set_input_files(dir)`);
  the FileList carries genuine `webkitRelativePath` values. Measured with a 5-line probe before the
  test was designed. When the platform can supply real objects, the fake-entry machinery is for the
  one gesture a test cannot mint (an OS drag), nothing else.
- **A line-number-keyed pin is edited with same-line-count replacements, and new code goes below the
  last pin.** r11 pins each axis caption by (file, LINE, digest). Six edits above `trend.js`'s first
  pin were single-line replacements; `sfDesignCursor` was defined after L920; the patch script
  asserted the pin lines `[483, 587, 712, 830, 920]` unchanged before writing. A byte-frozen page
  script (`volatility.js`) changes only by a dated, commented re-baseline — never silently.
- **An intake screenshot's FILE NAME is testimony.** `screenshots-v2/05-screen.png` shows Chapter
  11. The design truth was recovered by EXECUTING the canvas (the npm registry is reachable; every
  CDN is not) and viewing artboard 05 in four themes — the recipe ADR-0456 paid for worked
  unchanged.
- **Two sessions in flight need a merge plan, not a pause.** The operator offered to wait for #630's
  checks. The right move was to sequence: build on `main`, number ADRs after the in-flight PR's,
  hold the version bump / installer rebuild / docs rotation to the very end, and write the
  re-merge + rebuild step into the handoff (the lockstep pin compares the embedded wheel to `src/`
  byte-for-byte, so whichever PR lands second rebuilds).
- **"One cursor" over 21 charts is achievable through the buttons that already exist.** A chip
  clicks each chart's own Next the number of times that lands it on the chosen version, after each
  stepper publishes the frame it shows as `data-frame`. Nothing renders any other way than the
  buttons render it, the ADR-0275 coordinator contract holds, and the census sees no new control —
  the cheapest way to add a design gesture without adding functionality.
- **Compare TREE hashes before blaming a squash merge, and never spend a `main` re-run while a push is
  imminent.** `main`'s run for the #631 squash went red on one caption-sweep cell while
  `d9bac11a^{tree}` == `46a96ec6^{tree}` — the same bytes had passed the same job 46 minutes earlier
  on the PR head. That equality is the refutation; a red X on a merge commit is a claim about the
  RUNNER until the trees differ. The failed job's single re-run was then cancelled by the concurrency
  group 40 s in, because the next docs-only squash landed on `main` — when the product code is
  unchanged, the NEXT push's run is the re-run; read it instead of spending the one permitted re-run
  into a cancellation. (CI-03's third strike; its root cause is still a hypothesis in the ledger.)


### 2026-09-03 (e) — A differential that comes back IDENTICAL is the finding; the page's own sentences were the defect; measure frame times on a QUIET box

- **"Not picking up the same findings it once did" reproduced as STATE, not code.** The same inputs through
  three trees (v1.0.221 / v1.0.229 / v1.0.233) gave detector rows identical by name, and the detectors were
  byte-identical since v1.0.221 — so every code-side hypothesis the ledger listed was refuted in one run. The
  two states that DO empty the page (a second Project holding the other version; a reduce filter on an unmapped
  role name) were both already disclosed by the banners, but the page's own sentences were wrong for them:
  "load two versions" with two loaded, "no findings" over an empty population. **On a testimony surface the
  wrong sentence IS the defect; the differential is what earns the right to say the engine is innocent.**
- **A "does not take effect" report is measured by DRIVING the control and counting RENDERED rows** by
  computed position — five pages, three zoom regimes, a reload — before a line is changed. Two tiers rendered
  two rows everywhere; the report is pinned, not fixed, and the operator is asked for the page and zoom.
- **Frame times measured while a battery runs are noise.** The same tree measured p95 250 ms with three
  chromiums alive and 83 ms alone; a first "after" run looked worse than "before" for that reason only.
  Measure on a quiet box, and say so in the ADR.
- **Isolate the native cost by SUBTRACTION in the live page** (links off · freezeColumns stubbed · sticky
  cells stripped) before touching code: the CPU profile said "(program) 50%", which names nothing; the
  subtraction named the table-sized link overlay re-created per re-aim, then the forced layout of a
  header-width read inside the re-aim. The class-based freeze ADR-0449 guessed at was NOT the first residue.
- **A pointer placed by `bounding_box()` can sit below the viewport** — the first lag probe wheeled at y≈1100
  on a 1000-px page and reported a perfect 16.7 ms while `scrollTop` stayed 0. Assert the effect (scrollTop
  moved) before believing the timing.
- **`pkill -f <pattern>` matches the shell that runs it** (the kickoff's waiter trap in another coat) — the
  chain died with exit 144 and the tree was mutated under a probe that had never started. Kill by pidfile, or
  don't kill: wait on a sentinel.
- **An estimate baked in before the table is connected survives until something re-measures it**: the
  initial /analysis paint assumed 18 px rows (16.18 rendered), so the spacers inflated the scroll extent by
  11 % and the window aimed 11 % off until the first full repaint — which the incremental re-aim had just
  removed. Re-true the estimate at the first scroll; pin the spacer sum against the RENDERED pitch.
- **A slice-of-the-population oracle needs the whole population**: the contiguity pin's first draft compared
  against the opening window and ran out of rows after the first scroll — a wrong oracle looks exactly like a
  defect (WP2's lesson again). Take the order from the page's own JSON and guard the oracle against the
  opening window.


### 2026-09-03 (c) — A run's conclusion is the measurement; a latency table beats a remembered outage; a substring count is not a census

- **The "CI triggers are not firing" claim lived through nine days of handoffs on memory.** Tabulating
  event-to-run latency for every `main` commit (2–4 s for 48 of 50; 247 s and 21 min on one afternoon)
  refuted it in one command. **Put the number in a table before carrying a status forward** — and read
  the merge commit's own run: `main` was red on the #626 merge while the PR head was green, because the
  six web uploads had cancelled their own runs and the manifest break surfaced only on the merge.
- **Say UNVERIFIABLE where you cannot look.** The evidence attributes the 08-26 hour to GitHub (0 billable
  ms, byte-identical workflow on both sides, the next run 21 minutes late); the status page is
  egress-blocked, so the incident is the operator's to confirm, not mine to name.
- **`spec_from_file_location` + `dataclass` + `from __future__ import annotations` needs
  `sys.modules[spec.name] = module` BEFORE `exec_module`** — `dataclasses` resolves annotations through
  `sys.modules[cls.__module__]` and dies on `NoneType.__dict__`. The conftest plugin carried the same
  latent bug; the guard test found it at collection.
- **Resolve a route template BEFORE dispatch.** A `Mount` rewrites the scope it handles; matching the same
  dict afterwards lost the `/static` hit. The ASGI wrapper resolves on a copy, then forwards untouched.
- **A substring count is not a census** — `page.count("<div class=panel")` counted `panel-head` and the
  first draft of this session's own test said 7 where the parser says 5. The `ui-change` skill names this
  trap; I met it anyway. Parser census, always.
- **Executing the design canvas needs three seeds** (`sfredux-screen`, `sfops-boot.skipNext`,
  `sfredux-guided`): the first shot was the boot lightshow, the second the teaching card, and the section's
  bounding box was identical under both — **look at the picture before believing the geometry.**
- **Every CDN is egress-blocked; the npm registry is not.** `npm pack` is how a CDN-booted prototype runs
  in this container.
- **`git reset --soft <base>` turns "what this push/PR changed" into exactly what the hook scans** — and
  the inherited-blob ref must be aimed at the base, or a push to `main` exempts its own blobs.

### 2026-09-03 — a grep of the served JS is not a driven control; "silent" is the defect class, not a symptom

- **The paste feature was pinned by `'"paste"' in js` for eleven months.** The first time a real clipboard
  hit the cell, three of four pasted tokens vanished on save without a word. A byte pin certifies the
  handler exists; only a driver with an oracle on what the OPERATOR reads (the status line) can say what
  it did with the value. WP1/WP2's lesson, met a third time on the last queued row.
- **Six defects, one class.** Every finding was the tool proceeding quietly: wiping unsaved edits on a
  reload, ignoring a blank and restoring the old value, dropping or clamping a pasted value, overwriting
  the confirmation, queuing a keystroke the browser itself could not parse. ADR-0313 named the class for
  the risk form and the setup upload; the grid had the same disease behind a passing suite. When one
  surface on a page has been fixed for silence, drive its siblings for the same thing.
- **A fix can turn a harmless quirk into a defect.** `badInput` queued as `""` was inert while the route
  ignored blanks; the moment a blank CLEARS, that same keystroke becomes a silent delete. Before changing
  what a value MEANS, enumerate every producer of that value — the browser is one of them.
- **Two halves, two mutations.** Reverting only the JS with the fixed route left the route-side driver
  green and turned exactly the six JS-side drivers red — the proof that each half carries its own tests.
  A single "revert everything" battery would have said "17 red" and proven nothing about the split.
- **`title=` is not where a tooltip lives at runtime.** `tooltips.js` moves it to `data-sf-hint` at load;
  the kickoff listed this trap and the oracle still read `title`. Read the traps list as a checklist for
  every NEW oracle, not as history.
- **A one-cell CI red is ruled in or out by evidence order, not by re-running first.** The browser job failed
  `console@0.9 /forecast` — a page the diff never touched. Surface untouched → base green the same morning
  with the IDENTICAL browser build → endpoint 10 ms locally → local module green: only then the single
  re-run, which passed. And `rerun_failed_jobs` is refused while sibling jobs still run — arm a reminder for
  the run's completion instead of hammering the API.
- **The pre-commit guard guards commits, not the repository.** Six GitHub web-UI uploads put 255 files on
  `main` in twenty minutes — four `.docx` and a Save-format `.json` among them — and no hook ran. The only
  instrument that noticed was the intake manifest guard, and it noticed on the NEXT PR, painting a docs-only
  change red for the base's drift. A guard that lives in one door does not cover the building; the blocklist
  needs a CI-side run over the push diff (WP4). And `main`'s own runs for those pushes were CANCELLED by the
  next push, so "main is green" was never actually measured for them.

### 2026-09-02 (d) — a control whose effect is invisible reads as broken; two thresholds set for words fought a one-glyph choice

- **"Reset does not work" was true from the chair and false in the code.** The button reset the draft
  and OK persisted it, but at that zoom the default and the custom configuration promoted to identical
  rows, so the preview never moved. Any adaptive behaviour that can make two configurations look the same
  needs a line of text that says what it did and why. The fix was the sentence, not the button.
- **A threshold chosen for one label shape silently governs the others.** The 9-px "blank the label"
  rule and the 8-px promotion floor were both tuned for "Jan"; a single glyph is legible at 7 px. When a
  rule keys on width, key it on the width the chosen label actually needs.
- **Measure at the operator's number, not the fixture's.** TP5 fits at 6.5 px/month, the operator's IMS
  at 7.4; the Size % knob (114 %) reproduced their density exactly without a new fixture.

### 2026-09-02 (c) — "MS Project's two-tier stack" was our rule, not theirs; a feature that exists but cannot engage is a defect

- ADR-0441 dropped a colliding tier and called it MS Project's zoomed-out look. The operator, who lives in
  MS Project, expected the CONFIGURED row count. When a rule cites the reference tool, verify the reference
  tool's behaviour with the person who uses it — the citation was ours.
- The J/F/M and 1..12 month labels were in the menu the whole time; the promotion floor made them
  unreachable at the density where they matter. "The option exists" is not "the option works".
- A push-up ladder needs every rung: `COARSER` skipped Half Years, so pushing Quarters landed on Years and
  collided again. Trace the ladder end to end with the operator's exact configuration before trusting it.

### 2026-09-02 (b) — measure the operator's screenshot against the CURRENT build before chasing it; a per-row `<div>` is a multiplier

- **The screenshot was real and the build was old.** The blank timeline header matched, pixel for pixel, the
  pre-v1.0.227 hijack (bands stacked below the clip, only the DD line surviving) and its thead colour predated
  v1.0.197. Rendering the current tree at the operator's scale FIRST turned a re-chase into a version question
  — and left the genuine half of the report (no demotion on zoom-in) standing on its own measurement.
- **DOM nodes scale with rows × zoom when anything is painted per row.** 743 gridline divs and 80 holiday
  divs per row made 1.8 M nodes; the server answered in 400 ms. Paint shared geometry ONCE (a data-URI
  background through a generated class) and window the rows; profile scrolling before touching JS — when the
  profile is all "(program)", the cost is layout/sticky, not script.
- **My own fix regressed twice, and only the operator-scale fixture saw it:** a colour probe that forces
  layout (~100 ms a call on 2,000 rows) and a `ReferenceError` in a branch the 121-row fixture never reaches
  (no holidays). Keep one operator-scale probe in the loop for every performance change; the committed
  suites are floor-setters, not ceilings.
- **A `.dc.html` design is a template + component script.** Its `support.js` boots from unpkg (blocked);
  eyeballing 1 MB of markup is not reading it. Executing the template under a stub logic class reproduced the
  artboard, and a deliberate `delete vals.vo.heat` mutation proved the expander could fail.
- **QC-2 found what nobody asked for:** the WBS pivot, its JSON and its export read the raw schedule while
  every banner promised a scoped population. Reading the route to wire a field role is how it surfaced.

### 2026-09-02 — a merged PR is a finished object: restart the branch, cancel the watch, refresh the docs before starting the next thing

- **What happened:** PR #621 (ADR-0445 + ADR-0446) merged while the session was idle. The wake
  restarted the branch from `origin/main` by the standing squash-merge rule, deleted the check-in
  Routine, and reported — and did NOT start WP3 or a housekeeping PR unprompted. The operator then
  asked for the housekeeping and the kickoff, which is this close.
- **The CI red that cost a cycle:** one import, `from tests.web.browser_chrome`, collects under
  `python -m pytest` (the working directory lands on `sys.path`) and dies under CI's plain `pytest`.
  Promoted to a rule: before pushing a new test module, collect it the way CI does —
  `python -P -m pytest --collect-only -q` (`-P` drops the working directory) — and import helpers as
  `from web.<module>`, the `tests/conftest.py` path, never `from tests.…`.
- **An oracle you cannot run in CI is a claim you must label.** python-pptx and LibreOffice Impress
  were the right renderers for a `.pptx` no test could otherwise open, but they ran only in the build
  session; the ADR says UNVERIFIED in PowerPoint and the kickoff asks the operator. The honest label
  is the deliverable's last line, not a footnote.
- **A wake that finds nothing changed says nothing.** Five check-ins re-armed silently over ten
  hours; the sixth found the merge. Silence on "unchanged" is what makes the one real message
  visible.

### 2026-09-01 (b) — a width-based oracle cannot see a positioning defect; a global `[attr]` rule can hijack anything positioned

- **The operator was right and two rounds of measurement were wrong.** ADR-0444 measured the
  header carefully — inline `left`/`width`, band overlap, overflow past the axis — and every
  number was correct on a header that was rendering as a diagonal staircase. Positioning mode
  (`absolute` vs `relative`) changes an element's `y` and ONLY its `y`; its inline styles and its
  rendered width are byte-identical either way. Seven weeks of green header tests, three ADRs of
  header work, and a sitewide census had never once read a band's rendered `top` or its computed
  `position`. **A positioning claim is proved by `getBoundingClientRect().top` per element and
  `getComputedStyle(el).position` — never by inline styles, never by widths.**
- **When a screenshot and the measurements disagree, the oracle is the suspect.** The screenshot's
  `x` positions matched a correct render exactly; only `y` was wrong. That should have pointed at
  positioning mode immediately. Instead the first round spent its effort on span, row count,
  width sweeps and cache headers — every axis EXCEPT the one the image was showing.
- **Ask the engine which rule won.** `CSS.getMatchedStylesForNode` over CDP returned the cascade
  in one call and named `[data-sf-hint]{position:relative}` as the winner over
  `.g-band{position:absolute}`. Reading five stylesheets by eye had found nothing, because the
  overriding rule lives in a different file (`hud.css`) and matches by an attribute that JS adds
  at load. The cascade is a runtime fact; read it at runtime.
- **A global "make it positioned" rule must be zero-specificity.** `[attr]{position:relative}` is
  the standard idiom for anchoring a `::after` bubble, and it silently converts EVERY positioned
  element that ever gains the attribute. `:where([attr]){position:relative}` gives static hosts
  the anchor and loses to any explicit position rule. Any future global rule that sets `position`
  gets the same treatment.
- **The two survivors were the diagnosis.** Sixty of sixty-two bands were relative; the two that
  stayed absolute had EMPTY labels — no `title`, nothing for `tooltips.js` to promote, no
  attribute for the rule to match. A partial failure with a clean discriminator between the
  broken and unbroken members is the cascade telling you the selector. Look for it before
  theorising.
- **A recorded trap was recorded for the wrong reason.** The kickoff has carried "tooltips.js
  moves title= at load" since WP1 — as a census-signature hazard (attribute TEXT moves). Its
  real cost was that promotion changes the cascade. A trap written from the symptom that was
  noticed, not the mechanism, protects against exactly one recurrence.
- **A workaround written against a hijacked state becomes the bug once the hijack is fixed.**
  ADR-0442's `sizeGrip` measured a 7×0px grip, called it a Chromium table-cell quirk, and stamped
  inline geometry computed for a `relative` box. It was a correct patch for the wrong diagnosis,
  and it turned the real fix red. When a fix "works" by writing measured coordinates over CSS
  that already says where the element goes, ask why the CSS is being ignored before patching.
- **"It widened the column" is not "the grip is where it should be".** The WP1 driver passed for
  seven weeks with the grip on the wrong edge, because it asserted the EFFECT of a drag and never
  the grip's position or reachability. Assert the thing itself: computed position, edge, height,
  and `elementFromPoint` returning the element.
- **A file with two identical anchors turns a slice-edit into a silent no-op.** Two blind edits of
  `colresize.js` "succeeded" without changing the function, because the end-anchor matched an
  earlier `ths.forEach`. Delete by brace-matching from the declaration; verify by grep count.
- **Read the operator's file cell by cell before writing the parser.** The One-Pager's date grammar
  (ADR-0446) came from the example workbook, not from the request: six hand-typed range spellings,
  two Excel serials typed into General cells, a typo, a swimlane spelled two ways. A parser designed
  from the request alone would have been wrong on a third of the rows and silent about it.
- **One layout, two painters.** When the same picture must appear in two media (an SVG preview and
  a PowerPoint export), compute the geometry ONCE in a neutral unit and let each painter only paint.
  The preview is then honest by construction, the layout is testable without a browser, and a
  drawing defect has one fix.
- **Bisect the environment before the artifact.** LibreOffice refused the hand-built .pptx; a
  python-pptx reference deck failed identically, so the fault was the missing Impress module, not the
  XML. One control render saved a day of XML archaeology.
- **A density rule must say what it did.** A slide that shrinks labels, or cannot fit at all, states
  it in the layout's notes and on the page. The silent alternative is the intake defect at the other
  end: a swimlane clipped off the bottom.
- **A fixture constant must be computed, not typed.** `47209` was meant to be 2028-03-28; it is
  2029-04-01, and it moved the window and a "today at the right edge" case. Derive serials from
  `date - epoch`; never trust an Excel serial you typed.
- **`python -m pytest` and `pytest` do not see the same `sys.path`.** The `-m` form puts the working
  directory on the path, so `from tests.web.x import …` collects locally and dies on CI, which runs
  plain `pytest`. Verify collection the way CI runs it (`pytest --collect-only -q`), and import test
  helpers as `from web.<module>` (the `tests/conftest.py` path), never as `tests.…`. One misread sed
  result cost a red matrix on PR #621.
- **`TestClient` follows a 303.** Asserting a redirect needs `follow_redirects=False`; otherwise the
  200 of the landing page masquerades as the POST's answer.
- **Fix-then-verify the other half.** Dropping the anchor's specificity could have killed every
  tooltip on the site, and `test_tooltips.py` — byte pins on the CSS text — would have stayed
  green. The second test (`206 of 215 hosts static` on mutation) exists so the fix cannot trade
  one dead feature for another. Every fix that weakens a rule needs a test on what the rule was
  FOR.

### 2026-09-01 — clamping one edge and measuring from the other; and a repro that fails is still worth reporting

- **If you clamp one edge of a box, the width must come from the CLAMPED edges.** `tierBands` did
  `left: Math.max(0, left)` and `width: right - left` — the clamp moved the box's origin but not its
  size, so every partial unit at a span's edge was drawn a full unit wide. It overlapped its
  neighbour at the left and bled past the container at the right, and it had been doing so on every
  long span at every width. The shape generalises: **a clamped position with an unclamped extent is
  always a lie about geometry**; clamp the pair, then derive.
- **The label decision wanted the clamped width too.** Passing the true visible width into the
  narrow/drop thresholds was not extra polish — a 24px edge sliver was claiming a full year's label
  space. When a value is corrected, check what downstream reads it.
- **A failed reproduction is a result, and it gets reported as one.** The operator's screenshot
  showed a three-row cascading header; every reproduction at their row count, span, file count and
  six viewport widths produced a sound two-row header. The honest output is a fix for the defect that
  WAS found plus an explicit UNVERIFIED marker and the three observations that would settle their
  case — not a confident claim that their symptom is cured. Reporting "fixed" here would have been
  the do-not-fix-blind trap wearing a success label.
- **Sweeping for byte pins by PIN SHAPE worked.** Last session four pins fired because the pre-flight
  grep searched for the touched filenames; those pins hash whole files and index call sites by
  `(file, line)`, so they never mention a filename on the hash's line. Searching for the shape
  (`md5|sha` near `static`/`.js`, and `STATIC.glob("*.js")`) found all five candidate modules up
  front, and running them cost 33 seconds and zero surprises.


### 2026-08-31 (WP2, addendum) — the botched restore had a SECOND victim, and CI found it, not me

- **Re-applying a fix is a change; it needs the suite re-run, not the memory of a green.** The
  `git checkout --` restore below wiped three files. I re-applied them — and put back only HALF of
  `chartframe.js`, because I wrote the re-apply from the second of two patches to that file. The
  half that went missing was the one that made the coordinator's assignment unconditional, so the
  caller's `stopAll`-less stub survived and `/mission` threw twenty page errors on every trusted
  click: **strictly worse than the code before the PR.** I then reported "M3 59/59 green" from a
  run that had happened BEFORE the revert. The rule is not "restore carefully"; it is **after any
  re-apply, re-run the suite that proved the thing, and quote THAT run.** A green you are quoting
  from memory is testimony, not evidence — QC-2's own rule, applied to my own prior claim.
- **A pre-flight grep for byte pins must search for the PIN SHAPE, not for your filenames.** I
  swept for pin-looking lines that also mentioned the files I was touching and concluded there were
  none. Four pins then fired. They hash whole files and enumerate call sites by `(file, line)`, so
  they never name a file on the same line as the hash — a sweep whose pattern cannot see its
  subject reports "clean" by construction. That is the identical defect this same session fixed in
  the A2 reduced-motion population; finding it twice in one session, on both sides of the
  test/product line, is the argument for computing populations rather than typing them.
- **Rebuild the wheel and installers as the LAST step, after the final source edit.** A late
  whitespace alignment in two JS files landed after the build, and the lockstep guard caught the
  embedded wheel drifting from the tree. "The code looks done" is not the trigger; "no file will
  change again" is.
- **A guard can outlive the thing it guards, and the fix is to re-express it, not delete it.**
  `test_the_autoplay_stepper_pin_is_untouched` froze the literal five-name list this session
  replaced with a computed sweep. Deleting it would have dropped a real requirement (the launch hum
  must never be gated on a motion preference); keeping the text pin was impossible. Re-expressing it
  against the computed population is strictly stronger — it checks set membership instead of a
  spelling. **When a pin's mechanism dies, port its PROPERTY forward.**
- **CI's value is the environment you do not have.** The browser job runs a newer Chromium and the
  floor job installs the declared minimums; between them they caught a regression, four stale pins,
  a stale wheel and a false dependency floor that a single local tree could not have shown me.

### 2026-08-31 (WP2) — `git checkout --` is not a mutation restore; and a wrong oracle is indistinguishable from a defect

- **`git checkout --` reverts to HEAD, not to the tree under test.** A mutation battery used it to
  back out three mutations, and because all three files carried THIS session's fixes, the "restore"
  silently deleted them. Worse, the next mutation in the same chain then asserted its anchor
  against reverted code, failed to apply, and reported RED while measuring an unfixed tree — a
  mutation that "passed" having proved nothing. WP1 already wrote *diff the tree after every
  restore chain*; that diff is what caught this. The missing half: **restore from a `cp` of the
  WORKING TREE, and never use `git checkout --` on a file the change itself touches.**
- **A wrong oracle looks exactly like a defect.** The first stepper sweep reported "the chart did
  not move" for three families. All three were the instrument: the digest walked SVG only, and
  `/evolution` and `/driving-path` paint HTML-table Gantts while `/trend`'s quality drill paints
  into `#qualBars`, not the `#qualChart` the probe had assumed existed. Had those been written up,
  three healthy controls would have been "fixed". The cure is a pinned oracle:
  `test_chart_digest_is_stable_and_sensitive` proves the digest both HOLDS STILL across a no-op
  and MOVES on a real step, per family, before any assertion built on it is believed.
- **Measuring the wrong element calls a working control dead.** `#uiScale` looked inert because the
  probe measured `document.body`, which is full-bleed at every zoom. Measured on a heading's own
  box it scales correctly (212 → 265 → 371 → 191 px). Second near-miss of the session, same shape.
- **A probe's own wait can invent a finding and then retract it.** Reading `page.url` after
  `wait_for_load_state` — before the form's navigation had even begun — reported the language
  selector landing on the page it started from, contradicting an earlier run. `expect_navigation`
  settled it. When two of your own runs disagree, the instrument is the suspect first.
- **A guard with a hand-written population fails OPEN, and that is how a defect survives.** The A2
  reduced-motion pin checked five module names typed out by hand; twelve modules are animated, and
  the one outside the list (`driving_path.js`) was the one ignoring the setting. The guard passed
  for years while being false. Computed population + a documented EXCLUSION list makes a new
  animated module RED by default — the same correction ADR-0439 forced on a hand-written route
  list, now made twice, which is the argument for making it the default shape of every guard.
- **A defensive `if` around a load-order dependency hides the failure it was meant to survive.**
  `if (window.SFPlayAll) window.SFPlayAll.register(stop)` reads as prudent and silently skipped the
  registration on every page whose script ran before `chartframe.js` — which the layout guarantees,
  since it emits `chartframe.js` after `<main>`. The one page where it worked did so only because
  it registered from inside a `fetch` callback. **A guard that can be falsy for a structural reason
  needs an else-branch, not a shrug.**
- **The server session outlives a browser context.** Setting the UI language in one probe step
  translated a later step's page and briefly looked like a translation bug; drivers that mutate
  session state must restore it in a `finally`.

### 2026-08-31 — A census driver's first real click found two features that never worked; free text can never be a control signature

- WP1's new drivers clicked controls the byte-pins had frozen for months — and two families
  were dead on arrival: the column-resize grips laid out 7×0px (Chromium ignores
  top/bottom/%-height on abs-pos children of table cells — sticky OR relative), and the
  sticky proxy scrollbar tracked content only when the async table fetch happened to beat the
  DOMContentLoaded auto-attach. Both sat under green suites because the pins froze BYTES and
  the docstrings CLAIMED "Chromium-verified" with no committed browser half. The lesson: a
  feature is not verified until a synthetic pointer has moved the measured world; a passing
  byte-pin over a dead feature is worse than no test — it certifies the corpse.
- The first census harvest matched project cards on "/" because a schedule NAME contained
  "Fit-Out", help prose matched via "dis-play" and "s-pan", and `tooltips.js` had moved every
  `title=` into `data-sf-title` at load. A control-family recognizer must run on structural
  vocabulary only (id + className), with `pan(?!d)` to keep "expand" out — free text is
  operator data, and matching it makes the census's population depend on the schedule loaded.
- Two timing races only differed by 100–500 ms of wait: the sticky driver failed at
  1200/600 ms and passed at 1500/700 ms. The fix was not a longer wait — it was finding the
  race (attach-time `firstElementChild` observation) and removing it. A test that needs a
  lucky wait is measuring the race, not the feature.
- `tbody.innerHTML = ""` collapses the pane's content height and the browser clamps scrollTop
  to 0 BEFORE the repaint reads it — so the S5 window could never leave the top, and every
  pre-fix repaint had silently been losing the operator's scroll position. Capture the scroll
  state before a destructive DOM clear, compute from the capture, restore after.
- A mutation battery piped through `head` gets SIGPIPE-killed mid-mutation: the second run
  died right after P1's mutation and left `if (1) return;` in app.js — caught only because
  `git status` was checked afterward. Never pipe a battery's output; always diff the tree
  after a restore chain.
### 2026-08-28 — the reporter's machine is a dimension of the matrix, and "everything painted" can still be "nothing visible"

- The ADR-0440 chase reproduced BOTH reported symptoms perfectly — via a mechanism the
  operator's machine turned out not to have (their storage was byte-clean). The 13-cell matrix
  varied STATE, THEME and VIEWPORT but never SPAN or ROW COUNT; the operator's 12.3-year,
  2,301-activity IPMR sat outside every cell. **Lesson: a reproduction matrix must include the
  reporter's data SHAPE, not just hostile state — ask for the scale numbers (span, rows) in the
  first evidence request.**
- After Fit, every bar existed and was correctly painted in a 969px track — inside a 40,104px
  column with the pane scrolled 24,206px into the dead zone. `bars_total` said healthy;
  `getBoundingClientRect().left` said −24,205. **Measure position, not just presence.** A probe
  counting "visible marks" must also scroll its grid into view first, or page layout (a KPI
  block filling the first viewport) reads as a defect.
- The stale column came from a fix: SFColResize's attach-time g-head sizing was ITSELF the cure
  for a prior dead-scroll bug — correct on every `render()`, silently absent on every
  `reflow()`. **When a subsystem has two rebuild paths of different depths, a fix applied to
  one is a bug scheduled for the other.**
- The first whole-fit threshold (3 pages) regressed a measured, operator-approved behavior
  (ADR-0438's zoomed+seat opening, ~7.5 pages) and the neighbour suite caught it in minutes.
  **Anchor a new threshold on the pathological case with ~2× headroom from any measured-good
  case, and treat the neighbour module's red as the boundary-setter, not an obstacle.**
- A mutation-restore script asserted on text the mutation had never removed and silently
  aborted the restore; the next run then re-measured the OLD mutation. **A restore must assert
  exactly what the mutation changed — and re-run the green side after every restore.**

### 2026-08-27 — a clamp that lives only on the EDIT path guards nothing the storage can say

- The operator's "controls do nothing / renders wrong" on three Gantt pages was a persisted
  `sf.timescale.v1` whose `size` never passed the dialog's 25–1000 clamp — because the clamp ran
  only in the number input's `input` listener. The LOAD path merged storage with a null-check.
  **Lesson: an invariant enforced at one entrance is not an invariant. Every boundary the value
  can cross (dialog edit, storage load, future import) needs the same validator, or the weakest
  one defines the real contract.**
- The defect was invisible to every fresh-profile probe (zero console errors, state-borne) and
  survived Reset-view BY DESIGN (persist.js exempts preferences). A reproduction matrix that
  SEEDS hostile state via `context.add_init_script` found it in one pass — post-load seeding is
  vacuous because the config is read at script parse time.
- The matrix's first run flagged its own /driving-path BASELINE: the page opens on the newest
  version and TP4 v5's corridor for 11→26 is legitimately empty. A red for the wrong reason is
  not a red — the probe learned to step back one version before measuring.
- The B2 crash (`labelDef` indexing `LABELS[bogus]` → `[]` → `defs[0].fn`) fires on the tier
  REBUILD, not reliably inside the first-paint error-collection window: the committed test had to
  FORCE a zoom reflow before asserting `errors == []`, or its crash channel passed vacuously —
  found only because the belt-revert mutation failed to go red on the expected assert.
- Two lookup tables driven by the same key had different fallbacks (`UNITS[x] || UNITS.months`
  vs `LABELS[x] || []`). The pair is now consistent. **Grep for the sibling table when hardening
  one.**


### 2026-08-27 — a byte-frozen control can be dead, and state that survives every reset is invisible to a fresh profile

Planning the operator's full-tool audit surfaced two lessons before a line of campaign code was
written, both from measurement rather than misfortune.

- **A byte-freeze pin proves the control EXISTS; it proves nothing about what it DOES.** The
  operator named zoom and timescale as broken. The census found the r11 contract freezes those
  controls' form bytes (md5 + length) and their script bytes — and that **zero** browser tests
  drive them: `#dpZoomIn`/`#dpZoomOut` appear in no test even as strings, `#dpPlay`/`#evoPlay`
  autoplay is driven by nothing, every four-theme test sets `data-theme` with `setAttribute`
  instead of clicking the real `#themeSelect`, and the SRA paste-from-Excel handler has never been
  executed. Twenty-seven interactive behaviors sit under passing pins. JS-01 (ADR-0416) already
  taught that a client contract can rot while server tests stay green; the general form is: **the
  suite's unit of proof must be the EFFECT of a real gesture (a measured box/DOM change), not the
  presence or bytes of the control.** That is what the campaign's control-effect census exists to
  make standing.
- **Persisted state that deliberately survives every reset is exactly the state a clean probe
  cannot see.** The three broken pages rendered error-free in a fresh Chromium profile — because
  the prime suspect, `localStorage["sf.timescale.v1"]`, is merged unvalidated at script parse
  time, is exempted BY DESIGN from Reset-view and launch wipes, and its 25–1000 clamp exists only
  on dialog edits. A persisted `size: 1` or `size: 100000` reproduces both reported symptoms on
  every Gantt page. Two rules from this: when a user reports "broken on my machine" and the fresh
  probe is clean, **enumerate the state that persists across their resets first**; and any test
  seeding such state must use `context.add_init_script` — seeding after `goto` is too late (the
  module reads localStorage at parse time) and passes vacuously.
- Also banked: the 2026-08-18 coverage instrument existed only in a session scratchpad and is
  unrecoverable — the same "the hard-to-reach parts of an oracle are the parts most likely to be
  lost" failure ADR-0381 named. An instrument that produced a number the project still quotes
  MUST be committed with the number.


### 2026-08-26 — a green PR is not a finished one, and the babysitting interval should decay

**#612 sat green, mergeable and unreviewed for ~19 hours** before the operator marked it ready and
merged it. I checked in seven times. The first two check-ins were worth it — they caught CI still
running and confirmed the conclusions. The last five returned *identical* state and taught nothing.

- **Lesson: match the poll interval to what can actually change, and let it decay.** Once a PR is
  green, mergeable and waiting on a human, webhooks already cover every real event (review, push,
  merge). The only thing polling backstops is `main` moving under the branch — a transition
  webhooks do not reliably deliver. That justifies *a* check-in, not an hourly one. I widened
  25m → 60m → 90m → 3h → 4h → 6h; the right shape from the start would have been ~1h while CI runs,
  then straight to multi-hour once green. A check-in that reports "no change" seven times is not
  diligence, it is noise with a cost.
- **The backstop earned its keep, though, and twice.** `main` moved under this branch on #609 and
  again on #611 — both docs-only session closes, both conflicting all four state docs. In this
  repo that is not an edge case, it is the norm: session closes land often and always touch
  HANDOFF / SESSION-LOG / LESSONS-LEARNED / NEXT-SESSION-PROMPT.
- **The rule that came out of resolving it twice: re-do the rotation on the NEW main's docs; never
  replay yours over a stale base.** #611 had updated the 2026-08-21 handoff *in place* and added an
  **OPEN OPERATOR ASK** block my branch could not know about. My branch had rotated that whole
  section into the archive. A naive "keep mine" would have silently deleted a live, unanswered
  operator item — the worst kind of loss, because nothing would have failed. Take the incoming
  version as the base, re-apply your change on top, and verify the thing you might have dropped is
  still there by name.
- **Post-squash hygiene is not optional here.** GitHub auto-deletes the merged head branch, so the
  local tracking ref goes stale and the stop hook mis-reports GitHub's own squash commit as an
  unverified unpushed commit. `fetch --prune` + `remote set-head` + `checkout -B <branch>
  origin/main` + `branch --unset-upstream`, every time.

### 2026-08-25 — a sweep that writes its own population will always find it clean

**The single lesson.** I built two censuses to answer a question nobody had asked of this codebase
— does an operator's activity name reach a page or an export as MARKUP? Both returned **CLEAN on
the first run**, and **both were blind**. Neither clean was evidence of anything until I broke the
product and watched them fail.

* The page census **hand-wrote its route list**. `/analysis` and `/wbs` are `/{name}` routes, so
  two of its twenty-eight pages returned **404 — and a 404 contains none of the injected markup,
  so it scored as "escaped"**. Worse, hand-writing the list meant every *parameterized* route was
  skipped, and those are precisely the per-schedule pages where activity names render densest. The
  instrument was blind exactly where the risk was highest, and its output looked exhaustive.
* The browser oracle's **positive control was wrong about where the defect lands**. I assigned
  `</td></tr><tr><td>SFROWBREAK` to a `<td>`'s own `innerHTML` and expected a corrupted table. The
  HTML parser **discards stray `</td></tr>` in that context** — the marker stayed inside the
  original cell and the symptom could never fire. The corruption is only reachable when a renderer
  builds a whole table STRING and assigns it to a container. Had the teeth test not existed, that
  third symptom would have been permanent dead weight inside a guard whose entire purpose is to
  fire.

**Generalises to a rule.** *A sweep that defines its own population will always conclude the
population is fine.* Enumerate from the live artifact (the app object, the archive, the AST), never
from a list a human typed — and **refuse to score a non-success response**, because "the page
carried no injected content" and "the page was an error" are indistinguishable to a substring test.
This is the same failure as BROWSER-ORPHAN-01 (twenty-three modules that never RAN behind four that
FAILED) wearing different clothes: the count was of what the instrument could see, not of what
existed.

**A second, sharper one: a red for the wrong reason is not a red — and a floor can cause it.** I put
a population floor in the export census *before* the substantive assertion, and counted only
well-formed archives as the population. So when I mutated the XML writer, the corruption shrank the
population and the FLOOR fired first: the test reported *"the enumerator is broken"* for a tree
whose actual defect was an unescaped writer. A guard that fails with the wrong diagnosis costs a
future session the hour it takes to disbelieve the message. Substantive assertion first; floor
second; and never let a defect shrink the population you are floor-checking.

**And the ledger lesson, which is really a QC-2 lesson.** **MF-02 had shipped as ADR-0411 and the
audit ledger still filed it under "awaiting fix — Not yet implemented"** — and the kickoff dutifully
copied it into the standing queue, where it would have sent this session at work finished a week
earlier. That is the *third* time this project has been misdirected by its own testimony. I settled
it by measuring the shipped workbook BYTES rather than reading `_export_cell`, then swept every one
of the 35 open row IDs against all 440 ADR files; MF-02 was the only stale entry. Two things worth
carrying: **a work queue is data, and data goes stale unless something asserts it** — the same
argument that produced `tests/test_standing_rules.py`; and when you report such a sweep, **say which
direction it bounds**, because an ADR can close a row without ever naming its ID, so "one stale row"
is a floor, not a total.

**What I did NOT do, on purpose.** Six E501 per-file-ignores are provably dead (two independent
oracles agree). I left them. The stated policy attaches that exemption to what a module *is* — an
extracted page module whose HTML f-strings will grow back — not to what it currently contains, so
"cleaning them up" would fight the documented intent and fail the next HTML edit. Likewise
`evolution.py` renders `0%` for an absent activity beside a cell that correctly renders `—`, in a
table whose heading asserts those activities completed: contradictory, but **measured unreachable**,
so it is reported and not repaired. A finding you can prove is not automatically a change you should
make; scope the finding before acting on it.

### 2026-08-21 (b) — a test that fakes the browser object proves your code, not the integration

The operator installed v1.0.221 and reported the multi-folder load still did not work. The
shipped browser test was green — and it was green about the wrong thing.

- **The oracle was faked at exactly the seam that mattered.** `test_multi_folder_drop_browser`
  patches `DataTransferItem.prototype.webkitGetAsEntry` to hand back invented entry trees. That
  is a real proof of OUR traversal (recursion, batched `readEntries` drain, rel-path shaping)
  and NO proof at all that the browser hands us those objects on a real drag. A green test can
  be honest about its half and still leave the operator's half untested.
- **The stronger oracle existed and cost ten minutes**: CDP `Input.dispatchDragEvent` with real
  directory paths makes Chrome mint genuine `FileSystemDirectoryEntry` objects, so the whole
  chain — native entries → our walk → `fetch('/upload')` → grouping — runs for real. It
  vindicated the feature (`[('Apollo', folder, 2), ('Artemis', folder, 1), ('Loosey', title, 1)]`),
  which is the point: the fake-based test was not lying, but only the real one could establish that.
- **The actual defect was in the ANSWER, not the code.** The operator was using the folder
  PICKER, which no browser will let multi-select, while ctrl/shift on "choose files…" has
  worked all along. Time went into re-proving the drop when the first question should have been
  *which gesture are you using* — the cheap discriminator, asked before the expensive probe.
- **Lesson, generalised:** when a feature depends on an object only the platform can mint, name
  the faked seam in the test's own docstring and record what would prove the other half. Then,
  the first time a user says "it still doesn't work," you already know which half is unproven —
  and you ask which gesture they used before you re-litigate the code.


### 2026-08-21 — the platform sets the gesture, and a mutation revert must never ride git checkout

Two operator asks (multi-folder → one Project per folder, ADR-0437; /driving-path complete
schedule of any loaded file, ADR-0438) and four lessons:

- **Diagnose which LAYER owns the gap before building.** "Select multiple folders at once" read
  as a server feature and was really three facts: the server already grouped per-file top
  folder (a probe proved it in minutes, mutation-proved in one more), the folder-picker DIALOG
  can never multi-select (webkitdirectory overrides multiple — a platform limit no code of ours
  moves), and the drop path — the one gesture that CAN carry several folders — didn't traverse
  directories at all. The fix was one JS traversal plus copy; the server shipped unchanged.
- **A dropped folder failing as "online-only in OneDrive" was a misdiagnosis by reuse**: the
  bare directory File's read rejection took the unreadable-FILE reporting path. When an error
  message is shared by two causes, the rarer cause wears the wrong hint silently.
- **Never revert a mutation with `git checkout <file>` while that file carries uncommitted
  feature work** — it restores HEAD and vaporizes the work (app.py, re-applied from context).
  The home.js mutation minutes earlier used a scratch `.bak` copy — the correct shape was
  already in hand and got skipped ONCE, which is all it takes. Promoted rule: mutations
  mutate a copy-backed file, restores come from the copy, and git never touches it.
- **Reuse the sibling page's component instead of a twin**: "same columns by default as /path"
  is true BY CONSTRUCTION only because one FIELDS table in one path.js serves both pages —
  and the browser test still asserts header equality RENDERED, /path as the oracle, so the
  claim survives future drift in either page. A hand-copied column list would have been a
  second source of truth born stale.

### 2026-08-20 (d) — a brand is a character set, and a rename includes the finders

Renaming the product to POLARIS² surfaced three lessons in one hour. (1) A brand that must
survive terminal banners, docx headings and .lnk filenames is a CHARACTER decision, not a
markup one — U+00B2 renders in every medium the program writes; `<sup>` renders in exactly
one. The corollary constraint runs the other way: an ASCII-encoded artifact (the Windows
`.cmd` fallbacks) CANNOT carry the brand, and the honest move is a documented exception, not
a mojibake'd icon. (2) A rename is not done until the FINDERS are renamed: the installer
banner test locates its line by the substring "Schedule Forensics installer" — rename the
banner and the guard reports "banner missing", which looks like a regression but is the
locator lying. Sweep tests for the OLD name before calling a rename complete. (3) The
dist/ vs dist/wheel trap fired a second time in one day — a build ritual that exists only in
a test's error message will be violated by muscle memory ("python -m build --wheel" is the
reflex); the lockstep guard is what turns that reflex into a caught mistake instead of a
shipped stale wheel. Also: hand-set glyph geometry (the worm-style ²) is a RENDER claim —
the screenshot took 90 seconds and would have caught any malformed arc no assertion could.

### 2026-08-20 (c) — a screenshot is testimony about a version, and an identity can be a per-copy value

- The operator's "broken timescale" screenshot would not reproduce: the resume notes recorded
  their install as **v1.0.148** — seventy releases old — because a re-run installer reinstalls
  the wheel it embeds. Half a debugging task dissolved into ADR-0435 (banner prints the embedded
  version). **Lesson: before chasing a render bug from a report, establish WHICH BUILD produced
  the evidence** — a screenshot is testimony about a version, not about the tree. The defect was
  still made unrepresentable going forward (a chromium property test: header bands must cover
  the rightmost bar).
- Multi-.xer Mission Control: grouping keyed on `proj_short_name` — P6's Project ID, which the
  per-update copy workflow RENAMES every period (the same workflow ADR-0185 documented for
  `task_id`). **Lesson: an "identity" field must be checked against the workflow that produces
  the files — a value that is unique per EPS is by construction NOT stable across per-update
  copies.** The stable analogue of the MSPDI Title was the root PROJWBS project name all along.
- The /path data-date seat computed from model numbers landed 280 px off — the frozen columns
  re-measure after first paint (and again when fonts settle). **Lesson: seat a scroll from LIVE
  geometry (getBoundingClientRect delta) after a double animation frame + fonts.ready, never
  from layout numbers captured mid-paint.**
- `target=0` as a whole-schedule sentinel collided with a pinned contract: Project5's
  project-summary row IS UID 0, and a guard traced it expecting the summary note. **Lesson: a
  new sentinel needs the existing pins swept for real members of the sentinel's value space; the
  fix is to move the pin to a nonzero member of the same class, not to weaken it.**
- Two contract-pinned pages grew (r10: 3→4 panels; r11: path.js digest). Every count moved in a
  DELIBERATE re-baseline naming the operator ask, with the load-bearing sub-digests (the 11-line
  axis-caption block) proven unchanged. **Lesson: a pinned contract is not a prohibition on
  growth — it is a demand that growth be named**; and a new div-list chart must NOT wear
  `.chart-host` unless it wants chartframe's zoom bar.
- The differing-max-units engine test passed on FIRST RUN — the capacity formula was always
  right; every fixture just carried a uniform 1.0, so nothing could fail. **Lesson: a first-run
  green on a new test is either a true-positive twin or a vacuous pass — decide which by
  checking what the fixture SET can express, not what the assertion says.**

### 2026-08-20 (b) — a self-contained installer is a snapshot, and a green install can be 70 versions stale

- **The operator re-ran the installer they already had and got v1.0.148 instead of v1.0.218.** The
  run was green end to end — tier fit, Python found, venv re-used, converter kept, Java found, model
  ready, "DONE" — because nothing *was* wrong: an installer embeds its wheel, so it installs exactly
  the version it was built from and never consults the repo. **A file name is not a version.**
  Re-downloading over the stale file and re-running was the whole fix.
- **A one-file installer trades update-awareness for offline install, and the trade is invisible at
  the point of use.** The design is right for an air-gapped CUI tool; the missing piece is the tell.
  The banner prints the tier and not the embedded version, so the one number that would have caught
  this appears only *after* the operator has committed to the run, and `README-DISTRIBUTABLE.md` has
  no "updating an install you already have" section. A repo test already proves the built installers
  embed the CURRENT version — **nothing proves the operator is running a current installer.** Those
  are different claims, and only the first one had a guard.
- **"It ran successfully" and "it did what you wanted" are different claims** — this repo's
  green-test-that-cannot-fail defect, relocated into deployment. The diagnostic question is the same
  one QC-1 asks: *what would a WRONG outcome have looked like here?* Answer: identical, except one
  version string 25 lines up the log. When the failure mode is indistinguishable from success at the
  point of use, the tell has to be moved to where the decision is made.
- **Verify the deployed artifact, not the deployment command.** `pip show schedule-forensics` run
  against the venv's *own* python settled it in one line, both times — before the fix and after.
  Generalizes: after any install, read the version back out of the thing you installed into, and
  never accept the installer's own exit status as evidence of what it installed.

### 2026-08-20 (a) — two metrics can share a name, and the audit table knew before the operator did

- **"Same name" is not "same metric" — the Bible itself disagrees with itself by name.** The NASA
  library carries a ribbon "Hard Constraints" (must/mandatory only, no status filter) AND a DCMA
  "5. Hard Constraint" (adds the SNLT/FNLT caps). The ribbon page displayed the DCMA figure under
  the ribbon label; under the session-default Acumen-parity population that figure was 1 where
  Fuse showed 4. When a reference tool's number disagrees, FIRST ask which of the reference
  library's same-named metrics the surface claims — before debugging the arithmetic of the wrong
  one. (ADR-0429; the skill already warned: the SPI(t) audit found this exact class.)
- **A latent drift row is a loaded gun, and the audit table had already filed it.** ADR-0110
  classified this drift verbatim — "Latent: no parity impact unless a schedule carries
  SNLT/FNLT" — and every reference fixture happened to carry none that discriminate (TP3's two
  hard constraints are mandatory AND incomplete AND baselined: identical under all four candidate
  definitions). A calibration whose fixtures cannot separate two definitions certifies both; the
  operator's Starlight workbook was the first input where they part. Pair every "latent" drift
  row with a fixture that would TRIP it, at filing time.
- **A tree-wide renumber sed is a weapon.** `grep -rl ADR-0425 | sed s/0425/0428/` renumbered
  UPSTREAM files' legitimate citations — #602 had claimed ADR-0425 while this session ran.
  Caught only by reading `git status` afterwards and seeing files I never edited. Renumber MY
  files by explicit list, never by tree sweep; and fetch-before-numbering may need to run MORE
  THAN ONCE in a long session (0425 taken, then 0428 taken too; landed 0429).
- **A refutation log is a deliverable.** Six hypotheses for the Insufficient-Detail residual —
  each cheap to state, each REFUTED by one measured table against the committed pins — ended in
  an honest STOP: the oracle and the bytes contradict, and the missing artifact is the reference
  tool's own offender list for ONE cell. Enumerate-and-refute beats fitting an unfalsifiable
  rule; and "any constant in [1000, 1890] fits" is the smell that says the next hypothesis would
  be curve-fitting, not root-causing.
- **When two sources encode the same facts, the count can only prove they agree with each
  other.** Starlight's calendar carried its 112 holidays TWICE (old-style DayType-0 rows AND
  modern Exceptions) — and the importer dropped BOTH through one gate: the missing weekly
  pattern. Redundant encodings do not protect against a shared gatekeeper.
- **"Fallback to default" can be the bug even when the default is right.** The synthesized
  Mon-Fri/480 week was CORRECT for Starlight — what was wrong was throwing away the exceptions
  riding the discarded calendar. When degrading, degrade the unreadable PART, not the whole
  object.
- **A case typo cannot prove a pin whose normalizer lowercases.** The Bible-pin mutation
  "StartOnOrBEFORE" passed — legitimately, `_norm` case-folds — and only dropping a whole TERM
  went red. Match the mutation to the comparator's normalization, or the "proof" proves the
  normalizer, not the pin.

### 2026-08-18 (b) — an oracle can be blind in a way only the mutation exposes, and a "complete" series can still be missing a dimension

- **Two of my own tests passed under the exact mutation they existed to catch.** Both were written
  deliberately, both looked right, both were green — and both were worthless until run against a
  broken build. (1) The *pinning* test used a no-overlap question ("zzz qqq xyzzy") to prove the
  comparative frame survives fact selection. It does not discriminate: the block is inserted
  directly behind the pinned population facts, so it also leads the ranked tail and survives with
  or without `pinned`. The fix was a question that fills the cap with genuinely-matching facts,
  **plus a control that re-runs the selection with the pin removed and asserts the frame drops**.
  (2) The *population-scope* test probed for the finding's own title, which the route's 12-fact
  response cap trims out — so the fabricated signal was present in the evidence and absent from
  what the test read. It now probes the compact label carried by the pinned facts, **plus a
  control asserting the truncated populations really do fabricate**. Standing rule reinforced: a
  green test proves nothing until a mutation has made it red, and "I wrote it to catch X" is not
  evidence it catches X. **Run the mutation.**
- **A defect can hide behind a series that looks complete.** ADR-0392 gave the AI a per-version
  S-curve and finish series spanning all 31 loaded versions — genuinely cross-version, genuinely
  complete. It still left manipulation at N=2, because *per-version readings* and *pairwise diffs*
  are different shapes and only the first was covered. When a prior fix claims "spans every
  version", ask **which dimension** it spans; a diff dimension needs the PAIRS walked, not the
  versions read.
- **An affirmative negative is worse than silence.** The tool did not merely omit the early
  updates — it emitted *"No incomplete activity on the critical path had its duration shortened
  between v03.mpp and v04.mpp"*, scoped to 1 of 3 available comparisons and phrased as a finding.
  A reader (human or model) takes that as a verdict on the workbook. Any statement of ABSENCE must
  carry the scope it was measured over; "we did not look here" and "we looked and found nothing"
  are different results, and the second must never be printed for the first.
- **A count can be identical in both worlds while the content is wrong.** Diffing the
  target-truncated population fabricated a HIGH "13 activities deleted since the prior version"
  and simultaneously lost a real constraint signal — **5 signals before, 5 signals after**. Any
  oracle that had counted findings would have certified the bug. Compare the *set*, not the size.
- **The wheel must be rebuilt after the LAST source change, not the last one you thought was
  final.** The wheel + nine installers were regenerated, then a real defect was found in the new
  code and fixed — and the embedded wheel silently went stale against exactly those two files.
  ADR-0148's lockstep guard caught it (`pair_facts.py`, `pair_series.py` "content drifted"), which
  is precisely the incident it was written for. This is the standing "re-run the WHOLE gate after
  the LAST file change" trap wearing a different hat: **the wheel is a gate artifact, so it is
  subject to the same rule**. Sequence the close as: last source edit → statics → wheel +
  installers → full suite → commit. Rebuilding earlier is wasted work, and rebuilding later than
  the suite means the suite never saw the artifact it is certifying.
- **I wrote the defect I was fixing, into the fix.** `_series_fact` derived the version count as
  `len(steps) + 1` — right in every case any test exercised, and wrong exactly when a pair is
  uncomparable, where it rendered *"all 2 loaded version(s) were compared … every update is here"*
  over a 4-version workbook. Same shape as the affirmative negative the whole ADR exists to remove.
  Two general points. (1) **A derived count is a claim about the world and needs the same scrutiny
  as any other**; if the number can be carried rather than inferred, carry it. (2) **The tests were
  all green** — they were green because every fixture had every pair comparable, so the wrong
  formula was accidentally right everywhere it was exercised. It was found by *reading the emitted
  sentence*, which is the artifact the operator actually receives. Read the output, not only the
  assertions about the output.
- **`$PWD` is not a constant within one shell invocation.** A comparison probe did
  `cd "$MUT"` for the mutated tree, then `probe "$PWD"` for the "live" tree — by then `$PWD` was
  the worktree, so the same mutated tree was measured twice and the report said the fix did not
  work. The earlier `assert '$MUT' in schedule_forensics.__file__` discipline was what would have
  caught it, and it had been dropped from the helper. **Every measurement of "which tree" must
  re-assert which tree**, not inherit it from a variable set earlier in the same call.

### 2026-08-18 — a bounded sweep looks exhaustive, and a fix can be wrong in the direction you did not test

- **A sweep's population is part of its claim, and a bounded one under-reports by construction.**
  A dynamic coverage census flagged 25 routes with no adverse-path test. Fuzzing exactly those 25
  found **6** routes that answered 500 to a superscript in a form field. Fuzzing *every declared
  field of every route* found **12**, across 5 code sites — because routes that DO have adverse
  coverage carry the same bug in a field nobody fuzzed. The narrower sweep was not wrong about
  what it looked at; it was wrong about what it implied. This is the same shape as ADR-0418's
  "four modules" (23) and ADR-0420's "three surfaces" (eight), and it is now three-for-three:
  **when a sweep reports N, ask what it could not see before quoting N.**
- **A fix can be wrong in the direction the tests do not point.** The `isdigit()`-gated `int()`
  crash was real, and the first fix — `isascii() and isdigit()` — closed every crash and passed
  the crash sweep. It was still wrong: measured across all 788 single-character numeric code
  points it disagrees with `int()` on **650**, so Arabic-Indic digits that used to resolve would
  have silently stopped. A crash-only test cannot see a narrowing. `str.isdecimal()` disagrees on
  **zero** and is the exact predicate. **What caught it was the guard-the-guard** — an assertion
  that every probe value must be `isdigit()`-true AND make `int()` raise — which failed on `٣`
  because `int("٣") == 3`. A control written only to stop a sweep passing vacuously is what
  stopped a bad fix from shipping. Under Law 2 the near-miss was the worse bug: a crash announces
  itself, a silently narrowed parser returns a wrong answer.
- **The product is frequently its own oracle — look there before reaching for a reference export.**
  Twice in one session the codebase already contained the correct semantic while other sites
  ignored it. `/api/driving-path` pairs `a.scoped` with `a.cpm` and cites ADR-0263 in a comment,
  while `/api/ask` handed the same engine call the raw schedule; `sra_grid_save`'s local `_uid`
  helper documents *"not isdigit(), which admits values int() rejects … and would 500 the
  endpoint"* while five other sites kept the broken pattern. An internal contradiction settles
  intent without an external oracle, and it is cheaper to find than a vendor export.
- **The strongest differential is two surfaces of the same product disagreeing in one session.**
  With two files loaded and a filter on, `/api/ask` returned the engine's driving-path facts and
  `/api/ask/{name}` returned none — same session, same question. That single observation carried
  more evidential weight than any amount of reading, and it named the correct behaviour for free.
- **An entering hypothesis that is refuted is a result, not a wasted probe — provided you say so.**
  `AI-DRIVE-01` was approached expecting "the AI will cite an activity the analyst filtered away".
  That is false: a filtered-out UID is absent from the scoped CPM either way. The real behaviour
  was that *all* driving-path facts vanished, silently, including for in-scope activities. Had the
  probe been written only to confirm the hypothesis it would have returned "no defect".
- **Instrument the framework at a class method when import timing is in play.** The route census
  hooks `FastAPI.build_middleware_stack` rather than patching `create_app` by name, so it cannot
  be defeated by a test module that imported `create_app` earlier — the same per-call-site trap
  that has bitten monkeypatching here repeatedly. The companion census that wraps engine callables
  had to sweep *every loaded module holding a reference*, because `ai/driving_facts.py` binds
  `compute_driving_slack` with an import-time `from … import`; a guard that patched only the
  defining module would have been blind to the exact call that regressed, and a test now pins that.

### 2026-08-17 (e) — a row that names three surfaces may be naming three members of a class

- **"Is it wrong?" and "can it be reached?" are two measurements, and reporting one as the other
  misinforms.** IMP-01 is a real defect: an MSPDI weekday the file declares WORKING but leaves
  without usable `<WorkingTimes>` was counted as nothing by the day census and as 480 by the
  fallback four lines below, so a mixed calendar let a minority explicit day win outright — a 4 h
  Monday among four default days produced 240 min/day and displayed an 80-hour task as 20 days
  instead of 10. It is also **unreachable from the entire reference corpus**: 56 real MSPDI
  documents carry the construct zero times, because MPXJ always writes `WorkingTimes`. Both facts
  are load-bearing. "Latent" is not a softer word for "wrong", and "wrong" is not a licence to
  imply "currently producing bad numbers". State both, or the reader cannot price the fix.
- **A ledger row naming N surfaces may be naming N instances of a CLASS.** The audit filed three
  separate MIXED-POPULATION rows. A computed AST census over the view layer found the same shape in
  **eight** places — and the three that had been named were not the worst of them. The unnamed
  `_schedule_facts` builds the fact sheet the **AI is allowed to cite**, so the raw/scoped mismatch
  reached the narrative layer, not just a panel. This is the same shape as ADR-0418's "four modules
  failed, twenty-three were orphaned": when a row states a population, ask whether anyone counted
  it or merely listed what happened to surface.
- **A test that re-derives what the code SHOULD do cannot fail.** My first export assertion called
  the engine the way the route ought to have called it and compared that to itself. It passed
  against the broken route. The repair was to assert on the **shipped workbook bytes** — the
  artefact that actually leaves the tool. An oracle must be independent of the thing it judges, and
  "I recomputed it correctly" is not independence, it is a second copy of the hypothesis.
- **A red for the wrong reason is not a red.** That same repaired test then failed with
  `StopIteration` — my parser looked for "Missing logic" where the workbook writes "Missing Logic".
  Red-before-green was satisfied in letter and not in substance: the test had never once exercised
  its assertion. Only the mutation battery, reverting the fix site and watching the *assertion*
  fail, established that the check had teeth. When a new test goes red, read WHY before banking it.
- **A differential probe needs a control that is expected to MOVE.** The scope probe reported
  "STATIC" for several surfaces, which is precisely what a probe that never applied the filter also
  reports. `analysis.scoped` moving 9 → 8 in the same run is what made every STATIC verdict
  meaningful. A census of things that did not change is worthless without one thing that did.
- **`ruff format` formats Python code blocks inside MARKDOWN — an ADR can fail the gate.** CI went
  red 40 seconds in, on `ruff format --check`, pointing at
  `docs/adr/0419-...md:18` — a fenced ```python block in the ADR prose whose comments I had
  aligned by hand. Ruff reformatted the alignment away. Two lessons: the gate's reach is wider
  than `src/` and `tests/`, and **a partial gate is not a gate** — I ran `ruff check` twice after
  adding those files and never re-ran `ruff format --check`, because I had run the full statics
  block *before* writing the ADRs. Re-run the WHOLE gate after the LAST file changes, not after
  the last code change. The repo's rule already says "full gate before every commit"; I ran four
  fifths of it.
- **`| tail` masked an exit code again** — this repo's most-repeated operational trap, paid for the
  second session running. A piped web-suite run buffered to **0 bytes for 20 minutes** with no way
  to see progress or failure. Redirect to a file; never pipe a long gate.

### 2026-08-17 (d) — a count that counts the symptom, and an oracle that could not fail

- **"It only fails on CI" is a conclusion drawn from a sample of one.** Two tests failed on the
  runner and passed here, so the difference looked environmental (chromium 1194 vs 1234, which this
  container cannot even download). Instrumented and run in a LOOP, one of them failed **8 times in
  20 locally**. Before attributing a failure to an environment, run it enough times to know its
  rate in the environment you already have — a single green run is not evidence of determinism.
- **A flaky test is a race until proven otherwise, and the race is usually in the SETUP.** The
  mechanism was invisible to reasoning and obvious to a sequence probe that logged scroll events
  and tip-visibility transitions with timestamps: `TIP-SHOWN 55ms → scroll 57ms → tip-hidden 67ms`.
  `scroll_into_view_if_needed()` delivers its scroll event asynchronously (57-70ms measured), and
  the product hides tips on scroll BY DESIGN — so the test's own setup was destroying the state it
  then asserted. **Log the sequence with timestamps; do not reason about the ordering.**
- **Wait for quiescence, not for a tuned constant.** The observed delay was 57-70ms here; a
  `sleep(200)` would have passed locally and remained a coin-flip on slower hardware. Waiting until
  no scroll has fired for a quiet window is self-adjusting and says what it means.

- **A count in a ledger row may be counting the SYMPTOM, not the thing.** BROWSER-ORPHAN-01 was
  filed as "four browser test modules never run in CI". Four were the modules that FAILED; the
  modules that never RAN were **23**, holding 94 tests. The nineteen extra were invisible precisely
  because they behaved correctly-looking — they skipped. A failure is loud and a skip is silent, so
  any census built from what went red under-reports by construction. Compute the population from the
  property you actually care about (here: "does this module launch a browser?"), never from the
  subset that happened to complain.
- **An oracle that returns the same verdict in both worlds is not stale — it is blind, and it is the
  more dangerous of the two.** The histogram caption check read **1.17:1 with ADR-0331's halo
  painted and 1.17:1 with it stashed**. It had been failing a correct render, and it could not have
  detected a broken one. The tempting reading — "the halo regressed" — was wrong in a way that
  inspection could never settle: the halo's computed style was present, and the caption was legible
  to the eye at 1×. **Before repairing a failing check, run it against a deliberately broken subject
  and confirm the verdict CHANGES.** If it does not, the bug is in the instrument.
- **A screenshot's resolution is part of the measurement.** The same caption scored 1.17:1 at
  `device_scale_factor=1` and 3.07:1 at 5 — because a 3px halo occupies proportionally more pixels
  when the raster is denser. A probe run at a convenient zoom silently answers a different question
  than the test does. Match the instrument's resolution to the one under test, or the two disagree
  and the disagreement looks like a real defect.
- **Joining two populations by a non-unique key scores items against each other's evidence.** The
  same test swept captions document-wide but screenshotted only `#ssiCharts`, joining the two by
  caption TEXT — and three captions read "Finish date". One genuinely straddling caption was
  therefore reported as three failures. The repair was not a better key: probe and screenshot now
  come from the same element handle, which makes the class unrepresentable rather than fixed.
- **A mutant that never landed is not a SURVIVED verdict** (second instance; 2026-08-17 (c) had
  two). A `sed` whose `|` delimiter collided with the `\|` alternation in its own pattern applied
  nothing, and the resulting "survival" read as evidence the guard had teeth elsewhere. Confirming
  the mutation had landed took one `diff` — and the investigation it forced exposed a genuinely
  weak assertion of mine (`assert X in ci or "SKIPPED" in ci`, whose second clause is nearly
  unfalsifiable). **Print "mutation landed: True" as part of every mutant, not as an afterthought.**
- **Restoring a population is part of a repair.** My first fix for the caption test scoped its sweep
  to `#ssiCharts` and quietly dropped the measured captions from 5 to 2 — a check measuring less
  than before, wearing a passing badge. Caught only by comparing counts before and after. Any repair
  to a sweep should state its population and floor it.
- **`| tail` masks exit codes** — a standing trap in this repo, paid again: `ruff format --check .`
  was piped to `/dev/null` inside an `&&` chain, so a formatting failure surfaced as a bare
  "exited with code 1" with no diagnostic and cost a full re-run of a 6-minute browser suite.
- **Housekeeping:** Part VIII declares "newest first" and the 2026-08-17 (c) entry had been appended
  at the FILE's end instead; moved back into order below.

### 2026-08-17 (c) — a claim verified against one module; two mutants that missed their subject

- **A claim verified against ONE module is a claim about that module.** ADR-0407 justified a
  design decision by asserting what the rest of the tree does: *"`web/risks.py` builds the risk
  matrix, the ranking and the recovery plan from RISK + CONCERN only, so an OPPORTUNITY/INFO
  disclosure informs without ever becoming a threat row or a recovery action."* Every word about
  `web/risks.py` was correct. The word that cost us was **"ever"** — `ai/briefing.py` has no
  category gate, and the disclosure landed in a column literally headed **"Potential recovery"**
  quoting 20 wd on a finding whose recovery is zero by its own wording. QC-2 already says to
  scope a finding before acting on it; this is the same error made while *writing*. **When an ADR
  justifies a decision by asserting what the rest of the tree does, that assertion is a claim
  under QC-1 and needs its own check.** A two-line grep for the other consumers of
  `Category.OPPORTUNITY` would have found it in seconds. The generalisable rule: *the scope of
  your evidence is the scope of your claim — say "in `web/risks.py`", not "ever".*
- **A mutant that misses its subject proves nothing — and it happened TWICE in one session.**
  REC-01's M7 aimed at `recommendations.py` while the test it targeted asserts on `cpm.py`;
  MC-01's M5 deleted a zero-floor whose effect was invisible at the observable the test read
  (measured: `compute_cpm` does NOT clamp a negative duration — it returns
  `early_finish = -14400` — but the *successor* floors at the project start, so the focus P50 was
  identical with and without the floor). Both first reported SURVIVED. Neither was a code defect;
  both were **battery defects**, and in MC-01's case the test was genuinely one that could not
  fail — this repo's signature defect, written by the very fix that names it. **Before believing
  a SURVIVED verdict, check that the mutation and the assertion are aimed at the same thing.**
  The cheap discipline: name the file and the observable the test reads, and confirm the mutation
  touches that file and moves that observable.
- **A control the CSP kills is invisible to every test that reads markup.** The Acumen-parity
  checkbox rendered perfectly — right name, right state, right label — and did nothing, because
  `script-src 'self'` refuses inline handlers and its form had no submit button. Any markup
  assertion would have passed. Only executing the page in a browser could tell the difference.
  **For a CONTROL, the evidence is that clicking it changes something, never that it appears.**
  Corollary that shaped the fix: the repo had already built the cure (`chrome.js`, ADR-0268,
  whose header says it exists *because* the CSP forbids inline handlers) and the author reached
  for the inline handler anyway, because the delegation matched `select[...]` and the control was
  a checkbox. **A mechanism that covers less than its docstring claims invites the very bug it
  was built to prevent.**
- **A hand-maintained list of call sites is a stale list waiting to happen.** `_CPM_HOLDERS`
  named ten modules; 24 bind `compute_cpm`, the PRIMARY solve's module was missing (ADR-0297
  moved it after the list was written), and a listed module that no longer binds the name was
  skipped *in silence* by a `getattr(..., None) is not None` guard — a fail-open dressed as
  coverage. **Where a guard needs to know "everywhere X is referenced", compute it, don't list
  it.** And note which half of that is the nastier bug: the silent skip, because it made an
  incomplete list look like a maintained one.
- **A self-baseline absorbs the thing you are trying to measure.** The same test compared the
  extra views against `after_page` — so extra solves *inside* the page build landed on both sides
  and cancelled. Even a perfect holder sweep could not catch them. The finder reported the right
  fact (the list is stale) with the wrong diagnosis, and the lead re-verification found it: with
  the sweep repaired the count moved 2→4 and the test *still* passed. **When a test's expected
  value is derived from the same run it is judging, it can only detect divergence between the two
  halves — never a fault common to both.**
- **Fixing a class beats fixing a site, but only after you measure whether it IS a class.** MF-02
  was a class (many consumers of a false guard); JS-01 was not — a view-layer census proved the
  parity checkbox was the *only* inline handler in the tree. Both answers are useful; assuming
  either without the census is how a fix becomes either too narrow or too invasive.

### 2026-08-16 (b) — a fixture whose NAME contradicts its assertion is a defect wearing a badge

- `_EVM_SEEDS` carries the comment "the EXACT set of status flips it must cause — measured,
  then pinned." That is an honest description of how it was built and *precisely* why it
  could not catch MF-01: **a fixture measured from today's output pins today's output,
  correct or not.** When the verdict is wrong the fixture stops being a test and becomes the
  defect's bodyguard. Third instance in this repo (M15, the `BLOCKED` pin, now this).
- The tell was in plain sight: a fixture named **`blown`** — a cost blowout at CPI 0.54,
  spending ~2x per unit of work — asserting that its affordability index **PASSES**. *Read
  fixture names as claims and check them against their assertions;* the contradiction is
  cheaper to spot than the arithmetic.
- **Shared helpers propagate an assumption silently.** `_index()` served three indices and
  hardcoded one direction, so "higher is better" — true for two of them — was applied to the
  third by inheritance. The fix makes the caller state the direction. When a helper encodes
  a *semantic* property, that property belongs at the call site, not in the default.
- The mutation battery earned its keep by including a mutant aimed at the CONTROL (flip SPI
  to LE). A control test that is never attacked is an assumption; attacking it turned
  "SPI/CPI are unaffected" from a hope into a measurement.

### 2026-08-16 (a) — a defence-in-depth twin blinds an outcome assertion, and a suggested fix is only a hypothesis

- HOOK-02's mutation battery is the cleanest demonstration yet of a rule this repo keeps
  re-learning: **when two layers detect the same input, no end-to-end assertion can prove
  either one works.** Reverting the bash sniffer to the exact original bug left the new
  outcome test GREEN, because the python sniffer caught the same files — 3 of 4 mutants
  survived. The fix is to run one layer ALONE (a PATH carrying only git+grep) so the
  layer's death is observable. Generalise: *before trusting a battery, ask which layer
  each mutant actually exercises; a twin makes the count a lie.*
- **A proposed fix is a hypothesis and gets the same red/green treatment as a claim.** The
  finder's `--` separator was plausible, well-argued, and wrong: measured on a sandbox COPY
  of the hook before any implementation, it closed the `!`/`^` shapes and left the
  `:<stage>:<path>` shapes open. Building both candidates and running the SAME battery
  against each is what made the choice evidence rather than taste.
- **My own probe was wrong twice before it was right**, and both errors flattered a
  conclusion: `| head` swallowed the exit code, and a `git add` that silently failed made a
  never-staged file look "blocked" (and, in the other direction, made a working fix look
  broken). The test that shipped therefore ASSERTS the file reached the index — a harness
  that cannot tell "blocked" from "never staged" is a green test that cannot fail.
- **A security fix can weaken security.** Reaching for `head`/`cut`/`tr` narrowed the
  guard's no-python3 floor; the repo's existing floor test caught it within one run. When
  hardening a component, re-read what its DEGRADED mode is contracted to do.

### 2026-08-15 (e) — a mutant that cannot fail is not a mutant, and shared helpers make parity fixes small

- JCL-BR-01's battery originally planned a "fragnet consumes a cost-multiplier draw"
  mutant (drop the `ti + td > 0` guard). Working the reachability through BEFORE running
  it showed the mutant cannot redden the pin: fragnet uids are always assigned ABOVE
  every existing uid, so a fragnet's wasted draw comes LAST in the iteration and shifts
  no real task's multiplier — the cost CDF stays equal and the "kill" would have been
  vacuous. **Check a mutation's reachability the way you check a test's redness: a
  battery counts kills, and an unkillable mutant inflates the count without proving
  anything.** The replacement ("fragnet entries fabricate cost" — `budgeted_cost or
  100.0`) is the actual Law-2 threat and dies by name.
- The whole engine fix was ~60 lines because `jcl.py`'s import list IS its architecture:
  it already imported the SSI sampler, occurrence schedule, and LHS plan builders, so
  carrying branches meant importing five more helpers and mirroring two short blocks —
  never copying machinery. **When one engine must replicate another's discipline, the
  extension point is the shared-helper import list; a fix that wants to copy code is a
  fix aimed at the wrong layer.** (The equivalence pins then compare full CDFs, so any
  future drift between the mirrored blocks is loud.)
- The export was the sharpest face of the defect: ONE workbook carried SSI sheets with
  branches and JCL sheets without — two stories in a single testimony document. **When
  two engines feed one artifact, pin their input equality at the artifact's call sites**
  (the kwargs-spy test), not only at the API layer.

### 2026-08-15 (d) — enumerate the freeze surfaces before touching a frozen file, and let the category system do the semantics

- ENG-DEAD-01's blast radius was enumerated BEFORE implementing: the `/driving-path`
  byte-frozen payloads turned out to have their own reducers (safe), the Excel export's
  `_DRIVING_COLUMNS` excludes `date_driven` (so symmetry says leave it), and the ONE pin
  that would move — the r11 `PAGE_SCRIPTS` md5 freeze on path.js — was known in advance,
  so its red was a predicted re-baseline, not a surprise. **Before editing anything, ask
  what byte-freezes, censuses, or snapshot pins cover it; a freeze found by the failing
  gate costs a re-run, a freeze found in recon costs nothing.** The freeze constant
  carries its own re-baseline idiom (ADR + what moved + old→new digest) — follow it,
  never bare-swap a hash.
- The disclosure's Category choice was semantics, not taste: `web/risks.py` builds the
  matrix, ranking, and recovery plan from RISK+CONCERN only, so OPPORTUNITY/INFO is the
  one slot where a finding informs without becoming a threat row or a recovery action —
  exactly ADR-0391's "evidence, not an unsupported date", enforced by rendering
  structure. **Read how consumers bucket an enum before picking a value; the right
  constant can carry a design constraint for free — then pin it with a mutation** (M6:
  category degraded to CONCERN → caught by name).
- The blast-radius enumeration still missed one guard: a `METRIC_DICTIONARY` entry has
  THREE censuses (help↔doc sync, emitted-ids coverage, and `test_aft_formula_audit.py`'s
  every-documented-id-classified-against-the-Bible), and only two were enumerated — the
  full gate caught the third (`AUDIT and help.py are out of sync`). **When adding a
  metric id, the Bible-census Row is part of the unit** (NOT_IN_BIBLE + rationale for
  tool-specific diagnostics, the ADR-0034/0043 idiom). A targeted battery is a designed
  instrument with a designed blind spot; the whole-tree gate exists precisely for the
  guard you did not know to name.

### 2026-08-15 (c) — a whole-tree census scans itself, and an exactly-enumerated population makes a 22-file fix a one-liner

- Flipping TEST-01's xfail nearly failed on the audit module ITSELF: its explanatory
  comment contained `chromium-1194/...`, which matches the very scan it documents (the
  census rglobs every test file, its own included). r11 had already solved this — document
  the build number WITHOUT the trailing slash the regex needs. **When a census scans a
  population that includes its own module, write its prose so it cannot self-match, and
  canary-prove the flip.**
- The fix for 22 modules was one exact string replacement + one canary, because the
  population was enumerated with the audit's OWN regex first (23 matches minus the
  self-match), not a loose grep (24 matches). **The scan's regex defines the population;
  enumerate with it before designing the fix.**
- The applier asserted its old-strings verbatim and refused to run blind — cheap
  insurance that the tree hadn't drifted between recon (done read-only during a running
  gate) and application (after it).

### 2026-08-15 (b) — a guard can pin a contradiction, and a hard count in prose is a claim with a half-life

- `docs/FINAL-REPORT.md` said M15 was delivered in its header and "◻ BLOCKED" in its
  Definition of Done — and `test_docs.py` ASSERTED the word "BLOCKED", holding the
  contradiction in place through months of edits. Second paid instance of the ADR-0385
  stale-guard class. **When a document contradicts itself, check whether a test is holding
  one side down before editing either.**
- The report's "645 passed / 32 ADRs" sat as apparent present-tense fact while reality was
  4,000+/400+. **A hard count in a narrative document rots silently — date it and point at
  the live ledger (HANDOFF's Gate-at-close) instead of restating it.**
- The JCL `eac` gloss drifted exactly where prose was written from memory: it scaled the
  whole remaining budget by the duration ratio, true only at the τ=1 default. **Transcribe
  formulas from the engine and cite the lines in the ADR; a gloss whose oracle is the
  author's recollection has no oracle.**
- §6.G's locality overclaim was harmless prose until ADR-0402 made it conditionally false
  — a doc claim's truth can be REVOKED by later, correct code. The fix is the same
  conditionality the UI derives, now pinned by a test so the absolute cannot quietly return.

### 2026-08-15 (a) — read the ask's goal, not its noun; and a persistence feature makes every test a filesystem writer

- The operator asked to stop entering "the NASA API KEY everytime" — the NOUN was the key,
  but the GOAL was "it works when I click on the desktop icon." Persisting only the key
  would have left four re-arming steps per launch and missed the goal entirely. **Scope a
  fix to the stated goal; the named artifact is just where the pain surfaced.**
- ADR-0402 wrote its consent posture with an explicit "revisit only on operator ask"
  clause, naming what would flip and why. When the ask came, the flip was one clean unit
  with no re-litigation. **Deliberately-NOT-done clauses earn their keep when they name
  their own revisit condition.**
- Adding persistence turned every existing `POST /settings` test into a writer against the
  operator's real `~/.local/state` — caught before landing because the schedule cache had
  already paid for this lesson (its autouse isolation fixture was the template). **When a
  feature adds a default filesystem path, the conftest isolation ships in the same unit.**
- The credential-at-rest rule generalized cleanly: protect where the OS can (DPAPI), name
  the storage honestly where it can't (`_plain`, 0600), and on protector failure OMIT
  rather than downgrade — the mutation battery (`protector_failure_stores_plain`) pins
  that a broken protector can never silently write plaintext.

### 2026-08-14 (e) — a field 401 is a positive transport result, and a spec records what its author could see

- v1.0.202 reached the operator's NASA machine and the armed gateway probe came back
  **HTTP 401** with an empty model dropdown. The temptation is to read "could not reach"
  as network trouble; the honest reading is the opposite — DNS resolved, TLS completed,
  the gateway ANSWERED and demanded a credential. **Classify a failure by what it proves
  works, not by where it appears in the UI.** The diagnostic now teaches this (401/403 →
  "paste your key", other errors → "check your network").
- The integration was built faithfully to `APPROVED-GATEWAY-INTEGRATION.md` §1 — which
  recorded the working patch's endpoint and model env vars and nothing about auth. The
  patch worked, so an auth element existed (or auth was later enabled); either way the
  recorded spec was missing a dimension only deployment could reveal. **When documenting
  a working system, record every dimension's EXISTENCE — endpoint, model, credential,
  scheme — even when the value itself must not be written down.**
- A masked, never-echoed form field forces **blank-means-keep** POST semantics: the field
  posts blank on every ordinary re-save, so blank-clears would silently de-authenticate
  the gateway each time any unrelated setting is saved. The pairing (echo-never ↔
  blank-keeps) is a unit; adopting one without the other is a live bug.
- Proportionate battery: 8 mutants aimed at exactly the new credential properties, all
  caught by name — the 0402 rig (sandbox, canaries, md5 census) re-used as-is. A second
  unit in the same area should inherit the first unit's instrument, not rebuild it.

### 2026-08-14 (d) — a defense-in-depth twin can hide a layer's mutation, and `pkill -f` self-matches on strings the bracket trick doesn't cover

- Built 001c (ADR-0402): the approved-gateway backend, at operator direction. The mutation
  battery's round 1 exposed a real gap in my own new test: `models_probe_unrestricted`
  (the `/api/ai/models` route's allowlist check deleted) SURVIVED, because the backend
  constructor one layer down also refuses off-list endpoints and its error message
  contains the very word ("approved") the outcome assertion looked for. **The lesson: an
  outcome assertion over a defense-in-depth stack pins the STACK, not the layer — a
  mutation of any single layer is invisible while its twin holds. Pin the layer:** a
  constructor bomb (monkeypatched class whose `__init__` raises) proved the route refuses
  BEFORE construction; re-run caught the mutant 1-failed/15-passed.
- `pkill -f "[s]erve_for_pw"` still killed my own shell (exit 144): the bracket trick only
  keeps the PATTERN from matching itself, but the plain string `serve_for_pw.py` sat in
  the same command line two lines up (the `nohup python …/serve_for_pw.py` launch). **Kill
  by recorded PID (`echo $! > pidfile`), never by pattern, when the launcher and the
  killer share a command line.** Second paid instance of the render-verify skill's
  self-match warning, in a new costume.
- A dev server held across browser-drive runs reproduced OR-06 in miniature: run 1's Save
  armed the session, run 2's assertions met the leftover state. Restart the server per
  run; "always start clean" applies to instruments too.
- Playwright went into an ISOLATED venv so the main env's suite baseline stayed comparable
  to the prior close (playwright in the main env executes ~19 CI-invisible tests — the
  full-gate skill's §4 table). The measured cost was zero: the container's vendored
  chromium serves both.
- The ADR-0148 trap fired in real time and the ritual caught it: five lint fixes landed
  AFTER the first wheel build; the wheel + nine installers were rebuilt from the final
  tree and the lockstep suite re-run before commit.

### 2026-08-14 (c) — the fixture that could not fail, the diagnosis that reversed again, and spent = 0.0

Four lessons from the first JCL battery (ADR-0401), each paid for in-session:

- **A consistency oracle needs a fixture PROVEN to populate its discriminating cells.** The
  first quadrant-closure fixture failed INTACT: with the FICSM multipliers off, cost is a
  monotone function of the same driver that drives lateness, so the late-but-cheap quadrant
  was STRUCTURALLY empty — no target choice could populate it. Red-before-green caught it;
  the fix was a semantic decoupler (multipliers on) plus measured targets, and the liveness
  asserts stay in the test as the self-check. Corollary from the critic: those liveness
  preconditions rode SRAConfig's DEFAULT seed — pin the seed explicitly wherever a margin or
  population depends on the sampled shape.
- **A survivor of a narrow suite is a hypothesis, not a finding.** L13 (`sampling`
  passthrough) survived the JCL modules and died in `test_lhs.py` (nine tests by name).
  Widen the suite before declaring a blind spot — the wider run converts "unguarded" into
  "guarded elsewhere", a different fact demanding a different action.
- **A diagnosis that reversed once is not done reversing (again).** The sandbox push 403 was
  first read as a proxy body-size cap; slicing "confirmed" it by succeeding — but the real
  discriminator was a ZERO-object deletion push that also 403'd: the proxy blocks ref
  DELETIONS, and every failed push had carried `--prune`. The `| tail` exit-mask trap also
  fired mid-session ("push exit: 0" on a failed push) — the ref comparator's RED was the
  honest instrument, exactly as designed.
- **`spent = 0.0` makes any float re-association exact.** The association mutant
  (`spent + (ti + td)` → `spent + ti + td`) survived the first interior-τ closure because the
  fixture's spend was zero and `0.0 + x` carries no ulp; the killing fixture records a 0.01
  spend at values where the last ulp genuinely moves (attacker-measured recipe, lead-verified).
  A bit-identity contract is only testable where the bits can differ.

### 2026-08-14 (b) — a transcription oracle must be proven to read the SOURCE side, and a branch can move a member six years while every aggregate pin stays byte-identical

- PO-03: the Fuse-transcription guard's battery needed THREE legs — JSON value, JSON UID
  list, and a WORKBOOK-cell byte patch. The third is the one that matters: a guard that
  compares the JSON to itself (or hardcodes what the workbook "says") stays green under it.
  Mutate the artifact the oracle claims to read, not just the expectation.
- The exec_cal floor was deletable with the engine suite AND the parity gate green — while
  pulling UID 5230's early start back six years on the primary golden. `project_finish` and
  every SSI/parity pin were byte-identical. Lesson: pin the MEMBER the branch moves, not the
  aggregate; and run an ISOLATION control (delete the sibling branch → the new test must stay
  green) so the guard provably aims at the unguarded half.
- A closure population row must be TRANSPORTABLE: the raw-Unicode homograph Host header made
  httpx raise at request-build time — the test ERRORED instead of failing, which is not a
  verdict. Sweep the punycode form (`xn--lcalhost-nbh`) a browser actually sends.
- The kickoff/queue said SEC-01's "behavioural half" was missing; QC-2 re-measurement showed
  test_sec_hardening already behaviourally covers both consumers — the REAL holes were
  narrower and different (M1 sample-blindness; the M3 scheme conjunct caught by nothing).
  Re-derive the gap before building the fix, or you build the wrong module.
- The adversarial round then repeated HOOK-01's lesson on OUR OWN batteries: mutation-green
  first revisions hid eleven more findings. New named traps: a TEST CLIENT THAT FOLLOWS
  REDIRECTS CAN LAUNDER A SECURITY ASSERTION (the foreign-Host POST executed and mutated
  state; the followed redirect GET supplied the 400 the assert read — use
  follow_redirects=False when the POST's own status is the claim); A SWEEP'S HTTP METHOD IS
  PART OF ITS POPULATION (a GET-only host sweep cannot see a method-conditional bypass);
  `int(float(...))` ON AN ORACLE CELL TRUNCATES DRIFT INTO AGREEMENT (require integrality);
  A SKIPIF THAT TESTS THE WORKING TREE WHILE THE BACKSTOP READS THE GIT INDEX IS A SILENT
  DISARM (fail loudly when a tracked artifact is missing); and A DECLARED-BUT-UNASSERTED
  EXPECTED CONSTANT IS A DEAD ORACLE THAT READS LIKE A GUARD (make it load-bearing or
  delete it).

### 2026-08-14 (a) — the census flagged the guard itself: the fix would have been wedged by its own commit hook

- Widening the CUI pre-commit hook for HOOK-01 (ADR-0399), the first draft's header comment
  wrote the save-format signature verbatim — and the hook is an extension-less file, one of its
  own sniff classes. The new whole-tree census test flagged `.githooks/pre-commit` as schedule
  content: **the commit landing the fix would have been blocked by the guard it was fixing.**
  Lesson: a guard that sniffs a class of files it itself belongs to will eventually read
  itself — never write a detector's signature literal inside the detector's own file. This is
  the audit's redaction lesson ("a document that flags a disclosure must not repeat the
  disclosed literal") landing on a guard, and the census now enforces it permanently.
- A tree census needs BOTH of its controls, not either: the planted canary proves the sweep can
  go red, and the staged-count == copied-population proof stops `git add` silently dropping
  gitignored-but-tracked names (the 2026-08-13 audit's `git add -A` trap). The canary alone
  passes over a half-staged population; the count alone passes with a detector that flags
  nothing.
- A predicted mutation outcome is not a measured one. The ADR's M7 sentence was drafted saying
  the unanchored mutant would flip three rows; the measurement says ONE — `guide.md`, blocked as
  "P6 XER content" because unanchored matching hits the `ERMHDR` quoted in prose, which is
  precisely the false positive the anchoring exists to prevent. The drafted sentence was
  replaced with the measured one before commit. Writing the expected result into a document
  before running the check is exactly the shape QC-1 forbids, even when the check later passes.
- Anchoring to serialization-start is what makes covering prose-capable extensions POSSIBLE at
  all: unanchored, the `.md` sniff blocks `docs/STATE/AUDIT-2026-06-25.md` — a tracked doc —
  today (measured in the pre-change census, not argued). The guard's false-positive boundary is
  as load-bearing as its detection boundary: one wrong block on legitimate work and the guard
  gets switched off, after which it guards nothing.
- **A mutation-green guard is not an adversarially-verified guard.** After 8/8 mutations were
  caught by name, the adversarial fan-out still found FIVE in-scope defect classes — including
  a pre-existing SILENT fail-open (git C-quotes `schädule.mpp`, the escaped token matches no
  pattern and `git show` fails, so every detector was bypassed for any non-ASCII/quote/control
  filename since the guard was born). Mutations prove the tests can see the detectors;
  adversaries probe the space BETWEEN the detectors — name normalization, quoting layers,
  spec-valid variants (single-quoted xmlns), and template dialects (`{{<` is prose that starts
  with `{`). Both proofs are needed, and they are not the same proof.
- The fail-open lived in the INPUT PLUMBING, not the detectors: `git diff --name-only` output
  is an ENCODING of paths, not paths. Every detector downstream was correct and every test fed
  it clean ASCII names, so nothing ever exercised the decode boundary. When a guard consumes
  tool output, the tool's quoting/escaping layer is part of the attack surface — read raw
  (`-z` + `read -d ''`) or prove the decode.

### 2026-08-13 (h) — a diagnosis reversed twice in one hour; then the predicted collision arrived on schedule

- Closing 001b (ADR-0396 after renumbering — see below) required the wheel/installer rebuild, and the
  rebuild pinned MPXJ to `a100184d` — different from the committed `42d92dc`. First conclusion: "my pin
  is fresher and verified (`merge-base --is-ancestor` passed) — the committed one is stale." Second,
  after `a100184d --stat` showed 28 files "added" under `tools/mpxj`: "worse — the shipped v1.0.198–200
  installers reference `poi-5.5.1.jar`, which didn't exist at their pin; installs in the wild are
  broken." BOTH were wrong.
- The tell: `git show 42d92dc:tools/mpxj/lib/poi-5.5.1.jar` returned the jar's bytes. The "addition"
  was a graft artifact — `a100184d` sits in `.git/shallow`, and a shallow clone attributes the ENTIRE
  tree to its boundary commit, in `log -- <path>` AND in `--stat`. Tree hashes settled it: `42d92dc`,
  `a100184d`, `HEAD` all carry the identical `tools/mpxj` tree; the GitHub commits API (full history,
  `path=` filter) names `42d92dc` the true last touch. Nothing in the wild was ever broken.
- **Lesson 1:** in a shallow clone, `git log -1 -- <path>`, `--stat`, and `merge-base` can all agree on
  a falsehood — each was individually "verification", and each inherited the same graft blindness. The
  independent oracle (remote API / tree hashes) is what broke the loop.
- **Lesson 2:** a diagnosis that reverses under a new measurement is not finished reversing. Write down
  only what the LAST measurement proved, and say which measurement that was.
- **Lesson 3 (the fix, ADR-0397 after renumbering):** `mpxj_ref()` now refuses graft-boundary
  resolutions outright and takes `SF_MPXJ_REF` only with verified tree-identity — tree-identity beats
  ancestry because it is checkable in the very clones that lie about ancestry. Red first: the new
  installer test failed 3/3 families against the drifted build before the corrected rebuild made it
  green.
- Also (001b proper): when one claim spans six surfaces plus two exports and four translations, route
  every surface through ONE derivation (`_observed_banner`) — surfaces that derive independently WILL
  disagree, and the pre-fix router/page disagreement (router said local, page said cloud, both wrong in
  different states) proved nobody notices when they do.
- **The kickoff's warned-about ADR collision then actually happened:** this session's banner ADR and
  the parallel read-only audit (PR #585) both took **0395**; the audit merged first and owns it. Mine
  renumbered 0395→0396 (banner) and 0396→0397 (MPXJ pin) in the merge commit — renumbering IS conflict
  resolution, and `git fetch origin` before committing is what caught it. Same-day letters collided
  too ((e)/(g) on both sides): parallel sessions need MERGE-TIME reconciliation, not naming discipline.
- **DISC-01 landed while this session was in flight and explains the day's mystery:** the repo went
  PRIVATE mid-session (the operator's remediation for the audit's disclosure finding), which 404'd the
  installers' anonymous MPXJ fetch and turned PR #586's smoke legs red — an external state change that
  arrived BETWEEN my push and its CI run. The failure read like an artifact defect and was measured to
  be neither: same bytes, same pin, different repo visibility. Lesson: **a CI failure on an unchanged
  code path is a question about the environment first** — and a fix ("flip it public") that undoes a
  deliberate security remediation is not a fix; the installers had to learn an authenticated path
  instead (ADR-0398).

### 2026-08-13 (g) — an audit report is itself a disclosure surface; redact it before you commit it

- The read-only audit's own report and forward-plan named the gateway hostname and the ITAR-tagged model
  id verbatim (4 and 3 hits). Committing them would **proliferate exactly what the report's headline
  finding (DISC-01) says to stop** — a public repo already over-discloses these. Scrubbed to placeholders
  before landing; the strings already exist elsewhere, so nothing was lost. Lesson: **a document that
  flags a disclosure must not repeat the disclosed literal — your own deliverable is in scope for the
  finding.**
- A `.git`-less `git archive` sandbox mis-reports git-dependent guards (intake-manifest, precommit-blocklist)
  as failures because they shell out to `git ls-files`/`rev-parse`. Worse, `git init` + `git add -A` is NOT
  enough — `.gitignore` skips the force-committed intake, so the tracked set was 1191 not 1624 and the
  manifest guards still failed; only `git add -f 00_REFERENCE_INTAKE` reached the real set and turned all 56
  green. Lesson: **before trusting a sandbox census, prove the sandbox's tracked set equals the real repo's.**
- `xfail(strict=True)` is the clean way to LAND a validated-but-unfixed finding: the test asserts the fixed
  behaviour, xfails today (documents the defect), and a future fix makes it xpass → strict turns that into a
  failure that prompts removing the marker. Every refutation test shipped with a negative control so no green
  is vacuous.

### 2026-08-13 (f) — the guard broke itself the first time somebody followed the rule it guards

The attribution guard added a few hours earlier
(`test_docs_cite_the_rules_under_the_adr_that_decided_them`) derives the correct ADR number from
disk rather than hard-coding it — the right instinct, and the mutation battery proved it survives a
renumber. It found the defining ADR by scanning every ADR **body** for the string `QC-1`. It was
green on its own branch and green in CI.

Then `main` merged ADR-0394, which was itself written under the new rules and therefore carries a
`## Verification (QC-1)` section. Two ADRs now matched. The oracle's own ambiguity assertion fired
and the guard went **red on merge** — CI never saw it, because CI ran the PR against a base where
ADR-0394 did not yet exist.

- **An oracle that searches for a rule's NAME goes ambiguous the moment the rule is obeyed.** Every
  ADR from ADR-0394 onward mentions QC-1, because QC-1 requires them to show their verification.
  The population the oracle discriminates over was guaranteed to grow to include every future
  member. That is not a mutation someone has to introduce; it is Tuesday.
- **"Deciding" is a claim about SUBJECT, and an ADR's subject is its title.** The fix scopes the
  match to line 1. A body mention is a citation; a title is a claim of authorship. One ADR's title
  names QC-1 and always will.
- **The mutation battery said 8/8 and was still blind here.** Mutation 7 deliberately made the
  oracle ambiguous and scored the resulting failure as CAUGHT — treating "the guard refuses to
  judge" as a success. It never asked whether that state would arise *without* a mutation. A
  battery answers "does the check fire when I break things"; it does not answer "will the check
  still be true next week". **Ask what the corpus the oracle reads will look like after the next
  three commits.** The replacement battery adds a must-STAY-GREEN case (a new ADR mentioning QC-1
  in its body only) so the regression cannot come back as a passing mutation.
- **A mutation that does not land reports as a pass, and looks exactly like an escape.** My
  second battery targeted `HANDOFF.md` line 49 by number. The merge replaced that handoff
  wholesale, line 49 became unrelated prose, the `sed` matched nothing — and the run printed
  GREEN. I nearly recorded a hole in the guard that did not exist. Every mutation must now prove
  it *changed the file* (md5/diff) before its verdict is read; a no-op is reported INVALID, not
  passed. This is the sibling of the standing trap "a sweep's glob is part of its claim": **a
  mutation's target is part of its claim**, and hard-coded line numbers do not survive a merge.
  The corrected battery is 12/12 with every mutation proved to land.
- **CI green on a PR is a statement about the PR's base, not about main.** Both the conflict and
  this failure were invisible until the merge was actually performed. When a PR sits while main
  moves, merge main in and re-run before believing the badge.

### 2026-08-13 (e) — the PR that fixed a wrong ADR number left a wrong ADR number

PR #582 existed for one reason: `NEXT-SESSION-PROMPT.md` contradicted itself about which ADR the
gateway decision would be, and I fixed it (0393 → 0394). It merged. Then, re-reading the merged
file under QC-2, line 60 of that same document said the standing working rules are **ADR-0392**.
They are ADR-0393; 0392 is the unrelated Ask-panel defect fix. The wrong number was four
paragraphs from the one I had just corrected, in a sentence that named `test_standing_rules.py`
— the rules' own guard — as its evidence.

- **Fixing the instance is not fixing the class.** I read the paragraph the contradiction was
  in, corrected it, and shipped. I never asked "does this document get this number wrong
  ANYWHERE else" — which is one `grep` and would have caught it before the PR, not after the
  merge. When a defect is "a doc states a fact wrongly", the unit of repair is *every statement
  of that fact*, not the sentence someone happened to point at. Scope the finding before acting
  on it (QC-2) cuts both ways: it also means don't scope it smaller than it is.
- **QC-2 earned its keep on the author's own just-merged work.** Nothing external flagged this.
  It surfaced because "re-read what you shipped" was applied to a PR that had already gone green
  and merged, i.e. at exactly the moment it feels least necessary. Inherited claims are testimony
  — and a claim I wrote an hour ago is inherited too.
- **A guard whose oracle is a constant proves nothing about the constant.** The regression guard
  (`test_docs_cite_the_rules_under_the_adr_that_decided_them`) derives the correct number by
  finding the one ADR file on disk that defines QC-1, rather than hard-coding `0393`. The
  mutation that proves this matters is the fifth one: rename the ADR `0393-* → 0395-*` and leave
  the docs saying 0393. A hard-coded oracle sails straight through; this one goes red naming
  0395. The other seven mutations (wrong number in each of three docs, oracle deleted, oracle
  made ambiguous, sweep population emptied) all fire too — 8/8, sandbox byte-identical after
  every restore.
- **The honest guard is the mechanical subset, not the fuzzy superset.** I wanted to check every
  prose attribution and found the general version false-positives immediately (line 5 legitimately
  names 0392 while *explaining* the collision). So the guard checks only lines that name the
  rules' guard file and cite an ADR — a population it can judge without guessing — and its
  docstring states that scope outright. A guard that fires on ordinary editing gets deleted, and
  then it guards nothing.
- **My own "reserved ADR-0394" note was stale within the hour.** This entry originally said
  0394 was being held for the gateway decision, so I would not burn it on a doc fix. While CI
  ran, #583 merged and took 0394 for DoD 001a. The note was true when written and false when
  read — which is the whole argument for *never* writing a predicted ADR number down. No ADR
  for this change either way; a doc correction plus its guard is not a decision.

### 2026-08-13 (c) — a standing rule is DATA, and unpinned data is not a guarantee (ADR-0393)

The operator made two working rules mandatory. Writing them taught two things, and the second one
cost a redo.

- **A standing rule is data, and unpinned data is not a guarantee.** Yesterday's audit found that
  POLARIS's entire Law-1 locality guarantee rested on an unpinned frozenset — widening it left
  226-854 tests green. A rule written only in prose has exactly that shape: load-bearing content
  with nothing asserting it is still there, still mandatory, still un-softened. The pre-existing
  "READ EVERYTHING, ASSUME NOTHING, VERIFY EVERYTHING" had been a trailing sentence inside another
  section for months and was routinely skipped — not because anyone decided to skip it, but because
  nothing made skipping it detectable. So the rules governing every future session are now pinned by
  `tests/test_standing_rules.py` the way a security constant should have been.
- **Scope a substring assertion to the region that BINDS.** The first version of that guard checked
  the whole file for its required clauses. A mutation battery then walked straight past two real
  weakenings: deleting `sandbox` and `refute` from QC-1's binding sentence passed because both words
  survived in QC-1's own bullet list, and softening "MUST be observed to FAIL" passed because the
  bare token `fail` still matched "never failed" further down. **A global grep proves a word exists
  somewhere; it proves nothing about the sentence that carries the obligation.** Fix: slice each
  rule from its heading to the next and assert within that slice, and pin phrases (`observed to
  fail`) rather than tokens (`fail`). Same family as "a census can be exact and still not be
  membership" and "a sweep's glob is part of its claim" — three instances now, all the same root:
  **the shape of the search is part of what the search claims.**
- **"Check the next free number" means check the REMOTE.** I read `docs/adr/` on my local tree and
  took 0392. PR #580 had merged 0392 an hour earlier. The standing rule says *fetch before taking an
  ADR number, and again before committing* — I satisfied the words and missed the point, because a
  local listing answers "what did my tree have when I cloned it", not "what exists". It surfaced by
  accident: a 502 on PR creation sent me to list the repo's PRs. **A uniqueness check against a
  stale copy is not a uniqueness check** — the same shape as validating a rule with a fixture that
  rule generated. Fetch, then read.
- **Merging a parallel session is not a conflict to win.** Four state docs conflicted. Every one had
  a correct resolution that kept BOTH sessions' work — their handoff status went to the archive
  rather than the bin, both session-log entries survived in chronological order, both lessons
  entries survived newest-first, and the kickoff carries their Ask-panel guidance next to my rules.
  Taking "ours" wholesale would have silently deleted a merged session's durable record.
- **What worked: writing the guard before the thing it guards.** The red phase was not ceremony —
  it distinguished "3 assertions failed because the rules are absent" from "the file is missing and
  everything fails vacuously", which is why two of the five tests were controls that PASSED in the
  red phase. And the battery earned its keep immediately by finding a defect in the guard itself,
  which is the whole argument for QC-1 in one paragraph.

### 2026-08-13 (2) — the model was describing its evidence, and the evidence was two files

An operator loaded 31 versions, asked the AI to read the S-curve across all of them, and was told
the tool could see "only two file versions, not 31". Four lessons, and the first one is the trap.

- **A model that says "I only see two files" may be reporting a fact about its evidence.** The
  instinct — mine and the operator's — was that the loader had dropped 29 files. Measurement said
  otherwise: 31 loaded, parsed and solved, and a fact base of 23 statements in which **exactly one**
  named more than one version (a verification-procedure sentence that happens to list file names).
  Everything else came from `build_briefing` (newest version) and the manipulation/counterfactual
  facts (latest pair). The model's answer was an accurate description of its prompt. Read the prompt
  before disbelieving the answer.
- **A capability the TOOL has is not a capability the AI has.** `engine/s_curve.py` has computed
  per-version cumulative curves since the `/scurve` page shipped. Nothing routed them to the Q&A,
  and no test could notice, because every test asserted on what the fact base *contained* rather
  than on what it *lacked*. Absence has no natural assertion site — you have to go and write one.
- **Relevance ranking will drop the frame.** `relevant_facts`/`model_evidence` rank facts by
  overlap with the question and truncate at a cap. That is exactly right for evidence and exactly
  wrong for the fact that defines the *population*: a question phrased without the series facts'
  vocabulary would rank them out, and the answer would then be confidently scoped to the wrong
  universe — the original bug, reintroduced by the selector rather than by the builder. Population
  frames need pinning, not ranking.
- **Silent truncation is the defect, not the limit.** Both halves of this report are the same
  failure. The question box cut at 500 characters and said nothing; the fact base covered two
  versions and said nothing. Where a bound is genuinely needed (the 60-version render cap added
  here), the output must *state* that it elided — a truncation the reader can see is a rendering
  choice, one they cannot see is a lie by omission.
- **A "no measurement" case must not render as a zero.** A version scoped to no activities came out
  as `0% actual vs 0% planned, gap +0.0` — which reads as *exactly on plan* for a version that was
  never measured at all. The two unreadable causes (no data date, no activities in scope) also have
  to be told apart in the output, or the model conflates "we have no status date" with "the filter
  emptied this version". Law 2's "—" never 0, at the fact boundary.
- **And the near-miss that proves the discipline pays:** the new S-curve equivalence test passed on
  its first run while comparing **zero** version pairs — its synthetic data dates sat outside the
  golden project's own window, so every version was off the animated curve's axis and the comparison
  loop never executed. Only the `compared >= 2` guard inside the test caught it. A loop-based
  assertion needs a floor on its own iteration count, or "green" means "never ran".
### 2026-08-13 — a guard is only as strong as the test that pins its DATA

A seven-dimension audit with adversarial verification. Four lessons, and the first one is the most
expensive thing this project has learned about its own safety story.

- **A guard is only as strong as the test that pins its DATA.** POLARIS's entire Law-1 locality
  guarantee funnels through one frozenset, `net_guard._LOOPBACK_HOSTNAMES`. The guard suites are
  thorough about *behaviour* — they pin `8.8.8.8`, `example.com`, `10.0.0.5`, `evil.com` as rejected
  — and pin the *contents* of the allowlist nowhere. So adding one hostname to it leaves **226**
  guard/AI/air-gap/startup tests green (reproduced at **854** across a wider selection). Sampled
  negatives cannot detect a named positive; only a closure pin on the set itself can. Anywhere a
  security property reduces to a data literal, pin the literal.
- **An architecture that offers no legitimate path to a real need will get the dangerous path
  taken.** The operator had a lawful, NASA-approved requirement for a remote model. The repo's
  `cloud` option is dead (`ai/cloud.py` absent, `cloud_backend` never supplied) while the settings
  form still advertises it. The only route that actually works is widening the loopback validator —
  the single change that silently re-labels a remote host as local everywhere at once. The tool
  routed a legitimate need into its own worst failure mode. **A dead affordance is not neutral; it
  is a signpost pointing at the hack.**
- **A claim derived from CONFIG describes intent, not behaviour.** `banner_for(state.ai_config)`
  renders what was configured; `route_backend`'s Banner — the one that knows what actually resolved
  — is dead code. So the page can announce a gateway that is down, or announce local-only while data
  leaves. Any attestation a user is meant to rely on must be derived from the resolved object, not
  the requested one.
- **Verify the SCOPE of a doc-truth finding before acting on it.** An agent reported "every product
  doc states the no-egress guarantee unconditionally — the deployed instance falsifies all of them."
  The adversarial pass narrowed it correctly: nothing in *this repo* falsifies those sentences,
  because the shipped validators hold. They are false only of a **patched install**. "The docs are
  wrong" and "the docs are wrong about a modified build" demand opposite fixes — the first says
  rewrite, the second says make conditional. Running verifiers earned its keep here: they narrowed
  20 of 57 findings and refuted none, which is the signal that the finders were aggressive and the
  verification real.


### 2026-08-12 (d) — a fixture generated by a rule cannot validate that rule (ADR-0391)

The session closed ADR-0108 / DoD Band-1 item 001: the engine understated a real 21-day slip. Every
lesson below cost something today.

- **A fixture written by a rule cannot confirm that rule.** The first cut of the fix floored a
  started task at its recorded `actual_start` and reproduced TP4 v5's stored `2026-07-17` exactly —
  which felt like proof and was not. `tools/make_test_projects.py::_schedule()` does
  `t.start = st.started`: it pins started tasks at their actual dates and its own docstring claims
  that is "exactly as MS Project would". The fixture agreed because both sides shared a model. The
  operator caught this before it landed. **Check where a fixture's numbers came from before
  treating any of them as an oracle** — and prefer a marker census over an assumption: real MS
  Project exports carry `EarlyStart`/`EarlyFinish`/`TotalSlack`/`Critical` on every task and
  `Stop`/`Resume` on progressed ones; the synthetic battery carries **zero** of all of them. That
  census is now a committed guard, `tests/engine/test_fixture_provenance.py`.
- **The corroborating oracle may already be in the repo, in a doc nothing cross-references.**
  `docs/FUSE-VALIDATION.md` had recorded the operator's Acumen Fuse run for months: Fuse's finish
  for TP4 v5 is `2026-07-17`. The generator and a licensed reference tool agreed and the engine was
  the outlier — the understatement was real all along. The doc defect was not a wrong number, it
  was a **missing cross-reference**: TEST-PROJECTS.md's caveat and the old guard never pointed at
  the Fuse run, so the committed XML read as if it were itself an MS Project oracle. **Before
  concluding a claim is unsupported, grep for the artifact that would support it.**
- **An ADR's observation can be right and its diagnosis wrong.** ADR-0108 saw a real gap and named
  the data date as the cause. The mechanism was an ignored `ActualStart`; `cpm.py` never needed a
  `status_date` reference at all. Worse, ADR-0108's own headline case (EVM2) has **no actuals** —
  all six divergent activities are 0% complete, and the divergence is a sub-day duration on a
  lunch-break calendar. **Re-derive a carried finding from measurement before implementing against
  its description.** Two prior attempts implemented the description and were reverted.
- **A new disclosure needs its own channel when the existing one carries a judgement.** Routing
  floored actuals into `date_driven` would have been one line — and would have emitted "N scheduled
  dates are not supported by logic … tie these activities into the network" for 724 activities of
  ordinary reported progress. A *fact* and an *accusation* must not share a field.
- **The MPXJ shallow-clone trap stopped being theoretical.** Previously logged as "harmless so far
  — identical bytes at every candidate". Today the container clone was shallow, the pin resolved to
  `79865bc` instead of `42d92dc`, and only a diff against `origin/main`'s committed installers
  caught it. DoD item 117 (a shallow-clone guard in the build) has now cost real time; it should
  stop being deferred.
- **`| head -N` can SIGPIPE-kill a build mid-way.** Piping `build_installers.py` into `head -3`
  terminated it after three of nine files, leaving `.ps1` regenerated and `.sh`/`.command` stale —
  a *partially* rebuilt artifact set, which is worse than a failed build because it looks done.
  Never pipe a generator through `head`; redirect to a file and read that.
- **A fixture sweep's GLOB is part of its claim.** The blast-radius sweep globbed
  `tests/fixtures/**/*.xml` and silently missed every `.mspdi.xml.gz` golden — including
  `Large_Test_File`, the primary 2,126-activity reference, where the change's single largest effect
  lived (826 -> 164 disagreements). The sweep looked exhaustive and was not. Same family as "a
  sweep's population and pattern are part of its claim": **compressed and wrapped fixtures are still
  fixtures**, and a glob that cannot see them under-reports by construction.
- **Prefer the alternative you can measure over the one you can argue.** Choosing between the full
  floor and an incomplete-only floor was settled in one run: incomplete-only keeps every Fuse win
  and spares one golden, but leaves Large_Test_File at 826 -> 826, because the entire gain lives in
  the COMPLETED tasks. No amount of reasoning about "which is more principled" would have produced
  that number, and it inverted the intuition.
- **What worked:** measuring against the oracle that can actually adjudicate. Once TP4 was ruled
  out as self-confirming, the four genuine MS Project exports gave a directional signal no
  synthetic file could — **132 of 132 per-task disagreements were engine-early**. One-directional
  spread is a systematic defect; a modelling difference scatters both ways. That single number
  justified the change more than any fixture match did.


### 2026-08-12 (c) — a closure is not closed until it stops growing (ADR-0390)

Phase 4 slice 25 cut the **last page family** out of `app.py` (8,482 → 8,037): `settings`, into
`web/settings.py`, twelve names, zero forced descents. Outside the fenced `groups`, the monolith no
longer holds a page family. Four lessons, and the first two are corrections to work this repo was
already proud of.

- **The second hop is where a cut breaks.** ADR-0365's rule is "closure before cut", and three
  slices have followed it. It still under-delivered here, because the closure was taken to a fixed
  point *of the movers* and not *of the blockers*. `_settings_body` needs `_second_backend`;
  `_second_backend` needs `_BACKEND_PROBE_TTL` and `_UseMarking`, both of which are shared with a
  stayer in exactly the same shape as the three names the record had already flagged. The recorded
  price of 3 was really **5**. Cutting to the record would have produced a module that does not
  import, or a `settings` → `app` cycle. Iterate the closure until it stops growing, and say which
  hop each member arrived on.
- **A count copied forward decays even when the reasoning behind it was sound.** ADR-0389 was right
  to relabel that column *candidates* rather than *descents* — and the number inside it was still
  wrong. Relabelling a figure is not re-measuring it.
- **The monkeypatch repoint is keyed on the CALLER, not the name.** ADR-0297 named this trap
  fourteen slices ago; this is the slice where it fired at scale. 21 hits on bound names split
  **14 repoint / 7 leave alone**, and `_ollama_or_none` and `_second_backend` each appear on *both*
  sides: patched then driven through `/settings` the consumer moved, patched then driven through
  `/api/ask` it did not. A name-keyed repoint would have broken seven working tests while fixing
  fourteen broken ones. **Three of the fourteen would have passed silently**, so the non-zero case was forced
  with counting spies — app-globals 0× / settings-globals 1×, and the control is the mirror image
  on the *same name*, 1× / 0×. That symmetry is what makes a zero a measurement of the boundary
  rather than of a broken instrument.
- **Verbatim text is not always verbatim behaviour.** `_UseMarking` logs through
  `logging.getLogger(__name__)`. The line moves byte-for-byte; `__name__` is not text, so the logger
  name changed with the module. Nothing observes it, and rewriting it to a literal would trade a
  verbatim move for a hard-coded lie — so it moved as-is and is named in the ADR. Every prior slice
  treated byte-identity of the moved definitions as sufficient proof of behaviour preservation; it
  is sufficient only for code that does not read its own module identity. Grep the moved bytes for
  `__name__` / `__file__` / `__module__` / `globals()` / `sys.modules` before claiming otherwise.
- **"What has the corpus never rendered?" is now the standing first question.** Two consecutive
  slices found dark members whose real cause was a whole *class* of unrendered input — last slice a
  fully-progressed as-built, this slice a **configured AI** (every stage ran on the shipped default
  `AIConfig`, so a non-default backend, a second model, an attached launcher and any `OLLAMA_*`
  environment were all unreached). Five dark members, one cause. The `[aiconfig]` stage lit three of
  them; the remaining two are dark *by construction* (a wrapper needing a live model, a cache TTL
  that cannot change bytes) and are reported as a named gap rather than smoothed over.
- **A control whose shortfall you can explain beats a perfect one.** The positive control `_e`
  scored 29 of 31 extracted modules — and the two misses are exactly `ssi.py` and `volatility.py`,
  the two modules with no HTML. A bare 31/31 would have carried less information.
- **Predict the control, then run it.** Probe B's expectation (302) was derived from probe A's
  per-stage decomposition (29 + 7 × 39) *before* the run, on the theory that the new stage is
  structurally an ordinary loaded stage. It landed exactly, with 39 in the new stage — two
  instruments agreeing on a number neither was told.
- **A sweep's PATTERN is part of its claim, exactly as its population is — and the pre-mutation
  control is what catches it.** The first monkeypatch sweep anchored its regex on the fixture's name
  (`monkeypatch.setattr`); `test_coverage_app.py` binds `mp = monkeypatch` first, so four sites were
  invisible — all four feeding `_ai_status_note`, all four needing the repoint. Nothing in the sweep
  could have revealed that. What revealed it was the mutation battery's refusal to score anything
  until its selection is GREEN BEFOREHAND: the baseline run went red before a single mutation was
  applied. Re-swept receiver-agnostically, 17 hits → 21 and the repoint 10 → 14. Sweep on the SHAPE
  of the call, never on the name of the receiver, and never skip the pre-mutation control.
- **Do not edit an instrument while it is running.** Extending `oracle_corpus.py` mid-probe changed
  the label set under a probe that was using it. It aborted cleanly (the harness compares label
  *sets* before diffing bodies) and the run was redone against both instruments — which is how the
  before/after columns came to exist at all. The standing rule was "never measure a tree a battery
  is mutating"; it needs the mirror clause, **never mutate an instrument a measurement is using**.
- **One worktree, one actor.** Two independent measurements were pointed at the same scratchpad
  worktree — a probe that restores `app.py` from a saved copy after every render, and a verification
  agent applying a trial cut in the same tree. Each silently reverted the other: the agent wrote a
  cut `app.py`, a later `wc -l` read the uncut length, and its first-pass results ("all green, zero
  cascade") were measured against a tree it did not think it had. It caught this only because it
  bracketed the measurement with `wc -l` guards *inside the same shell invocation* — and, had it
  not, it would have reported the exact opposite of the truth. The probe was re-run in a dedicated
  worktree for the same reason. **Bracket a measurement with a cheap identity check in the same
  invocation, and never share a worktree between two things that write.**

### 2026-08-12 (b) — a rule you have written down can still be under-applied (ADR-0389)

Phase 4 slice 24 cut the last four zero-descent page families out of `app.py` (9,125 → 8,482):
`curves`, `ribbon`, `workbench`, `volatility`. The extraction was routine. Three of the lessons
were not, and one of them is about a rule this repo wrote down two dozen ADRs ago.

- **A count that reads as a verdict gets spent as one.** ADR-0351's descent rule says a symbol a
  new module needs must live *at or below* that module's layer — which permits **two** remedies:
  descend into `components.py`, or simply move into the family module, because `app.py` is the top
  layer and reaches anything through the `X as X` re-export. Only a referrer in *another extracted
  module* forces the first. Three ADRs recorded "settings: 3 descents" without ever asking which
  remedy applied. Measured this slice: all three blockers live in `app.py` itself, and an AST scan
  over all 28 extracted view modules finds **zero** references to them (positive control `_e`: 26
  modules). **The lesson:** when a column's values will be read as decisions, label it for what it
  actually holds — the walk's column now says *candidates*.
- **When a member is dark, ask what the corpus has never rendered — not what the member needs.**
  `_RIBBON_FLOAT_EXTRAS` guards the Law-2 branch that shows "—" instead of a fabricated Avg/Max
  Float when a schedule has no incomplete activities. Chasing the member would have meant one
  narrow fixture. Asking the wider question found that **every** MSPDI fixture (16) and the one
  XER has at least one activity under 100% complete: the oracle had never rendered a
  fully-progressed as-built *at all*, which is an ordinary forensic input. The new `[allcomplete]`
  stage is a **byte transform of an existing fixture** (`<PercentComplete>` → 100), not a new
  file — and it asserts its own landed count against the `<Task>` count, because a fixture with
  one task missing the element would leave the branch dark again, silently.
- **Choosing a mutation's ANCHOR is part of the mutation.** M7 exists to measure that unit tests
  do not pin moved markup. Its first anchor appeared **4×** in `ribbon.py` — a colliding anchor is
  not span-scoped. The obvious *unique* alternatives (`>Missing Logic<`, `>Merge Hotspot<`) are
  asserted by 11 and 2 test files, so either would have "scored" — and reported the exact opposite
  of what the mutation was posed to find out. Only `>Click any metric cell<` is both unique and
  unpinned; with it, unit selection exits 0 and the oracle reports 6 labels, matching the probe's
  independent per-member count.
- **A zero-asserting spy is only adjudicated by forcing the non-zero case.** The monkeypatch sweep
  hit `app_mod.compute_activity_makeup` in a test that asserts `== (0, 0, 0)`. "The caller stayed
  in `app.py`" is an argument; patching the name and driving a **cold** `/api/dashboard` to reach
  it 3× (warm 0×) is a measurement. Green would have looked identical either way.
- **A re-walk that reproduces is worth running anyway.** ADR-0388's table came back **exactly** —
  the first carried-forward table this phase to survive a re-walk unchanged. That is not a wasted
  measurement: it is the only way to know the difference between a table that is still true and a
  table nobody has checked.

### 2026-08-12 — a priced table that had been wrong for three ADRs, and a control that named a value (ADR-0388)

Phase 4 slice 23 cut `/briefing` and `/cei` out of `app.py` (9,593 → 9,125). The lessons are about
records and controls, not about the extraction.

- **A priced table is a snapshot, and snapshots decay silently.** ADR-0383's table said `briefing`
  carried three descents; ADR-0386 and ADR-0387 carried the claim forward, and the standing queue
  opened this session with "the zero-descent set is EXHAUSTED — all eight remaining families carry
  descents." Re-walked, `briefing` carries **zero**, and so do five others. Two of its supposed
  descents belong to `settings`; the third, `_active_backend`, is reached only from a **route** —
  and "a route-only referrer never forces a descent" is ADR-0378's own rule, written down, restated
  by ADR-0387, and still mis-applied to this family for three consecutive ADRs. **A rule you have
  written down is not a rule you have applied.** The only thing that caught it was rebuilding the
  measurement instead of reading the record.
- **A control that names an expected VALUE beats one that names a direction.** The rebuilt referrer
  walk failed its control twice before it passed, and both bugs produced *plausible* output:
  `ast.walk(create_app)` yields `create_app` itself, so every name inside it got one poison referrer
  and **every family priced at zero members**; and the `card` seed used `GET /card` when the route
  is `GET /card/{name}`, so that family had no seed routes — zero again. "Zero" is exactly what a
  small, clean, wrong answer looks like. A control asserting `expected (2, 140)` catches both; a
  control asserting "finds something" catches neither.
- **The ADR-0386 return-type trap fired first thing, from the trap list.** The probe's positive
  control (`_page`, which wraps every HTML page) moved zero labels and aborted the run — the marker
  injector handled `str` and `dict`, and `_page` returns an `HTMLResponse`. Knowing a trap by name
  did not prevent it; the *aborting control* did. That is the argument for controls over vigilance.
- **A mutation that does not score can be the most informative one in the battery.** Two mutations
  edited markup inside moved definitions and no unit test noticed. That is not a harness bug — it is
  a true measurement that the unit tests do not pin page markup, which is precisely why the render
  oracle exists. Re-scored against the oracle they moved 2 and 5 labels — numbers that **match the
  probe's independent per-member counts exactly**. A third mutation (a module-scope upward import)
  killed pytest at *collection*, so the layering guard never ran: louder than a named failure, but
  not the guard firing. Re-posed under `TYPE_CHECKING` it was caught by name — and that is also the
  likelier way a real upward import would arrive.
- **A doc-comment that names a FUTURE has an expiry date.** ADR-0387 split a `#:` block across two
  modules and left one half saying the twin constant "stays in `app.py` until the /briefing family
  is cut." This slice cut it. Two such sentences plus a stale import comment (which was wrong on
  both of its counts) were found by grepping the moved names — not by remembering.
- **When a member is dark for want of a render CONDITION, the condition is the missing thing** — and
  the extension is only honest if the member then moves exactly the labels the condition added.
  `_stack_not_measured` renders only when `/cei` has no scored month; a query-string variant could
  never reach it because the condition is a property of the loaded population. The new `[ceidark]`
  stage (652 → 800 labels) makes it move exactly two labels and nothing else.
- **The shallow-clone trap fired exactly as the handoff predicted**, which is the system working:
  `git log -1 -- tools/mpxj` returned the clone boundary, `git fetch --unshallow` fixed the pin to
  `42d92dc`. But it is still a documented workaround rather than a guard, and a documented
  workaround is one distracted session away from shipping wrong. It stays queued, named.

<!-- Append new dated entries ABOVE this line, newest first. Keep Parts I–VII current when a lesson generalizes. -->

### 2026-08-11 (b) — the instrument reported zero because it could not report anything else (ADR-0387)

Phase 4 slice 22 cut three page families out of the monolith (`brief`, `card`, `scorecards`) and
descended one shared name into `components.py`. The extraction itself was routine. The lesson was
not.

- **A probe whose failure mode is SILENCE cannot be sanity-checked by reading its output.** The
  pre-flight render probe scored `_brief_body` as oracle-dark. It is not dark — `/brief` renders its
  body at all four loaded stages. The harness had diffed `manifest.json`'s *values*, and the oracle
  names each body file `sha256(LABEL)[:16] + ".bin"` — **derived from the label, not the content**.
  That value is constant across every run of every tree. The comparison could not have reported a
  difference for any member, including one that changed every byte of every page. It said "0 moved"
  in exactly the voice a real discovery would use. This is the repo's most-repeated defect class —
  a green check that could never fail — and it turned up *inside the instrument built to detect it*.
- **The fix is a control that ABORTS, not one that prints.** The probe now compares body bytes, and
  a positive control runs BEFORE any finding is trusted and halts the run if it moves nothing. A
  second, independent check asserts the marker text actually reached a rendered body. Two
  instruments that can fail differently beat one that can only fail silently.
- **Check what a name is DERIVED from before you diff it.** A 16-hex filename looks
  content-addressed. This one is label-addressed. The generalisation: an identifier that *looks*
  like a digest is not evidence of one — read the function that mints it.
- **A descent is forced by a MOVER, not by sharing.** `_sources_line` is called by eight page
  routes (which never block a move — routes import downward) *and* by `_scorecards_body`. That last
  one is what forced it down into `components.py`: a view module may only import downward, so
  reaching back into `app.py` would have closed a cycle. Sharing alone is not a descent; a mover
  calling the shared name is.
- **An export's relationship to its page is per-family, and must be measured each time.** Three
  families in one slice gave three different answers: `brief` — export contributes no movers (call
  graph and render probe agree); `card` — no export route at all; `scorecards` — the export DOES
  share the page's surface, and `_scorecard_export_table` moves eight export labels. A page-only
  probe anchor would have measured that member at zero and called it dark.
- **Extending the oracle is part of the method, not a deviation.** `_parse_committed_date` was
  genuinely dark, because the route *requires* a `committed` query parameter and the corpus never
  sent one — the bare label 422s before the parser's live path runs. The answer was to add the
  render condition (one variant, corpus 648 → 652), not to write the member off as unreachable.
  Choosing the pool's own deterministic finish as the date is what made the render non-degenerate.
- **A shared doc-comment is not a movable unit.** `_BRIEF_XLSX_TITLE` sat under a `#:` block
  documenting BOTH chapter-12 export titles: *"Both name a REAL endpoint…"*. The constant's bytes
  moved verbatim, but the comment had to be split — leaving it intact would have left a false
  sentence in `app.py` and no sentence at all in `brief.py`. Verbatim extraction governs CODE;
  prose that describes a pair stops being true when the pair is broken.
- **A plausible module name is not a measurement.** This slice's own ADR first stated that
  `export_brief` re-derives through `reports/brief_tables.py`. Reading the route showed no such
  module exists on that path — it renders via `ai.brief.brief_blocks`. Caught before it landed, but
  it is the same failure as any other unverified claim, and it was *in the document whose job is to
  be the record*.
- **A durable doc nobody's ritual OWNS goes stale silently.** `docs/STATE/NEXT-SESSION-PROMPT.md`
  was EIGHT SLICES out of date — last refreshed at slice 14 / v1.0.186 / ADR-0378, while the repo
  was at slice 21 / v1.0.193 / ADR-0386. It is the file the kickoff prompt is pasted from, so this
  session was handed "resume at slice 15" for work finished five slices earlier, and only the
  auto-injected handoff caught it. The file's own header says to refresh it whenever the queue
  changes; seven consecutive sessions didn't, because nothing FAILS when it rots. The handoff has
  a drift guard (`tests/test_state_docs.py`) and never rots; this file has none and always does.
  **The docs that stay current are the ones a test fails over.**
- **Check what "normal" is before calling something slow.** The CI `test` jobs ran 61 minutes and
  I treated that as anomalous, because the kickoff prompt said "~30 min". Four consecutive prior
  runs measured 57.5 / 60.7 / 61.8 / 62.5 minutes — ~60 is the norm and the estimate was wrong by
  2×. The structural reason was available the whole time: `floor` runs the same suite WITHOUT
  coverage in 22 minutes, while `test` adds coverage instrumentation, a second pytest for the
  parity gate, mypy, bandit and pip-audit. One query against history beat three rounds of
  speculation — **a baseline is cheaper to look up than to guess at.**
- **What worked:** rebuilding the referrer walk from scratch and checking it reproduced the PREVIOUS
  slice's published numbers before trusting it on three families it had never seen. An instrument
  that agrees with a known answer has earned one unknown.

### 2026-08-10 (f) — a residual ledger is a claim, not a fact; a conditional gate can stop being a gate (ADR-0385)

- **The parity record understated the tool.** Asked for whatever most improves accuracy against
  Acumen/SSI/MS Project, the first move was to *measure* rather than to fix — and measuring found
  that both `case.json._deltas` and `docs/PARITY-REPORT.md` described an SSI driving-slack gap
  with a live `xfail` that had been CLOSED for a month. The golden directory was deleted, the test
  was deleted, and two replacement exports (`ssi_uid67` 20-UID Path-01 membership, `ssi_uid145`
  108 UIDs) were passing in the gate. **Generalizes (→ Part V):** an evidence record is written
  when a gap is real and nobody re-reads it when the gap closes. Understating fidelity is not the
  harmless direction — for a testimony artifact it volunteers a weakness that does not exist.
- **Pin the property, not the prose.** The obvious fix was to string-pin the corrected sentences.
  That catches exactly one instance. The property that generalizes is *the parity evidence may not
  cite a golden fixture that does not exist* — a path citation is an instruction to go and look,
  so historical mentions get written as bare names instead. That guard would have caught this the
  day the fixture was deleted.
- **A conditional gate is a gate that can stop being one.** `pytest -m parity` is gate-locked by
  the build contract, but eight of its 52 tests carry `needs_java` and three more carry
  `needs_mpp`/`needs_artifacts`. Hiding `java` from `PATH`: **8 skipped in 0.25 s, exit 0.** A
  green "Parity gate" badge over a run that compared nothing to Acumen or SSI. The `browser` job
  had already learned this and carries a "fail loudly if the proof silently skipped" step; Law 2's
  own gate did not. **Generalizes (→ Part IV):** every skip-conditional proof needs an assertion
  that it ran, and it must match ANY skip — enumerating skip reasons is the same mistake as
  enumerating failure modes.
- **A guard can pin a decayed statement and make the correction look like a regression.** Removing
  the false SSI row reddened a doc guard asserting `"107" in parity` — a number that existed ONLY in
  the retired rows. The cheap response is to restore the stale number and stay green. **Generalizes
  (→ Part V):** when a guard reddens on a correction, ask what the guard was actually pinning before
  assuming the change is wrong. And prefer assertions that cannot be satisfied incidentally: bare
  `"108"` is satisfied by `ADR-0108`, so the repointed guard asserts `"108 UIDs"` and was falsified
  by gutting the SSI row with the ADR references left intact.
- **A falsification that fails to fail may be the MUTATION's fault, not the guard's.** The first
  attempt changed one of several `108` occurrences and reported NOT PROVEN; the guard was fine, the
  mutation was partial. Check the mutation's own reach before concluding a guard is weak.
- **A guard can trade one silence for another.** The parity skip-guard's first version piped pytest
  into `tee`; GitHub's default `run:` shell is `bash -e` WITHOUT `pipefail`, so the step took tee's
  exit code and a genuine parity FAILURE would have passed. It replaced a bare `pytest -m parity`
  that did fail correctly — so the net effect was protection against not-running bought at the price
  of protection against failing. **Generalizes (→ Part IV):** when you REPLACE a check rather than
  add beside it, enumerate what the old one caught that the new one does not. Write the truth table:
  clean → 0, skipped → 1, failed → 1.
- **Do not fix and mask in the same change.** The tempting completion was to add `setup-java`
  beside the guard. That would have made the guard pass whether or not CI had *ever* run the
  oracles — destroying the one measurement worth having. Ship the guard alone; let CI answer.
- **The quiescence trap fired again**, exactly as the handoff warned: `pgrep -f pytest` reported a
  live suite on a tree where none was running, because the checking shell carries the string in its
  own argv. Adjudicated by scanning `/proc` for real python processes excluding self.

### 2026-08-10 (d) — a queue is a record of what was NOTICED, not of what exists (phase 4 scoping + slice 19, ADR-0383)

- **The published list being exhausted was not the file being exhausted.** ADR-0382 correctly
  reported that the phase-3 page-family list had no entries left, and asked the next session to
  re-scope before assuming a phase 4. Doing that re-scope — a structural census of `app.py` plus a
  referrer walk seeded on every route's FULL surface (page + `/api` + `/export`) — found
  **fourteen page families still in the file, worth 2,709 mover lines**, about a quarter of the
  monolith. Nothing was wrong with the old queue; it simply recorded the families someone had
  noticed. **Generalizes (→ Part IV):** before declaring a phase, a backlog or a sweep complete,
  re-derive the population from the code. A list that has been worked to the end proves the list
  is finished, never the work.
- **A closure computed over `def`s alone strands the constants the block owns.** The referrer walk
  is a call graph, so four module-level constants sitting physically inside the /risks block and
  read only by it (`_IMPACT_LABELS`, `_LIKELIHOOD_LABELS`, `_RISKS_EXPORT`, `_RISKS_XLSX_TITLE`)
  were invisible to it. What caught them was the separate free-name pass that classifies every
  name a mover references as import / constant / app-level function / app-level **assignment** —
  and, for `_RISKS_EXPORT`, extending the region by eye past the three-line `#:` doc-comment block
  that sits outside its AST span (standing trap 21). Left behind they would have failed at first
  render with a `NameError`, which is the cheap failure — but only by luck.
- **The SHAPE of a sweep can be wrong even when its pattern is right.** The dropped-import sweep
  was first run as a line-prefix regex over the diff (`^-from` / `^-import`) and reported ZERO.
  It was wrong: all three real drops (`SEVERITY_ORDER`, `Category`, `Finding`) came out of a
  *parenthesized* `from … import (…)` block, where a removed name is the line `-    Category,` and
  matches no import-prefix pattern. An independent AST comparison of the two trees' import **sets**
  found them. ADR-0378's lesson was "sweep by bare NAME, not a module-qualified regex"; this is the
  same failure one level up. **Generalizes (→ Part V):** when a sweep answers a question about
  program structure (imports, calls, bindings), run it over the structure — a diff is a rendering,
  and rendering-shaped patterns miss whatever the renderer chose to nest.
- **What the instrument returned.** ADR-0382 committed the render oracle one session before a cold
  container needed it, and it rebuilt the inherited fingerprint (648 labels, `[empty]` 60
  `{200:41,400:17,422:2}`, four loaded stages of 147) with zero prose archaeology — the first
  cold-start test of that decision, passed. Slice 19 then ran clean on it: probe 8/8 render-proven
  with zero dark members, 648/648 byte-identical pristine vs cut, 8/8 falsified in the new
  location with exact label lists, multiset 59 added / 0 removed, battery 6/6 named.
- **Also:** the prefix undercounted this family 2.27× by lines and 4.0× by names — `_risk_matrix`,
  `_risk_ranking`, `_finding_card`, `_finding_quant`, `_risk_band` and `_wd` carry no `risks`
  prefix. The prefix stays a finder; the walk stays the definition.

### 2026-08-10 (c) — committing the instrument is what found the rot in it (phase 3 slice 18, ADR-0382)

- **The fix for a decaying oracle is a file, not a better ADR.** ADR-0381 measured the decay
  (648 -> 592 rebuilding from prose in a fresh container) and named the cure; this session applied
  it. The corpus now lives in `tests/web/oracle_corpus.py` + a committed 648-line label list + four
  guards. The half derived from `app.routes` was always self-healing; the hand-authored half was
  always the casualty. Nine slices re-derived it and each rebuild could only recover what the prose
  pinned.
- **The act of writing it down is what exposed the defects — prose hid them.** SIX of twelve
  variants reconstructed from ADR prose were **decoration**: FastAPI silently ignores an undeclared
  query parameter, so `/evolution?view=tiers`, `/resources?field=Status`, `/path?target=22`,
  `/api/sra/grid` and `/sra/ssi/save` rendered byte-identical to their bare labels and reached no
  new code at all. They would have padded the count while covering nothing. **Check a hand-authored
  oracle label against the route SIGNATURE, never against an ADR's description of it** — and guard
  it, which this slice now does.
- **A normalizer can be right and still incomplete.** The launch token is described in the recipe as
  `{hex16}.{wipe_gen}`, which is true — but it has TWO spellings, the page's `<meta name=sf-launch>`
  and `/api/whoami`'s `"launch_token"` JSON key. Pinning one left five labels flapping. Adjudicating
  by payload diff before touching the harness (the standing rule) turned a "flaky oracle" into a
  one-line pattern fix.
- **Ending a zero-finding streak is a result, not a regression.** Sixteen consecutive slices
  reported "0 dropped imports"; the seventeenth found three (`compute_net_finish_impact`,
  `diff_versions`, `trend_across_versions`) because this family was app.py's LAST consumer of them.
  A streak measures the code met so far, not the sweep's redundancy. The adjudication that made it
  safe was AST + alias-agnostic with a 184-file positive control — "zero readers" is only a
  measurement when the sweep is proven to run.
- **A filter that flags nearly everything has not swept.** The first source-text pass used
  `__file__` as a detector and called 178 files "source-text readers", producing 665 candidate
  literals that were words like "project" and "critical". Almost every test uses `__file__` to find
  fixtures. Demanding a genuine view-source idiom (`getsource` / `<module>.__file__` /
  `with_name("*.py")` / a literal `"app.py"`) *beside* a real read call cut it to 6 readers and 0
  repoints. Widening a detector (ADR-0381) and narrowing its filter are both required; only one was
  learned last time.
- **The named-failure rule's own instrument needs the same scepticism as the code under it.** The
  mutation runner parsed pytest's `FAILED <nodeid>` line with `split(" ")[0]` — the literal word
  `FAILED` — so the first falsification reported NOT PROVEN against a guard that had failed exactly
  as designed. Had the script not asserted its own expectation, the session would have "learned"
  that a working guard was dead.
- **`python -m pytest` and a bare `pytest` do not share a `sys.path`, and CI runs the bare one.**
  A new guard imported its helper as `from tests.web.oracle_corpus import ...`. That resolves only
  because `python -m pytest` prepends the CWD; a bare `pytest` does not, so the module was fine
  across a 3569-test local run and died in COLLECTION on three CI jobs at once (floor, test 3.11,
  test 3.13) with `ModuleNotFoundError: No module named 'tests'`. `tests/` is not a package. The
  repo already had the answer in the sibling guard — `spec_from_file_location`, the same idiom
  `test_intake_manifest.py` uses for `tools/`; the failing spelling was the ONLY `from tests.`
  import in the tree, which is the tell. **Reproduce CI's path with `PYTHONSAFEPATH=1 python -m
  pytest`** — it suppresses exactly the CWD prepend that hides this class of defect, and
  `--collect-only` under it sweeps the whole tree in 8 seconds. Do not reach for a bare `pytest`
  to reproduce it: like ruff, a second `pytest` lives on PATH belonging to another interpreter,
  and it fails on an unrelated `conftest` import instead.
- **Measured, not assumed, is cheap when you already have the AST.** The claim "the export route
  contributes no movers" was settled by computing `export_compare`'s app-level callee set (empty),
  not by reading it. Same for "no shared name forces a descent" — every referrer resolved to the
  route, which imports downward.

### 2026-08-10 (b) — an instrument that lives in the scratchpad is re-derived, not inherited (phase 3 slice 17, ADR-0381)

- **The oracle did not survive the container, and nine slices never noticed.** Every slice since
  ADR-0372 has "inherited" a 648-label route oracle that exists only as prose in the ADRs plus a
  harness in a scratchpad directory a fresh container does not have. Rebuilt from the route
  surface this session, the *mechanically derived* part reproduced on the nose — `[empty]` 60
  `{200:41,400:17,422:2}`, the 60 parameterless GETs, the `404:4` per loaded stage ADR-0379
  repaired — and the ~14 hand-authored variant labels per loaded stage did not, because the ADRs
  name a few in passing and record **none** of their URLs. Corpus: 592, not 648.
- **The generalisable shape:** the parts of an instrument that were added *because they were hard
  to reach* are exactly the parts a rebuild cannot recover. Derived coverage heals itself;
  hand-authored coverage decays. Any harness whose result is quoted in a decision record has to
  live in the repo — as a fixture or a script, not as a paragraph describing one.
- **Not padding the number back was the call.** Inventing 56 replacement labels would have
  produced a corpus with the published *count* and different *content*, which every future slice
  would then compare against. A smaller honest corpus with its scope stated beats a familiar
  number that no longer means what it says (ADR-0377's rule, applied to the corpus itself).
- **Check the shadowing order in any origin resolver.** The closure harness reported
  `_what_drives_header` as sharing the name `analysis` with an outer binding — it was the
  function's own **parameter**, flagged because the resolver consulted the nested-scope table
  before the local one. Caught before it reached a finding, but a phantom shared name costs a
  whole descent argument, and the failure mode is silent.
- **A sweep's blind spot is often already written down in the code it sweeps.** The first
  source-text pass detected readers by path literal only — precisely the gap
  `test_gantt_find_coverage.py` documents in its own comment (a guard reaching source via
  `app_module.__file__` was invisible to a `grep -rln 'app\.py' tests/` sweep). Re-run with three
  detectors it found 203 readers and zero moved literals. *Read the comments in the files a sweep
  targets before trusting the sweep.*
- **A route's URL does not assign it to a family.** `/export/{fmt}/path/{name}` renders the
  *driving* trace; it contributed no movers to the /path cut. Membership is the referrer walk,
  not the path string — the same lesson the prefix census keeps teaching, one level up.


### 2026-08-10 — a census miss is a warning about the ORACLE (phase 3 slice 16, ADR-0380)

- Cut the /scurve family into `web/scurve.py` (7 movers, app.py 11,095 -> 10,871). The prefix
  census said 6 names / 212 lines; the referrer walk said 7 / 222. The extra name,
  `_pair_criteria`, is reachable only from `/api/scurve` and carries no `_scurve` prefix.
- **The lesson that generalises.** That same member was ALSO invisible to the inherited
  644-label oracle — for a completely different reason: no inherited label supplies the `cf`/`cv`
  query params, so it did no work on any of the 648 renders. Two independent instruments (a name
  finder and a render oracle), two independent causes, ONE member. That is not coincidence: both
  blindnesses follow from the same root — the member sits off the obvious path. **So when the
  cheap instrument misses something, treat it as a warning about the expensive one.** Had the
  walk not found it, the slice would have shipped with a clean 648/648 byte-identity and a silent
  dark reading, and nothing downstream would have complained.
- **Mutate by OFFSET, not by PERMUTATION.** `_scurve_status_point` first probed 3/4 — `[target]`
  did not move. Adjudicated by payload before touching anything: under the target scope the page
  renders 100% finished against 100% planned, and the anchor was a *swap* of `(actual, planned)`.
  A permutation applied to equal values is the identity. Re-run with an additive marker
  (`actual + 11.0`) it reads 4/4. A swap/reorder mutation reads dark exactly where the values
  coincide — which is precisely where a scoped or fully-progressed population puts them. The
  mutation must have no fixed points on the data the oracle actually renders.
- **Zero precedent is evidence.** `_CF_QUERY`/`_CV_QUERY` looked movable (S-curve-specific by
  their own doc-comment) but are FastAPI `Query` singletons used only as route-signature
  defaults. Checking mechanically rather than from memory — 220 already-extracted names across 15
  slices, not one route-signature default among them — turned a judgement call into a decision.
  Route plumbing stays with the routes; presentation moves.
- **A probe that DISABLES a member can trip the oracle's own render-condition guard.** The first
  `_pair_criteria` mutation emptied the criteria list, which collapsed the filtered payload onto
  the unfiltered one and fired the guard that exists to prove the condition is live. Mutating the
  VALUE the member produces instead keeps the guard meaningful during every probe run — and the
  guard firing was itself evidence the label genuinely depends on the member.


### 2026-08-09 (f) — an oracle can be BLIND to a whole family; a positive control that cannot see the pattern it certifies

- **The instrument, not the code, was the finding.** Slice 15's pre-flight probe reported **all
  four** /resources movers as dark — 0 labels moved each. Four dark members in one family is not a
  credible product reading, so it was adjudicated by payload before anything was changed: the
  five-snapshot TP4 pool carries **zero `<Assignment>`, zero `<Resource>`, zero `<Work>`**
  elements, so `_who_is_overloaded_header` returns `""` and `_resources_body` takes its no-loading
  branch. The population every slice since ADR-0372 has rendered **cannot exercise this family at
  all**. The lesson generalizes past ADR-0374/0375 ("a render-conditional member needs its
  condition in the oracle"): it is not always ONE conditional member — an entire family can be
  invisible, and **a blind instrument reports blindness as innocence**. *Before recording a member
  dark, prove the oracle CAN render it.*
- **Extend the oracle; never re-base it.** The fix added a fifth stage (`[resloaded]`, the
  project2_5 goldens: 164/165 assignments over 33 resources) with the render condition asserted
  before the stage is measured. The inherited 498 labels were left byte-for-byte alone — which is
  precisely what let ADR-0377's published fingerprint keep acting as a self-check on the new
  harness. Swapping the population instead would have silently re-based every future slice's
  reference and destroyed the only independent check available.
- **A positive control proves the sweep RUNS; only a control that exercises the sweep's own
  weakness proves its PATTERN.** ADR-0378 paid for "sweep by bare NAME, not by a module-qualified
  regex". This session hit the next layer: the monkeypatch sweep was a *line* regex, and it
  returned **zero on ADR-0378's own control name** — because `monkeypatch.setattr(` calls wrap
  across lines, putting the module and attribute on the following line. No alias fix would have
  helped. Replaced with an **AST sweep** (188 setattr calls across `tests/`, control reproduced,
  one real hit). **Prefer a parser to a regex whenever the thing being matched is syntax.**
- The same sweep's alias census is the quantitative case for the bare-name rule: `mpp_mpxj` 23 ·
  `launcher` 18 · **`appmod` 18** · **`app_module` 15** · `state_module` 9 · `state_mod` 6 ·
  **`app_mod` 3**. Three distinct aliases for `web.app`, and the "dominant idiom" the earlier
  sweep was aimed at is only the **third** most common.
- **The behaviour seed can surface an entry point the prefix cannot.** Seeding the closure from
  routes found `export_resource_drill` (`/export/{fmt}/resource-drill`) — the click-through Excel
  export behind one loading bar, unreachable by any `_resource*` name sweep. It was also the only
  reason the closure exceeded the census, and it forced (and lost) the descent question: it pulls
  `_cell`, which no mover touches, so ADR-0378's route-only-referrer rule kept it in place.
- The one monkeypatch hit was the **ADR-0297 phase-1 trap live again** — a spy patching
  `app_mod.compute_resource_loading` to drive the page's zero-over-allocation branch. Repointed to
  `web.resources` and proven load-bearing by reverting the target (fails exactly the named test).
  That trap has now fired in three separate slices; it is a permanent cost of the split, not a
  one-off.

### 2026-08-09 (e) — a census can be exact and still not be the definition; a quiescence guard can match its own shell

- Slice 14 (the /performance family) is the FIRST phase-3 closure to land census-exact: 4 names /
  326 ast lines by prefix, the identical 4 / 326 by referrer walk (1.00×, against a 3.6× worst
  case). Tempting conclusion: the census is trustworthy now. Wrong conclusion — it agreed only
  because ADR-0375's ruling-lag finding had already been hand-folded into the queue. **The walk
  stays the definition; a census that agrees is a finder that got lucky.**
- The five-slice "the export route contributes NO movers" streak ended: `export_performance` reads
  `_performance_data`. That changed what a probe anchor has to reach — the first anchor rode the
  TableSet title, which reaches the page and the DOCX body but NOT xlsx sheet content, so a
  9-label member measured 6. A second, on a quad row value, measured 9. **When a member feeds an
  export, anchor the probe on what the export's own tables render, not on the page.** ADR-0373's
  stronger-anchor round is not just for 0-move members.
- A shared name does NOT automatically force a descent. `_sources_line` is referred to by seven
  routes and `_scorecards_body`, but by no mover — it enters the closure through the family's own
  route body, and routes live in `create_app`, which imports downward and stays. **Adjudicate a
  shared name by WHO refers to it, not by how many.**
- The multiset diff's "never measure a tree a battery is mutating" guard was `pgrep -f pytest`. It
  fired on a provably clean tree: the shell running the check carries the heredoc — including the
  word `pytest` — in its own argv, and the `[p]ytest` bracket trick fails for the same reason. Fixed
  by scanning `/proc` for python processes excluding this pid. **A self-referential guard is worse
  than no guard: it cries wolf on a clean tree, and the natural "fix" is to delete it.** Adjudicate
  the match before touching the guard.
- **The dropped-import sweep reported "0 readers" and was WRONG.** `ruff --fix` dropped five
  now-unused engine imports from app.py; the sweep asked who reads them through `web.app` as a
  regex over `app_mod.<name>` — the repo's dominant alias. Two tests spell it `app_module` and
  patch `app_module.work_to_go_census` to spy on the P3 memo. The sweep returned zero **with its
  positive control (182 files) live**, which is indistinguishable from a clean result; the full
  suite caught it. Two lessons: **sweep by the BARE NAME, never by a module-qualified expression**
  (the name is the only invariant — aliases, `getattr` and re-exports all defeat a qualified
  regex); and **a positive control proves the sweep RUNS, not that its PATTERN is right** —
  ADR-0353's rule is necessary, not sufficient, unless the control exercises the same pattern the
  sweep depends on.
- The fix was the ADR-0297 phase-1 trap again (patch the module whose code CALLS the function, not
  the one that re-exports it). Both spies were repointed to `web/performance.py` and then **proven
  load-bearing**: reverting the patch target to `app_module` fails exactly those two tests, so
  neither passes vacuously. **A repoint is a code change and owes the same prove-able-to-fail
  round as a new test** — a rename that passes either way is a test that has quietly stopped
  testing.
- The published oracle fingerprint paid for itself twice in one session: it caught that the export
  fmts are xlsx/docx (not csv) and that `{name}` keys drop the `.xml`, both BEFORE any byte-identity
  claim. **A recipe worth writing down is one a fresh harness can be re-derived from.**

### 2026-08-09 (d) — a fingerprint is only as good as its stated scope; a silent normalizer is a flap factory

- Slice 13 (the /evm family) rebuilt the 498-label oracle and the fingerprint check read 69
  where ADR-0375/0376 said 88. The adjudicate-before-use rule fired exactly as designed — and
  the payload-level answer was that the POPULATION was identical: the 88 spans ALL FOUR stages
  (the seventeen 400s are [empty]-stage no-schedule guards), while the prior ADRs' prose said
  "the three loaded stages" (which measure 69 = 12×404 + 57×422, ADR-0374's own number).
  **The lesson: a population fingerprint must carry its stage-scope with it — a right number
  compared at the wrong scope false-alarms every time, and an unstated scope converts a
  five-second check into an adjudication round.** ADR-0377 pins both numbers.
- The first determinism pass flapped 4 whoami labels. Payload diff: `pid` only — the pid
  normalizer's JSON parse was dying on a non-UTF-8 token placeholder and `except: pass`
  swallowed it. A normalizer that can fail silently is itself a flap factory; the fix was an
  ASCII placeholder, and the flap was adjudicated by payload BEFORE touching the harness.
- The route enumeration undercounted the parameterless-GET class at 59 because an
  isinstance(APIRoute) filter skips `/openapi.json` (a plain starlette Route). "Pages AND
  APIs, no silent caps" includes it. Enumerate by method + path, never by route class.
- The descent's pre-flight probe moved /groups × 3 states on top of the /evm labels — the
  first time a descent's SECOND family was render-proven in the same probe that proved the
  first. A mover+stayer adjudication that can be probe-proven should be: the closure names
  the referrer, the probe proves it executes.
- The prefix undercount was mild this time (299 → 343, 1.15×) — but both unprefixed members
  (`_threshold_legend`, `_metric_scorecard_table`) were exactly the shapes the census cannot
  see. The referrer walk stays the definition even on a nearly census-exact family.

### 2026-08-09 (c) — a closure can run 3.6× its prefix; never measure a tree a battery is mutating

- Slice 12 opened on "analysis 356" and the referrer walk returned **26 names / 1,275 lines** —
  the page's twelve panels, six DCMA builders and two constants carry no `_analysis` prefix, so
  the prefix census saw three names where the family had twenty-six. Largest undercount ratio of
  the split so far (sra was 2.1×). The census number sizes the QUEUE; only the closure sizes the
  CUT.
- The first multiset diff was measured WHILE the falsification battery held one member mutated —
  and the diff itself carried the battery's `PRB12X` marker line as an "added" line. The standing
  "never mutate a running suite's tree" trap has a reverse form: **never MEASURE a tree a battery
  is mutating**. Re-measured after md5-verifying the tree against the post-cut snapshots; only
  the clean figure (100 added / 3 removed) was reported anywhere.
- The monkeypatch sweep's adjudication list GREW: `app_mod.compute_activity_makeup` joined the
  standing `non_summary` hit because analysis.py now binds a name the ADR-0291 projection-memo
  spies patch. Both spy /api/dashboard through app.py's own binding (the test renders no
  /analysis page), so the patch's reach is intact — but a future slice that moves the DASHBOARD
  family must repoint those spies to the module whose code calls them.
- The 4xx histogram doubled as a population fingerprint: this slice's rebuilt oracle rendered
  **88** loaded-stage 4xx labels — exactly ADR-0375's post-title-strip count — which proved the
  title-stripped pool re-formed the same population without re-deriving the grouping by hand.
  Cheap, and worth checking FIRST on every future oracle rebuild.

### 2026-08-09 (b) — a census family can be a phantom; the oracle's fixture population is a render condition

- Slice 11 opened on the queue's "what 289" and found NO family there: `_what_drives_header` →
  /path, `_what_changed_header` → /compare, `_what_could_go_wrong_header` → /sra. The "how" and
  "where" censuses dissolved the same way — seven misfiled members across three question-word
  censuses. The prefix census groups by the first word of a NAME; chapter headers are named for
  their QUESTION, not their page. Only the referrer walk assigns membership.
- Two of the seven belonged to families already cut (slices 3 and 9 predate ADR-0374's header
  ruling); they moved retroactively to sra.py/evolution.py this slice. The other five STAY until
  their families' slices — a header must not invent its family's module.
- The oracle's first shape manufactured a false dark: the five TP4 snapshots carry five distinct
  `<Title>`s, so they formed five one-version projects, the ADR-0258 active population was v5
  alone, and every multi-version page rendered its "load two versions" placeholder —
  `_how_stable_header` probed 0 moved with the member fully reachable. Payload adjudication (the
  saved body held the placeholder) caught it BEFORE a wasted stronger-anchor round. Fix: strip
  `<Title>` on upload so the snapshots join the untitled pool as one five-version population —
  4xx labels fell 133 → 88, widening the render surface for every future slice.
- The lesson pairs with ADR-0374's: read the member's render condition off the ROUTE, and read
  the population off the FIXTURES. A byte-stable oracle full of placeholders is deterministic
  and nearly blind.

### 2026-08-09 — the prefix census can file a member under the wrong FAMILY; a render-conditional member needs its condition in the oracle

- Slice 10's closure walk found `_where_it_lands_header` (77 lines) in the /forecast family —
  its sole referrer is `forecast_view`, and it is chapter 09's ("Where it lands") header. The
  prefix census had filed those 77 lines under the **where** family ("where 235"), which
  re-prices to 158 once the closure claims the member. Prior slices proved the prefix
  UNDERCOUNTS a family (the finder-vs-definition lesson); this is the sharper failure mode:
  the prefix can put a member in the WRONG family entirely, because a name's leading word is
  not its referrer graph. Lesson: the census numbers are finders for SIZING, never membership
  — only the closure's referrer walk assigns a member to a family.
- `_group_rollup_panel` renders ONLY when a group field is chosen (`… if group_field else ""`
  in the route) — a parameterless-GET oracle can never light it, however wide. The [grouped]
  variants (/forecast + /evm ?group_field=Resource + both field-forecast exports) were added
  at oracle-DESIGN time because the route source showed the condition, so the pre-flight
  probe measured 1 real move instead of reporting a false dark and burning a
  stronger-anchor round. Lesson: read each member's render CONDITION off the route before
  building the oracle, and give every conditional member a label that satisfies its
  condition — the slice-9 lesson ("aim at work that can move") generalizes to "aim at
  states that can render".
- The full-suite run started before the installer rebuild honestly failed the lockstep
  family (the committed installers still embedded the v1.0.181 wheel while src/ had moved).
  Not a defect — a sequencing cost: the informative run validates the code, but the
  reportable claim needs bump → build → docs → THEN the one full suite on the final tree.
  Lesson: the lockstep guard makes "rebuild the installers" a PREREQUISITE of the final
  suite run, not a follow-up — schedule it before the run whose counts will be quoted.
- The slice itself was the recipe running clean end-to-end: zero oracle-dark members (the
  conditional-label design above), zero reader repoints (verified, not assumed — the moved
  text carries no _TS_CAPTION_MARK/data-ts-caption/drilldown.js), 54/0 multiset, 9/9 EXACT
  falsification, 6/6 named battery with the in-body mutation shapes applied from ADR-0373
  rather than re-derived. Five families remain: what 289 · portfolio 253 · evm 239 ·
  how 214 · where 158.

### 2026-08-08 (e) — a crafted payload aimed at completed tasks measures history, not reach; patch the patcher with landed-count discipline

- The sra slice's crafted v4 setup payload (slice-7's sequences, returning per ADR-0365)
  aimed its factors/bcwc/risk/branch at UIDs 12–15 — tasks the TP4 v5 snapshot has
  COMPLETED. ADR-0308's own rule ("finished work cannot be delayed") made every risk inert:
  the focus finish never moved, the S-curve collapsed to one point, the OAT sweep was
  all-zero — and `_sra_chart_scurve` / `_sra_chart_tornado` probed 0 moved labels TWICE
  (the second probe with stronger anchors — chart titles, not colors — is what separated
  *weak anchor* from *genuinely unreachable*). Re-aimed at the live critical chain (factor
  on 22, bcwc on 23, override on 24, risk→22, branch across the real 22→24 FS tie,
  conditional plans across 24→25, focus = project finish), both chart builders lit at
  `[v4] DOCX sra`. Lesson: a crafted oracle payload must target INCOMPLETE, finish-moving
  work on the live critical chain — and a 0-move probe is believed dark only after a
  second, stronger anchor also moves nothing.
- The mutation battery's own patch script betrayed it: reshaping mutation 2 (the deferred
  upward import) was first applied with an unanchored heredoc string-replace that MISSED
  silently — the battery re-ran and reproduced the old two-failure result verbatim, which
  briefly read as "the reshape didn't help" when in fact the reshape never landed. An
  exact-match edit that fails loudly on no-match found it immediately. Lesson: the
  landed-count discipline applies to the HARNESS scripts too — patch the patcher with
  tools that refuse to no-op.
- Mutation 2's FIRST shape was itself a finding: wrapping the upward import in a NEW
  top-level def drew TWO named failures — the layering test AND the re-export guard (a
  name `sra.py` defines that `app.py` does not re-export). The contract's tests overlap
  defensively; recorded in ADR-0373 as a true positive, then reshaped in-body for the
  clean single-name proof.
- Census mechanics that paid off: constants carry `#:` doc-comment blocks the ast span
  cannot see — five regions were extended by eye before any byte moved, and the
  per-region byte-identity assert then covered comment + code together. And the closure
  again out-measured the prefix (32 names/1,756 lines vs 13/847) — ADR-0365's "the prefix
  is a finder, the closure is the definition", third confirmation.

### 2026-08-08 (d) — an oracle label that reports the machine is weather; stability observed n times is not determinism

- The mission slice's falsification run moved FOUR oracle labels where the pre-flight said
  three. The fourth was `/api/system` — payload-diffed to exactly one key, `memory.percent`
  4.6→4.7. The endpoint serves LIVE host telemetry; it had been byte-stable across three
  full renders by luck (1-dp rounding) and crossed the boundary mid-battery. A mutation in
  `mission.py` cannot change the machine's memory — the env-defect masquerade, caught by
  diffing the payload instead of believing the label. Lesson: normalize telemetry VALUES
  (keep the shape) BEFORE the first byte-identity claim, and adjudicate every unexpected
  mover by payload diff before believing a dependency exists.
- The oracle harness hung silently for 5+ minutes on its first run: its repo-root walk-up
  started from the SCRATCHPAD (outside the repo), and `Path('/').parent == Path('/')` loops
  forever. A session harness should hardcode the root; any walk-up must fail loudly at `/`.
- The good news case: the re-measured census EQUALLED the closure for the first time
  (mission 304 = one function, 0 descents, multiset 28 added / 0 removed — nothing
  narrowed). The prefix census is a fine finder when the family is one function; the
  closure check cost minutes and stays owed every slice.
- The battery's two sentinel mutations (em-dash, drilldown double-load) are the
  true-positive proof the WIDENED guards read the new module — without this slice's tuple
  edits both would have passed silently. Seventh and eighth consecutive live catches for
  the enumeration guard.
- Two in-session catches of our own standing rules, recorded as paid-for: (1) the handoff
  rotation + ADR landed while the full suite was RUNNING — trap 12 says docs included, and
  the drift guard duly failed mid-rotation inside that run (code was final pre-suite, so
  code results stand; the state-docs module was re-run green on the final tree). Sequence
  the close: docs first OR suite first, never interleaved. (2) A session-log draft wrote
  "state-docs guard 10/10" before the run existed — the module has FIVE tests; wc-decides
  caught it pre-commit. A count you have not read from a run output is a prediction, and
  predictions do not belong in the log.

### 2026-08-08 (c) — a "queued exposure class" is a census, not a list; and an anchored computation can make a truncation harmless

- ADR-0370's queue named four exposure sites; the caller-by-caller census found TEN (the
  mission export's evolution tables, the briefing's section 3.1, the brief's two pair
  questions and both whatif exports were never named). When a fix separates two meanings of
  one knob, enumerate EVERY caller of the old accessor in the same round — the named list is
  where you start, not where you stop.
- Measuring the control on every engine paid immediately: one fixture produced three
  DIFFERENT lie shapes (a fabricated HIGH deleted-task accusation, near-inverted entered/left,
  a counterfactual starved to None). The fabricated HIGH reached the Diagnostic Brief's
  HIGH-only questions — the truncation was literally authoring the tool's worst accusation.
- Two surfaces (anchored /api/evolution, /export/whatif-added) turned out
  truncation-INVARIANT: a driving-slack chain to the target only walks ancestors, and the
  ADR-0268 cone IS the ancestor set. The honest artifact for an unpinnable-but-correct move
  is an ADR paragraph saying no test CAN fail — not a vacuous test that passes either way.
- Probe-then-pin kept every assertion real: render each surface first, read the measured
  strings, then write the test. Eleven tests passed first run AND the 8-mutation matrix
  produced exactly one named failure each — first-run green is trustworthy only because the
  mutations proved the pins can fail.

### 2026-08-08 (b) — one session knob, two semantics: the population cut silently redefined the measurement; and a test whose setup can 405 tests nothing

- The Target UID means BOTH "truncate every view to my driving sub-network" (ADR-0268) and
  "measure the counterfactual on me" (`compute_change_effects(target_uid=)`). On /integrity
  both landed at once — and the truncation derives from each version's OWN logic, i.e. from the
  very network the diffed changes rewire, so the pair diff compared two different cones as the
  files: a restored link dangled into a missing predecessor (false "no effect"), cone-membership
  changes read as file changes (fabricated rows), and out-of-cone edits vanished. **Lesson:
  version-PAIR analytics must never inherit a population cut derived from the thing being
  diffed; when one session knob feeds two semantics, enumerate every page where both land and
  look for the collision.** (ADR-0370: `scope_pair` / `cpm_pair_for` / `_pair_versions`.)
- The only "target set" /integrity tests called `GET /target` — a POST-only route. The 405 was
  swallowed, the target stayed unset, and the "+21 wd" pin passed for its whole life on the
  NO-target path (the auto-target happened to be 155). The operator found in production what CI
  structurally could not see. **Lesson: a test whose setup step can fail silently is not
  testing what its name says — assert the setup took** (the repaired tests assert the 303 /
  the rendered banner).
- Keying the new pair epoch as the TARGET-LESS scope signature made the fix ~free: with no
  target set the pair cache IS the ordinary cache (byte-identical keys), and setting a target
  re-serves the resident full-network solves. **Design a new cache epoch as a projection of the
  existing one before minting a second cache.**
- The M2 mutation script asserted its expected needle counts, found (2,2) instead of the
  predicted (3,3), and refused to write — the following "10 passed" run was correctly discarded
  as unmutated-tree noise. **Put the landed-count assert INSIDE the mutation script, before the
  write** — it converts "verify the mutation landed" from a discipline into a mechanism.
- `_parse_uid` maps 0 → "clear focus", so the project-summary row (UID 0) cannot be set as the
  target via the form — a test wanting "summary as target" must derive a real ≥ 1 summary UID
  from the fixture.
- With playwright freshly installed, five browser tests failed that NO CI job runs — and all
  five **reproduced identically on a pristine origin/main worktree** (pip -e re-pointed there
  and back), while the float-tip flake passed there. **A pristine-tree control is the cheap,
  decisive adjudicator for "my diff or the environment?" — one worktree, two pip -e flips.**

### 2026-08-08 — a revert that changes nothing "passes"; a dedupe makes a stale-memo test wrong; exactly-half rounds to even

- Proving the ADR-0369 qa guard able to fail, the mutation script spliced with
  `s.index("    return tuple(facts)")` — which matched the FIRST occurrence in the file (an
  earlier function), so the "reverted" block was inserted upstream and the file went on to
  RE-DECLARE the still-guarded function below the cut. Python's later `def` wins at import:
  the revert changed nothing, the test stayed green, and only the prove-able-to-fail rule
  ("if the revert did not move the output, your revert was wrong") caught it. Lesson: anchor
  splice targets uniquely (`s.index(needle, after_pos)`) and grep the mutated PROPERTY into
  evidence before trusting any revert run.
- The first ADR-0368 memo-invalidation test re-uploaded the same golden bytes and expected a
  rebuild — but ADR-0259's hash-first dedupe leaves the session untouched on byte-identical
  uploads, so the identity-keyed memo legitimately survived. The failing test was RIGHT and
  the expectation wrong. Lesson: an invalidation test must change the bytes, and the dedupe
  path deserves its own twin assertion (memo SURVIVES an identical re-upload).
- Audit F1's sharpest tooth: `round(240/480)` is 0 — Python rounds exact halves to even, so a
  true half-day counterfactual effect rendered "no effect". When pinning legacy rounding,
  pin the half-day case BY NAME (240→0, 241→1) or the worst case stays invisible forever.
- Audit F5 resolved as DOC-fix, not code-fix: the AFT's own PrimaryFilter settled in one read
  what looked like a code/doc contradiction ("check whether the reference tool wrote it
  down" pays again), and the alternative hypothesis died as 4 NAMED pin failures — recorded
  as measured-false so nobody re-chases it.

### 2026-08-07 (cont.4) — MS Project un-edits your fixture; the read-only audit's verdicts; a prediction that fails is a result

- **MS Project XML import DERIVES Duration from stored dates.** The operator converted the
  six FX single-variable MSPDI fixtures to `.mpp` per the fixture protocol — and the two
  duration-cut fixtures (FX-03 UID17 15d→5d, FX-04 UID131 4w→1w) came back with their
  edits silently REVERTED: the authored XMLs carried the new Duration but the old stored
  Start/Finish, and MS Project resolved the conflict dates-first. Baseline edits and the
  logic drop survived. Their Fuse exports therefore oracle the UNCHANGED schedules.
  **Lesson: a duration-only fixture must ship recalc-consistent stored dates, and every
  .mpp conversion must be diffed against its source before its exports are trusted as an
  oracle** (`diff_versions` on the round-trip is the two-minute check that found this).
- **The fixtures answered their pre-registered questions anyway** — the Fuse side from the
  surviving four, the SMAT side from the authored XMLs directly: Fuse `Days Late`
  EXCLUDES milestones (FX-01: 8 unchanged) and CLAMPS at zero (FX-02: 4, not −2); two
  dropped links open THREE logic ends (FX-05: Missing Logic +3, not the predicted +1 —
  SMAT matches Fuse UID-exactly); the Schedule Integrity engine PASSES its first true
  positive controls (+10 wd / +15 wd exact); the FX-06 baseline-shift trap PASSES
  (finish frozen, HIGH DECM-29I401a finding) though the finding omits the magnitude.
  Two author predictions failed and both failures taught more than the passes.
- **The adversarial read-only audit (evidence outside the repo) landed four correctness
  P0/P1s**: sub-day counterfactual deltas render "no effect" (banker's `round()` even
  drops an exactly-half-day effect; no fractional-day test existed); the parity
  population filter `_baselined` excludes ALL milestones while CLAUDE.md says
  "milestones kept" (Fuse counts the TP4 milestone — parity 0 vs Fuse 1, ordinary mode
  matches); `/briefing` re-runs 4 CPM solves + a duplicate audit on EVERY request; and
  the old "UniversalProjectReader rejects .mpp" story is REFUTED (28/28 read; the real
  culprit was the broken host Java loader). **Lesson: an environment defect can
  masquerade as a product defect for weeks — re-run the exact repro on a known-good
  runtime before believing any importer allegation.**
- **Delegated reader agents died 5-of-8 and 3-of-5 on retry** in this session's fabric;
  the lead's inline verification with executable probes carried the audit. Lesson: the
  recon-then-lead-reverify pattern also needs a *liveness* fallback — never let a dead
  delegate silently become a coverage gap; enumerate what each dead reader owed and
  re-cover it inline before closing.

### 2026-08-07 (cont.3) — A non-zero pytest exit is not a failing test; and the census prefix can claim a member the closure disowns

- Slice 7's guard mutations 4–5 first ran against GUESSED test ids
  (`test_no_double_escaped_mdash…`, `test_drilldown_js_loaded_exactly_once` — neither
  exists). pytest exited non-zero having collected NOTHING, and an exit-code check read
  that as "RED — guard caught it". The harness's ran-signature assertion (the failure
  summary must NAME the test) exposed the lie; the re-run against the real ids
  (`test_no_mdash_entity_sentinel_values_remain_in_app_source`,
  `test_drilldown_runtime_is_loaded_globally_not_per_page`) produced genuine `1 failed`
  reds and green-after-restore. **Lesson: a mutation is "caught" only when the failure
  summary names the test that ran — assert `1 failed`, never just a non-zero exit.** This
  is the flattering-falsification class (ADR-0351's substring anchor, slice 6's restart)
  in a third costume.
- The stale "ssi 335" census was `_ssi_panel` + `_ssi_data` by PREFIX — and the
  behaviour-seeded closure put the panel (the family's flagship, 235 of the 335 lines)
  OUT of the family entirely: its sole referrer is `_sra_body`, so it is /sra page family.
  **Lesson: the prefix is a finder, the closure is the definition — and the divergence can
  be the family's biggest member, not an edge case.** The sra census "264" is now known to
  be ~700+ in truth; re-measure before believing any queued number.
- The oracle's launch token is `{hex16}.{wipe_gen}`; a hex-only normalizer regex silently
  normalized NOTHING and 48 of 96 labels flapped between processes. The two-process
  determinism gate caught it before any probe number was quoted — which is exactly why
  that gate runs first. **Lesson: prove the oracle deterministic across PROCESSES (not
  runs in one interpreter) before quoting any diff from it.**
- The seeded Monte-Carlo (`SRAConfig.seed=12345`, per-iteration `Random(seed+i)`) makes
  `/api/sra/ssi` byte-stable — a simulation endpoint CAN sit in a byte-identity oracle
  when the engine is deterministic by design (Law 2 / ADR-0005 paying off in test
  infrastructure, not just in parity).

### 2026-08-07 (cont.2) — A timeout-backgrounded Bash call RESTARTS its command; never let a mutate-restore harness ride one

- The trend slice's falsification harness (mutate trend.py → snapshot → restore, two cases)
  ran as one foreground Bash call that hit the 300s timeout and was "moved to the
  background". The move is a RESTART: the whole command ran again from the top, so for a
  window two instances were mutating and restoring the same files. Caught because the
  probe discipline demands md5/anchor checks at every step: the `.cut` backups were
  anchor-grep-verified clean (`trendCharts` ×1, mutated form ×0) before anything was
  trusted, strays killed, and both cases re-run serially as short self-contained calls.
- Lesson (now in the handoff): each mutate→snapshot→restore cycle gets its OWN short call,
  never a long compound one that can be timeout-backgrounded mid-mutation. Corollary: after
  ANY interrupted mutation harness, verify the backup's cleanliness by anchor, not by
  trusting the choreography.
- Same slice, the sweep's first REAL candidate: `test_manifest_projection_memo` patches
  `app_mod.non_summary`, which trend.py now also binds. Cleared by verification — the spied
  path (/api/dashboard projection memo) never crosses a moved member and app.py still binds
  the name. A sweep hit is a candidate, not a verdict; verification decides, both ways.
- And the re-read rule caught its second number this session: trend.py "482 lines" was the
  pre-I001-fix count; wc on the settled file says 483.

### 2026-08-07 (cont.) — A coverage gap can be an ORACLE gap: widen the oracle before calling it unreachable

- The margin slice's pre-flight probe (ADR-0363) initially showed `_wmpd_label` at 0 routes
  moved — the same shape ADR-0351/0352 recorded as "no fixture can render this member." But the
  member's OTHER consumer was `/export/{fmt}/margin`, which the oracle simply never rendered
  (parametrized `{fmt}` routes were skipped wholesale). Instantiating `/export/xlsx/margin` +
  `/export/docx/margin` — and double-render-proving the workbook bytes deterministic first —
  took the member from 0 to 2. Likewise `_band_payload` probes as unreachable until the harness
  POSTs `/margin/band`: its first line returns None without stored phase dates.
- Lesson: before recording a member as render-unreachable, ask what would EXECUTE it — an
  export, a POST-lit branch, a query param — and widen the oracle to include that path. "0
  moved" is a claim about the oracle as much as about the member. The exports proved
  deterministic, so they stay in the harness for future slices.
- Same session, the re-read rule caught a real number drift: the draft ADR said app.py →
  17,688 (a mid-session print, pre-`ruff --fix`); wc on the settled tree says 17,681. A number
  written mid-session is not a measurement.
- And trap #4 fired in mild form: the full suite was launched, THEN the ADR file was written —
  but `test_state_docs` reads the docs mid-suite, so the suite was stopped, the tree settled
  (docs + wheel + installers), and the suite relaunched. Docs are part of the tree.

### 2026-08-07 — A synthetic fixture that "fails" a metric is usually describing itself

- Battery phase 2 (ADR-0362): before pinning anything, a probe measured all seven queued
  families on the phase-1 clean program — and two families "failed" it. Acumen Missing Logic
  has a structural 2/N floor (the first task and the terminal milestone are ALWAYS open ends
  → 8% on N=25 vs the 5% bar), and Insufficient Detail divides by the STORED-finish span,
  which is 1 day on a fixture carrying no stored dates (everything flags at once).
- Neither was an engine defect and neither was "fixed": the fixture was enriched instead
  (`_dated` adds stored dates + WBS exactly as every real import carries; `_wide` takes the
  population to 41 so the structural floor is 4.9%). The lesson generalizes: when a
  hand-built fixture trips a population-floor or denominator-derived metric, first ask what
  the METRIC divides by that the fixture doesn't carry — enrich the fixture, never weaken
  the metric, and never file the engine bug before that question is answered.
- Measurement handed over two semantic edges worth pinning permanently: work that NEVER
  STARTS fails SPI and SPI(t) at 0.5 while SPI(t)-Acumen stays PASSING at 1.44 (its average
  only sees started work — ADR-0176's population, now a pinned discriminator), and a
  late-vs-baseline start fails Started Late while Baseline Start Compliance holds 100%
  (Half-Step numerator compares to the baseline FINISH — ADR-0083's asymmetry, now pinned).
- Upgrade over phase 1: the EVM and readiness pairs assert flip-set EQUALITY (moved ==
  declared), not just no-undeclared — an expected flip that fails to happen now fails the
  battery too. Eight targeted engine mutations each went red on exactly their family's pair;
  every module restored byte-identical from scratchpad copies.
- Operational: the full suite now exceeds a 10-minute foreground timeout in this container —
  run it `python -u` in the background and read the tail; a foreground kill (exit 143) is
  the harness's timeout, not a hang.

### 2026-08-06 (cont.5) — The reference tool's own export is the semantics decoder

- **ADR-0359.** Two sessions of SRA-delta work (0356, 0359) both ended at the same doorstep:
  the DETERMINISTIC rows of the reference tool's own export. SSI's Sensitivity sheet said in
  two numbers (321−304.48 = the ML exactly, twice) what no amount of distribution-fitting
  could: fired impact REPLACES the duration. Distribution comparisons localize; deterministic
  comparisons ADJUDICATE. Get the reference tool to emit something deterministic and diff that
  first.
- **A latency cliff reads as a dead control.** "Export does nothing" was a fully-wired button
  ahead of a measured 139.8-s synchronous model re-run. Before hunting broken wiring, TIME the
  handler on the operator-scale artifact. And the first regex sweep "found" 45 dead buttons
  that a real parser showed were its own window artifacts — the anchor-vs-function trap now
  has a UI-sweep variant.
- **The battery's failures were the product.** Nine of fourteen seeded defects did not flag on
  the first try, and every one was a WRONG ASSUMPTION about the check, not a broken check
  (DCMA08 reads the baseline duration; the CP test survives every pure-logic mutation and only
  a mid-chain self-MFO defeats it). A pass/fail pair per metric is a specification test of the
  test-writer as much as of the engine — with declared collateral, it catches over-broad seeds
  and over-eager checks symmetrically.
- **Export must equal screen.** The old export re-ran the model at a hardcoded 2000 iterations
  — a DIFFERENT number than the page showed, silently. Reuse-not-recompute fixed latency and a
  fidelity hole at once.

### 2026-08-06 (cont.4) — Put the trap check IN the tooling, and the tooling catches you

- The span-scoped coverage probe was written fresh this session with ADR-0351's rule baked in
  as an assert: after mutating, the ORIGINAL anchor must be absent from the re-read span.
  The very first header probe then used `page-takeaway` → `page-takeaway`**`Q`** — a suffixed
  replacement, the exact substring shape ADR-0351 documented — and the harness refused to
  render it. Same-length non-superstring (`page-tekeaway`) worked. **A trap rule that lives
  only in a checklist fires only when someone re-reads the checklist; a rule compiled into the
  harness fires every time.**
- An EMPTY sweep result is only evidence when the sweep harness has been shown able to find
  things. This slice's three standing sweeps (monkeypatch targets, source-text readers,
  attribute reads) all came back empty — trustworthy because the same harness shapes found
  driving's 3 and evolution's 4+2 last time, and because mutation 1 (dropped re-export)
  proved the contract half still fails loudly on this very cut.
- The render diff's value is decided by the pre-flight probe, per family: driving 0/60,
  evolution most-but-not-all, integrity 6/79 for BOTH members. Running ADR-0352's probe before
  the cut is what let 79/79 be quoted as proof rather than vacuous green.
- A five-version fixture load (TP4_DataCenter v1..v5 as ONE project) turned out to be the only
  way any current fixture renders /integrity's n>2 picker and both non-empty verdict bands —
  worth keeping in the render harness as Oracle B alongside the golden pair.

### 2026-08-06 (cont.3) — A parity delta is a claim about INPUTS before it is a claim about engines
- **ADR-0356.** "Same data in both tools" was the premise and the defect: the tool's session
  held a setup captured against an earlier schedule vintage (605/783 factors stale), while SSI
  read the file. The engine reproduced SSI to σ 2.5% the moment inputs were file-true. Lesson:
  before decomposing algorithms, DIFF THE INPUTS — cheapest experiment, biggest prior.
- **The product owns input provenance.** The app had no way to read the schedule's own stored
  SRA fields (only the parity TEST did), so stale replay was inevitable and silent. A tool used
  in testimony must either read the file's inputs itself or loudly say whose inputs it ran.
- **The self-agreeing oracle:** a pin that re-calls the function under test agrees with any
  mutation of it. Pin independent properties (shape + sensitivity), never round-trips through
  the same code. Fourth discriminator-class catch in one day — promoted candidate for Part V.
- **The unweighted-summary-cell trap held again** (Mean Date 95 d off the weighted mean).
  July's rule survives contact: parity targets come from the occurrence-weighted histogram.

### 2026-08-06 (cont.2) — A fail-closed claim is only as true as the operators you tested
- **C4 (ADR-0355).** ADR-0354 claimed unknown duration units "fail closed" and pinned it —
  with a GREATER_THAN filter, the one direction where a None RHS happens to not match. The
  same None under < or != matched EVERY task. A reviewer bot caught what the pin's operator
  choice hid. Lesson: a fail-closed claim must be pinned across the OPERATOR SPACE, not one
  comparator; and None is a VALUE in this evaluator (EQUALS <null>), so "no result" needs its
  own sentinel, never None.
- **The bytecode read was right and the implementation still missed it (C1).** ADR-0354's own
  text said the conversion context is ProjectProperties; the code then threaded the calendar's
  derived day length. Writing the finding down is not the same as implementing it — re-read
  your own ADR against your own diff before shipping.
- **model_copy(update=...) skips validation (C3)** — pydantic's documented behavior; any
  sanitizing must happen before the copy, or construct instead of copying.
- **Third discriminator failure in one day.** Suite-scale (0353), calendar-scale (0354),
  population-scale (0355). The mutation protocol caught all three; none was caught by writing
  the test. The test proves nothing until its mutation fails.

### 2026-08-06 (cont.) — The reference tool's bytecode beats every secondhand account of it
- **V3 (ADR-0354).** Three prior documents described the elapsed-literal defect; none could say
  what conformance MEANT for week/month/year or unknown units. One javap session on the vendored
  mpxj jar settled all of it — and exposed two more defects (year = mpw x 52, week = the file's
  MinutesPerWeek) that no amount of re-reading the audits would have found, plus a genuine MPXJ
  quirk (%/e% pass through unscaled) that intuition would have "fixed" into a parity break.
  Lesson: when the repo VENDORS the reference implementation, its bytecode is the cheapest
  oracle available — read it before designing, not after disagreeing.
- **The identity-case trap fired twice in one day, at two scales.** ADR-0353: a whole suite of
  unprogressed fixtures made two duration bases coincide. ADR-0354: ONE test whose only file used
  the standard calendar made "the schedule's calendar" and "the default calendar" coincide — the
  mutation for exactly that distinction PASSED until a 1,500-minute discriminator task forced the
  two readings apart. Same question both times: do the fixtures make the two instruments equal by
  construction?
- **An introspection guard found the half I forgot.** The Save-writer coverage test
  (every model field must be emitted) failed the moment Calendar gained two fields — the writer
  I had searched for under the wrong names and concluded "doesn't exist". A guard that enumerates
  the contract beats a contributor's grep vocabulary.

### 2026-08-06 — A defect can be invisible to a whole suite because every fixture is the identity case
- **SRA-LEGACY (ADR-0353).** The legacy SRA's anchor was the full-duration CPM finish bisected
  against a remaining-basis distribution. Every synthetic in `test_sra.py` is unprogressed —
  remaining ≡ duration — so the two bases coincide and 30+ green tests never touched the defect.
  The fix's own equivalence pin passes byte-identically on those fixtures; only a NEW progressed,
  resume-less fixture (the EVM1 class) could fail it. Lesson: when a defect is "X and Y disagree",
  check whether the suite's fixtures make X ≡ Y by construction — a green suite over identity
  cases is a vacuous gate (the blind-spot-fixture rule, ADR-0136, in a new costume).
- **Measure both sides before designing.** Running the four goldens first showed leg A's blast
  radius was exactly the resume-less class (det_pct unchanged to 4 dp on the other three) — which
  turned "will this break parity?" from a fear into a prediction that then held.
- **`grep -c` exits 1 on a zero count.** An `&&`-chained "assert-absent then run test" mutation
  step silently stopped at the grep; the test never ran. Chain verification greps with `;`, or
  the protocol's absence check eats the run it guards.
- **A repo-wide sed for a 3-token unpack line hit three routes.** Two still used the variable →
  F821 at import time. Same-shape lines recur in a 18k-line module; line-targeted sed only.

### 2026-08-05 (cont.4) — A coverage probe can measure the anchor instead of the function (ADR-0352)
- **The probe that flattered itself.** To find out which members of the evolution family the
  render oracle actually exercises, I mutated each one's markup and re-rendered.
  `_render_counterfactual` "moved 24 routes" — it looked thoroughly covered. It was not: the
  anchor I picked was `class=sf-take`, a **generic** class used across the whole UI, and
  `str.replace()` changed it **file-wide**. I had measured the anchor's blast radius, not the
  function's. Scoped to the member's own AST line span, the same function moves **0**.
  **A mutation must be confined to the thing you are making a claim about** — otherwise the
  result is real, reproducible, and about something else.
- **Run the coverage probe BEFORE the cut, not after.** ADR-0351 learned that a render diff can
  be vacuous; this slice checked *first* whether each member was renderable at all, and got a
  per-member map instead of a single reassuring 66/66. Two members (286 lines) came back
  uncovered — so the ADR, the handoff and the PR say which parts the diff speaks for and which
  parts rest on per-definition byte-identity. **The point of the check is not to pass it; it is
  to know which of your evidence is load-bearing.**
- **A widened sweep proved its worth one slice later.** ADR-0351 widened the monkeypatch sweep
  from "names the new module imports" to "every name the new module BINDS". This slice's silent
  case — `appmod.compute_path_evolution`, still bound in `app.py` for its own callers, so the
  patch succeeds and does nothing once the callee moves — is exactly the shape the narrow version
  missed last time. **The test that proves the fix is the revert:** changing `evomod` back to
  `appmod` turns the test red, which is the difference between "my fix works" and "it passes
  anyway".
- **The full suite found it AGAIN, and the count is now four.** Two more sites of the same read
  coupling live in `tests/perf/test_perf_regression.py`. Every fast check passed them; only the
  20-minute run does not. That is the second time in two slices the full suite caught a class of
  defect nothing cheaper can see — the pattern is now reliable enough to plan around rather than
  be surprised by.
- **A monkeypatch is not the only way a test binds to a module.** `test_session_consistency` did
  `real = app_module.compute_cpm` purely to *capture* the real callable, then patched
  `state_module`. `ruff --fix` removed `compute_cpm` from `app.py` when its last consumer moved,
  and the **read** broke. Reads are couplings too — sweep for attribute access on a module, not
  just `setattr`.
- **The prefix finds a family; the closure defines it.** Seeding `_evolution_*` alone left two
  helpers being pulled by functions that would have stayed behind. Naming conventions are a
  search hint, never the membership test — same lesson as ADR-0349's "adjacency is not cohesion",
  one level up: *nomenclature is not cohesion either.*

### 2026-08-05 (cont.3) — An oracle can be deterministic, sensitive-looking, and still prove nothing (ADR-0351)
- **60/60 byte-identical, and it was worth exactly zero.** The render diff said every route was
  unchanged after moving the driving-path family. Then the mandatory falsification: one character
  changed inside a moved function moved **0 of 60** hashes. Reloading with the Project2/Project5
  golden pair (63 routes) — still **0 of 63**. `tests/web/test_page_memory.py` already said why:
  the corridor panel "only renders when a real driving corridor exists across versions (**which
  the golden pair doesn't produce**)". The oracle was deterministic, it had a clean null result,
  and it had *just* been proved sensitive on the previous cut — none of which makes it sensitive
  to **this** code. **Sensitivity is a property of the oracle AND the change, never of the oracle
  alone.** Re-falsify per cut, against the code that actually moved.
- **The honest fallback is narrower, and should be stated as such.** What replaced it:
  per-definition AST byte-identity against the pre-move source, **9/9 identical**. That is a real
  measurement and it is *weaker* than a behavioural diff — so the ADR, the handoff and the PR all
  say which functions have no test coverage (`_driving_tiers_panel`, `_driving_tier_trend`,
  `_task_name_across`, `_EVO_TIER_LABEL`) rather than letting "60/60" imply cover it never had.
  A named gap ("a fixture that produces a real driving corridor") is worth more than a confident
  number that means nothing.
- **A re-export makes the monkeypatch trap SILENT again.** ADR-0297's trap was a patch that no
  longer intercepts. The nastier variant: `_driving_path_gantt` and `_corridor_chips` are still
  re-exported by `app.py`, so `monkeypatch.setattr(appmod, …)` **succeeds** — while the caller,
  now in `driving.py`, resolves them through its own namespace. No `AttributeError`, no failure,
  the test just quietly asserts against the real renderers. Only its sibling patch
  (`compute_driving_path_evolution`, which app.py no longer binds at all) failed loudly and
  dragged the other two into the light. **The re-export that keeps callers working is exactly
  what keeps the patch from erroring.**
- **My first sweep for that had a hole, and the hole was a category error.** It compared patch
  targets against the names `driving.py` *imports*. `_driving_path_gantt` and `_corridor_chips`
  are names it *defines*. The sweep has to cover **every name the new module BINDS** — imported,
  defined, or assigned — because binding is what shadows the patch.
- **Two source-text guards, two opposite correct directions, same commit.** `test_page_memory`'s
  `dpFind` check **FOLLOWS** its subject into `driving.py` (its claim is about the driving-path
  markup). The whole-view-layer guards **WIDEN** to include `driving.py` (their claim is "nowhere
  in the view layer"). Pointing either the other way looks equally reasonable and is wrong: the
  question is always what the guard is a claim *about*, never where the code went.
- **A falsification can itself be wrong in the direction that flatters you — twice in one unit.**
  Both read exactly like "this guard cannot fail", and both were my mutation, not the guard:
  (1) removing `dpFind` from `driving.py` replaced only the **first** of **two** occurrences;
  (2) `id=dpFind` → `id=dpFindZ` replaced all of them and the guard *still* passed, because the
  assertion is `"id=dpFind" in src` and the original anchor is a **substring of the
  replacement**. A suffix does not delete a substring. The working mutation was a same-length
  non-superstring (`id=dpQind`). **The rule that covers both: after mutating, assert the ORIGINAL
  anchor is ABSENT from the re-read file.** "I changed the file" is not "I removed the thing the
  assertion looks for" — and the gap between those two is exactly where a false negative lives.
- **A source-text guard can reach its file through the module OBJECT, and then no grep finds it.**
  `test_gantt_find_coverage` reads `Path(app_module.__file__)`, not a literal `"app.py"`. The
  standing sweep — `grep -rln 'app\.py' tests/` — could never have listed it. It survived the
  pre-cut sweep, three sibling repointings, ruff, mypy and every targeted run, and was caught
  **only by the full 20-minute suite**. Two consequences: the sweep must also cover
  `__file__)\.read_text` and `inspect.getsource`; and **the fast checks do not substitute for the
  full suite on a refactor that moves code between modules** — the failure mode here is invisible
  to every cheaper check by construction.
- **The guard I wrote last unit paid off on its first real outing.** Adding `driving.py` to
  `VIEW_MODULES` immediately failed `test_whole_view_layer_guards_actually_read_the_whole_view_layer`
  and named both files to widen. Pinning the enumeration converted a thing-to-remember into a
  thing-that-fails — which is the only version that survives contact with the next session.

### 2026-08-05 (cont.2) — The queued plan was wrong, and only the dependency graph could say so (ADR-0350)
- **A line census is not a dependency measurement, and the plan was built on the wrong one.**
  Phase 3 was queued as "slice by page family, largest first" — `driving` (585 lines) first. The
  AST closure said otherwise: `driving` drags **`_panel_head` (reached by 47 families, 62 direct
  referrers)** and **`_shell_tools` (41/52)**. Cutting a page first would have moved the shared
  panel strip *into a page module*, leaving ~60 unrelated helpers importing their panel header
  from `web/driving.py` — an inversion every one of the remaining thirteen slices inherits or
  duplicates. The queued order was not merely suboptimal; it was the single order that poisons
  the rest. **Run the closure before you trust the plan, including a plan you wrote yourself.**
- **When a shared layer exists, extract IT first — the threshold is a real decision.** A symbol
  reached by ≥2 families is *shared*; by ≥3 is *infrastructure*. Both sets were closed, but the
  2-family band turned out to be **page-PAIR machinery**, not primitives: `_conditional_section`,
  `_unified_risk_section`, `_branch_section` and the `_OCC_*` constants are all "sra, ssi" and
  every one has **`_ssi_panel` as its only direct referrer**; `_render_counterfactual` (179 lines)
  reaches two families through `_counterfactual_panel` alone. A components module holding a
  179-line counterfactual renderer is not a components module. The `#families` number alone would
  have shipped it — reading the *referrers* is what separated the two bands.
- **The trap repeated in a form the previous fix did not cover.** ADR-0349 taught "a guard whose
  subject moves keeps passing over a file that no longer holds it". Phase 3's variant is the
  mirror: **the subject stayed put and the view layer grew a module the guard does not read.**
  `test_presentation_fixes`'s `&mdash;` guard read `app.py` + `chrome.py`; `_stat_cards` — the
  function the very next test exercises for that exact double-escape — moved to `components.py`.
  Green, over a shrunken subject. The durable fix is not to repoint again but to **pin the
  enumeration**: `VIEW_MODULES`/`LAYER_ORDER` are now constants a contract test checks, so phase 4
  cannot add a module without the guards going red. Repointing fixes one cut; pinning fixes all of
  them.
- **An oracle you have not run twice is not deterministic — it is merely untested.** Two runs of
  the *unchanged* tree disagreed on **34 of 61** routes. Cause: a per-process launch token plus
  the pid, constant *within* one interpreter — which is precisely why ADR-0349's method said "in
  the SAME interpreter", a phrase I would have read as incidental had I not tripped over it. Had I
  skipped the stability check I would have "discovered" that a verbatim refactor changed 34 pages
  and spent the session chasing a nonce. **Establish the null result before you measure the
  effect**: run the oracle against no change at all, and only then trust 60/60.
- **Falsify the oracle in the direction of its blind spot, not just its sensitivity.** One
  character in `_panel_head` moved 20 of 60 hashes — but 40 held, which is the number that could
  hide a gap. Checking them directly (zero `class=panel-head` in their rendered HTML, with
  `/margin`'s 4 as a positive control) is what turned "40 unchanged" from a worry into a result.
  The first version of this oracle also omitted `/analysis/{name}`, `/card/{name}` and
  `/wbs/{name}` — the three parametrized pages where this kernel is used *most*. A page-list
  oracle that skips the parametrized pages is a coverage hole shaped exactly like the change.

### 2026-08-05 (cont.) — A measurement taken before the tree settles is a measurement of nothing
- **The suite half: I invalidated three ~20-minute runs by working during them.** A full-suite run
  measures the tree *at one moment*. While pytest was running I bumped the version, rebuilt the
  wheel and the nine installers, and added a comment — so each run was reporting on a tree that no
  longer existed by the time it finished. Three runs, ~60 minutes, all of it unusable; the suite
  then had to be re-run clean against a settled tree. The lockstep test caught the post-build
  comment edit and **was right to**. A green result is only evidence about the bytes that were on
  disk when the collector read them.
- **The docs half: the same error, in a number I published.** ADR-0349, `HANDOFF.md` and
  `SESSION-LOG.md` all stated `app.py` went `21,348 → **20,255**`. The merged file is **20,192**
  (`git show f6959d1:src/schedule_forensics/web/app.py | wc -l`). 20,255 was printed by the
  extraction script *before* `ruff check --fix` removed the six now-unused imports and `ruff
  format` collapsed the blank-line runs the cut created. The real reduction is **1,156** lines, not
  1,093. Nothing was wrong with the refactor — only with **when** I read the tape. Corrected in all
  three files.
- **The discipline, and it is four steps.** Settle the tree → `md5sum` what you touched → run →
  **re-verify the md5s afterwards** to prove the tree held for the whole run. Step four is the one
  that converts "I think I didn't edit anything" into evidence, and it is the one I skipped. For a
  published figure the same rule reads: take the number from the *committed* artifact, not from the
  tool that produced it, because the formatters run in between.
- **Why this is ADR-0348's own lesson pointed inward.** That ADR's finding was that a stated number
  must be a measurement rather than a recollection. The failure mode one step further in is a
  number that *was* measured — honestly, with a real command — but against a tree that had already
  moved. Same standard, later clock. This repo's rule is that a stated number is a measurement;
  the corollary is that a measurement carries the timestamp of the tree it was taken from.

### 2026-08-05 — Splitting a module silently narrows every test that names the file (ADR-0349)
- **The lesson.** Moving code out of a file cannot break a `read_text()` guard's *syntax* — only
  its *subject*. `tests/web/test_bar_drill.py` asserts
  `app_src.count('<script src="/static/drilldown.js"></script>') == 1` to catch a double-load.
  After `_LAYOUT` moved to `chrome.py` that count went from **one** to **zero**, and
  `test_presentation_fixes`'s `assert '"&mdash;"' not in src` would have gone on passing over a
  file that no longer contains the code it guards. Both stay green. **A guard that has stopped
  guarding still reports success** — the same failure shape as ADR-0297's silent monkeypatch,
  arriving through a different door. Before the next cut, list the tests that name the FILE, not
  just the callers that import from it: `grep -rln 'app\.py' tests/`.
- **Repoint in the right direction, and the two directions differ.** A guard on the layout's
  *internal script order* follows `_LAYOUT` (order is only meaningful inside one module). A guard
  meaning *"nowhere in the view layer"* must read **both** modules. `test_bar_drill` was first
  repointed the wrong way — to `chrome.py` alone — which would have kept it green while re-opening
  the exact double-load hole it exists to catch, since a stray re-include would land in `app.py`.
  Caught and corrected mid-change. Ask what the guard is a claim *about*, not where its subject
  currently lives.
- **Compute the seam; do not choose it.** An AST transitive closure of `_page` over `app.py`'s 344
  top-level symbols returned **30 names and was closed** — proof that nothing moved would call
  something left behind. It also *found* members no reading would have grouped together (`_e`,
  473 call sites; `_criteria_text` from 18k lines away) and *excluded* one that sat physically
  inside the block (`_TS_CAPTION_MARK`, a page-body constant between `_story_footer` and `_page`).
  **Adjacency is not cohesion.** The closure is cheap to compute and it is the difference between
  a defensible cut and a plausible one.
- **For a verbatim refactor, render-and-diff beats every other oracle.** All 31 HTML routes
  rendered before and after *in the same interpreter* (pre-split `app.py` swapped back in,
  `chrome.py` parked): **31/31 byte-identical SHA-256**. Then the oracle was itself falsified —
  one character changed in `_LAYOUT` moved **30 of 31** hashes, the 31st being a 404 that renders
  no layout, which is the right answer and explains itself. An identical response cannot render
  differently, so this dominates a browser pass here. Reuse it for phase 3.
- **The mutation worth keeping is the one that imports cleanly.** A module-level
  `from …web.app import X` inside `chrome.py` detonates on its own with a circular-import error —
  it needs no guard. The **deferred** form, inside a function body, is how someone would *work
  around* the cycle: it imports fine, runs fine, and quietly makes the cut circular. That is the
  case the AST guard earns its place on, and the mutation that proves it.
### 2026-08-05 — A guard that names a destination does not check that anything arrived
- **The handoff rotation is two moves, and only one of them is tested.** ADR-0246 says: REPLACE the
  live section in `HANDOFF.md` *and* MOVE the outgoing one to the top of `HANDOFF-ARCHIVE.md`.
  Resolving #528's conflict did the first and skipped the second, so `2026-08-03c` (#527, ADR-0344)
  vanished from **both** docs. It stayed missing through five subsequent merges (`2262e6d` →
  `e9a48c9`) while every rotation in between was performed correctly — a silent, one-time loss that
  nothing downstream re-detects. Restored verbatim from `d57e230`.
- **Why all five state-docs guards passed on it.** They check the *source* side only: `HANDOFF.md`
  ≤64 KB, exactly one `# (prior)` heading, latest ADR present in HANDOFF + SESSION-LOG, ADR numbers
  unique. Every one of those is satisfied by a section that was deleted rather than moved.
  `HANDOFF-ARCHIVE.md` appears in `tests/test_state_docs.py` **only** in a docstring and two
  assertion *failure strings* — prose that tells you where to put the section, with no assertion
  that ever opens the file. Naming a destination in an error message is not coverage of it.
- **Two obvious guards are dead ends — recorded so the next attempt skips them.** (1) *ADR-number
  contiguity across handoff headings*: measured, not assumed — 179 archived sections name only 58
  distinct ADRs, with ~170 legitimate gaps (most sessions never numbered their heading). The guard
  would fire on almost everything. (2) *Compare the live section against the previous commit's*:
  defeated by CI's shallow `fetch-depth: 1` checkout. A real guard needs a different invariant;
  the gap is left open deliberately rather than filled with a flaky or false-positive test.
- **A recovery plan goes stale faster than the defect does.** The plan written on 08-03 said
  "prepend after the archive's 4-line header" — correct that day, wrong by 08-05, when three newer
  sections (`08-03d`, `08-03f`, `08-03g`) had been archived ahead of it and the correct slot had
  moved to *between* `08-03d` and `08-03b`. Re-derive an insertion point from the file at the
  moment you act; a stored line number is a guess about a file you have not read yet.
- **Near-miss worth naming:** `2026-08-03e` looked like a second dropped section. It is a
  LESSONS-LEARNED entry label, never a handoff heading (`git log -S` located it in this file, not
  in `HANDOFF.md`). Checking cost one command; assuming would have "restored" a section that never
  existed.

### 2026-08-04 — A finding is a hypothesis with a citation, not a measurement (ADR-0348)
- **Re-derive the numbers in a finding's own headline before you act on it.** CC-01 was filed as
  "non-working dates at **74 call sites**". Neither number survived. `74` was
  `grep -rn ... src/ | wc -l` (**75**) minus the one `def` — a count of *mentions*, imports and
  docstrings included; the AST count of real invocations is **53**. The named mechanism
  (non-working landings) was already closed by ADR-0312 and is **unreachable** on all 14 committed
  schedules. Acting on the finding as written would have produced a fix for a defect that was not
  there, and left the one that was.
- **The defect a finding cannot see is the expensive one.** Chasing the reported symptom surfaced a
  much larger one the framing could not describe: a day-multiple offset names one instant with two
  spellings, and the code always picked the finish spelling — so **98.5 % of comparable Project5
  start dates** disagreed with MS Project's own, and every Gantt bar was drawn one day too wide. It
  never lands on a non-working day, so "non-working dates" could not find it.
- **Coincidental agreement is how a wrong number survives.** `_elapsed_finish_offset` was wrong for
  8 of 18 (start, duration) pairs — but *right* for every whole-1440 elapsed duration, because the
  spelling gap happens to equal the non-working gap. The cases anyone would test by hand were the
  cases that agreed.
- **Use the oracle to settle taste questions.** The naive fix — spell every start as a start —
  inverted **159 of 169** milestones (`ES == EF` → start after finish). Rather than argue the
  convention, ask the reference tool: MS Project spells an instantaneous event end-of-day (EVM1
  3/3, and 0 for the start form). The rule became one helper instead of an argument, and the
  regression never shipped.
- **A guard that fails on its first run may be right about you.** The new AST census guard fired on
  `span_start_datetime`'s own sanctioned branch. The fix was to scope it to *consumers* by name —
  not to relax the pattern, and not to delete the case.

### 2026-08-03h — The obvious implementation of a guard is where the false positive lives (ADR-0347)
- **A guard's naive form is the dangerous one.** Hardening the CUI hook to catch `data.mpp.bak`
  needs the `$` anchor relaxed. The obvious relaxation — *blocked extension followed by any dot* —
  silently claims `tools/mpxj/lib/jakarta.xml.bind-api-3.0.1.jar`, whose **Java package name**
  merely contains `.xml.`, and would have blocked every future MPXJ upgrade with a nonsense reason.
  It was found by sweeping the real tracked tree with the new pattern *before* trusting it, not by
  reading it. The suffix set is now **closed**, and a test fails if the clause ever widens again.
  **Generalizes: for every widened matcher, diff old-vs-new over the actual corpus.** A pattern is
  a claim about a population you have not looked at until you look.
- **Run CI's command, not your paraphrase of it.** CLAUDE.md and the `full-gate` skill both said
  `ruff check src/ tests/`; CI runs `ruff check .`. Every file under `tools/` was therefore linted
  by CI and invisible to the documented local gate — so a clean local gate meant nothing for the
  new `tools/intake_manifest.py`, and CI returned 6 errors. **A gate that is a subset of CI is not
  a gate.** When a check exists in two places, diff the invocations, not the intent: the scope
  argument is part of the command. Both docs now carry `ruff check .` verbatim. (ADR-0346 taught
  this about dependency floors — "two correct controls that never meet prove nothing"; it applies
  to the gate itself, and the only reason it surfaced here is that CI happened to be the *broader*
  of the two, which is not something to rely on.)
- **Widening one guard's blocklist can open a hole in a different subsystem — and only the FULL
  suite knows.** Adding `.p6xml`/`.xlsm` to the CUI pre-commit guard turned
  `tests/test_logging_redaction.py` red: that test pins the log redactor's `SENSITIVE_EXTENSIONS`
  to the hook's blocklist, and the redactor covered neither, so `redact("… Runway Program.p6xml")`
  returned the file name **verbatim** — a Law 1 leak into logs, created by an edit that looked
  purely additive. `tests/guards/` stayed green through every iteration of the work; the coupling
  lives in another module entirely. **Scoped runs are for the edit-debug loop; only the whole suite
  knows what a file is wired to** — and a "docs and tests only, no version bump" unit became a
  shipped change (v1.0.162, wheel + nine installers) *because* the full suite ran before the ritual
  step, not after.
- **`set -o pipefail` turns every early-exiting reader into a fail-open switch.** The new CUI
  content sniff shipped as `git show ":$p" | head -c 65536 | grep -qaE "$sig"`. It passed every
  small fixture. It was wrong: pipefail takes the last non-zero status, and a truncating reader
  SIGPIPEs its upstream, so the pipeline reports FAILURE *even when grep matched* — the guard
  allowed a **281 KB** saved schedule while blocking a 4 KB one. **A security check must never
  derive its verdict from a pipeline's aggregate status under pipefail;** put the producer in a
  process substitution so only the matcher's own exit code is the answer. And test guards at
  *realistic* input size — below the pipe buffer the producer finishes first and the bug is
  invisible. (Falsifying the fix taught a corollary: the two-stage `git show | grep -q` does NOT
  reproduce it — it wins the same race — so a mutation must restore the exact original shape, not
  a plausible-looking variant, or you prove nothing.)
- **Verify that your mutation actually mutated.** One falsification this session ran
  `python3 -c "...$signature_re..."` inside double quotes; the shell expanded the variable before
  Python saw it, the replace never matched, the file never changed, and the suite went green —
  which reads exactly like "this test cannot fail". Apply mutations by heredoc, `assert anchor in
  source`, and re-read the file to confirm the change before trusting the run. Same family as the
  already-recorded "a `-k` filter can silently deselect the very test you are targeting".
- **A test that fails on its first run is not automatically a bug in the subject.** Two of this
  session's new tests went red immediately and *both* were the test over-claiming: one asserted "no
  tracked file matches the block pattern" when the intake legitimately tracks `.docx`/`.xlsx`/`.mpp`
  under ADR-0152's `inherited_from_main` rule; the other flagged `*.mspdi.xml.gz` goldens that live
  under an allow-prefix. Reading the failure and narrowing the claim beat "fixing" the hook. The
  reflex to change the subject under test is how a correct control gets weakened.
- **Hash the committed blob, not the working tree.** `.gitattributes` sets `* text=auto`, so **128**
  intake files check out CRLF on Windows and LF on Linux. A working-tree manifest would have been
  green on CI forever (every pytest job is `ubuntu-latest`) and broken on the operator's own
  Windows machine — the platform this tool actually ships nine installers for. ADR-0346's lesson,
  one layer down: *ask not "does this pass?" but "in which configurations has it ever been asked?"*
- **A manifest that only agrees with itself proves nothing.** The intake guard deliberately splits
  into a *sync* half (re-derive the scan, compare to the doc) and a *live* half that never consults
  the doc — both `.aft` parse at 1443/1403 `<Metric>`, 20/20 `.mpp` are OLE2, 65/65 shipped statics
  match their extensions. Only the live half can answer "did the rotation reach the product?".
- **Re-derive an inherited number before building on it.** The audit's "89 mismatched files" came
  out at **99** under a stated rule; `99 − 7 − 3 = 89` reconciles it exactly (7 `.XLS` holding OOXML
  packages, 3 `.json` holding prose). And re-deriving surfaced what the audit had *missed*: the two
  copies of `Project5_TAMPERED.mpp` — ADR-0112's authoritative parity input — are the same size with
  **different bytes**. Proving that harmless took MPXJ conversion plus a model/CPM comparison, not a
  hex dump: same 145 tasks, same calendars, same CPM timings, same 4-task critical path.
- **Decisive-or-silent beats thorough.** The classifier calls a mismatch only from a magic
  signature, an OOXML part name, an OLE2 stream name, or a *complete* JSON/XML parse; "no decisive
  signal" is its own answer and is never reported. Likewise the hook does not sniff prose for
  schedule-shaped tables — no decisive signature exists, and **a guard that fires on documents gets
  switched off, after which it guards nothing.** Coverage you cannot defend is negative coverage.

### 2026-08-03f — A declared range nobody runs is not a claim, it is a wish (ADR-0346)
- **THE HEADLINE: the new floor job found a Law 1 defect on its very first run.** `fastapi>=0.110`
  had been in `pyproject.toml` for a year. fastapi **0.110.0 and 0.110.1** serialize a
  `RequestValidationError` with pydantic's `url` key intact, so a 422 body served by the air-gapped
  tool carries `https://errors.pydantic.dev/<ver>/v/missing` — an **external reference on the CUI
  boundary**, on 10 routes. `tests/web/test_airgap.py` catches it perfectly and always would have;
  nothing had ever *installed* the bottom of the range for it to look at. Isolated to fastapi, not
  pydantic (0.110.0 leaks under both 2.6.0 and 2.13.4; 0.110.2+ is clean under both). Floor raised to
  `>=0.110.2`. **Two correct controls that never meet prove nothing — the job is what introduces
  them.** That is a general lesson about coverage: ask not only "is there a test?" but "is there a
  configuration in which that test has ever been asked the question?"
- **Two of our own declared floors were false, and one of them could never have installed.**
  `pyproject.toml` said `pydantic>=2` and `fastapi>=0.110`. Those two lines are *unsatisfiable
  together*: fastapi 0.110 itself excludes pydantic 2.0.0/2.0.1/2.1.0. Nobody had ever tried,
  because nothing installs the bottom of a range. Bisected the real floor: 2.0.2 · 2.4.2 · 2.5.0 ·
  2.5.3 all fail `test_cache_does_not_perturb_hash_or_equality` (pydantic's generated `hash_func`
  hashed `self.__dict__.values()`, which on a frozen `Schedule` includes the `tasks_by_id` cache →
  `TypeError: unhashable type: 'mappingproxy'`); **2.6.0 is the first that passes**. The frozen-model
  identity contract this whole engine rests on simply did not hold below 2.6.
- **The lesson generalizes past dependencies:** a range, a threshold, a "supports X" — if no run
  exercises the boundary, the boundary is decoration. `minversion = "8.0"` had been in the file for
  months and nothing could contradict it. The fix is not a stricter number, it is a job that stands
  on the number.
- **The guard caught a real defect on its own first run — in my own artifact.** `pip freeze` silently
  omits `setuptools` (pip treats it, `pip` and `wheel` as "self" packages), so the first
  `known-good.txt` capture dropped the ONE pin that exists for a CVE remediation (ADR-0250). I would
  not have noticed by reading it; 58 plausible lines look exactly like 59. **A capture tool's
  default exclusions are part of your data, and you have to ask what they are** — the same shape as
  July's magic-byte sniffer whose 64-byte window invented three false positives.
- **A constraints file that does not bind is the measured-box failure wearing a new hat.** Constraints
  only apply to packages that actually get installed, so a typo'd or renamed pin is a *silent no-op*
  and the floor job goes green having tested the newest resolution — proving the opposite of what its
  name says. So the job asserts the INSTALLED versions, and I proved that step can fail (run it
  against the current venv: 7 of 8 pins unbound, `rc=1`). **Every job needs an answer to "what would
  make this pass while proving nothing?"**
- **Silencing is not bounding.** `filterwarnings` had been quietly swallowing starlette's
  httpx→httpx2 deprecation. That is not wrong on its own — the warning is upstream and unactionable
  in a product that imports neither — but it was the *whole* answer to a transition that will
  `RuntimeError` the entire web suite the day the fallback is dropped. A suppressed warning should
  always be paired with the bound that handles the thing it was warning about.
- **Sequencing note worth keeping:** the prompt said do P0-2 first, but P0-3 (`importorskip`) had to
  land first — the floor CI leg would have been red on day one from the two bare playwright imports.
  When a new gate is about to run somewhere nothing ran before, fix what it will find before you
  turn it on, or its first result teaches you nothing about the thing you built it for.
- **A webhook is a report about the past, not the present.** A "PR marked ready for review" event
  arrived AFTER the PR had already been squash-merged; acting on it would have had me watching a
  closed PR. The notice says so itself — verify with a fresh fetch when the state gates the next
  action. `mcp__github__pull_request_read method=get` returned `merged: true` and settled it in one
  call. Same family as the drift-guard race above: **both are stale-read bugs, one in a file and one
  in an event stream.**
- **Do not run the suite while you are editing the durable docs.** My first clean-floor run came back
  `3 failed, 3312 passed` — all three in `tests/test_state_docs.py`, which reads
  `HANDOFF.md`/`SESSION-LOG.md` **from disk at test time**, and I was mid-rotation (the file still
  held its `__NEW_SECTION__` marker). Nothing was wrong with the floor. I **re-ran rather than
  reconstruct `3312 + 3`**: a composite you assemble by argument is not a measurement, and this
  number was about to become an ADR's headline evidence. Corollary: the drift guard has a *time*
  dependency. The docs must be structurally complete before any suite starts — substituting a count
  into an otherwise-finished section afterwards is harmless; leaving a placeholder in one is not.

### 2026-08-03e — Concurrent sessions collide on identifiers, and a guard can pass on the thing it protects
- **Two sessions branched from the same `main`, both took "highest ADR + 1", and both got 0344.** Not
  a mistake either could have avoided alone: "highest + 1" is correct locally and wrong globally the
  moment a second branch is open. A third session found it and shipped
  `test_adr_numbers_are_unique`. **The lesson is about identifier allocation, not about carelessness:
  any "next free number" convention is a race unless something enforces uniqueness at merge.** Same
  class as a database sequence vs. `SELECT MAX(id)+1`.
- **The four pre-existing guards in `tests/test_state_docs.py` all stayed GREEN over the corrupted
  record.** `_latest_adr_number()` takes `max()`, so both `0344` files resolved to 344; and both
  durable docs legitimately contained `ADR-0344` because *both* PRs wrote it. **A guard going green
  on exactly the condition it exists to detect** — and note it took a *human-noticed* symptom to find
  it, not the test suite. This is the same shape as the defect this session fixed (a `caplog` test
  that cannot fail on the pytest version CI resolves). **When you add a guard, ask what corrupted
  state would still satisfy it.**
- **Merge conflicts in append-only durable docs are a signal, not a chore.** Both rounds conflicted
  only in `HANDOFF.md` / `SESSION-LOG.md` / `LESSONS-LEARNED.md` — files three sessions were all
  appending to. Resolution was always "keep BOTH", but the STATUS section had to be *rewritten* each
  round rather than picked from either side, because neither side described reality after the merge.
  **A conflict in a status document means the status is now something neither branch knew.**
- **I over-corrected once and the next run caught me.** After the `/analysis` focus→tip test failed
  3/3 I replaced "intermittent" with "deterministic locally" — then two full runs passed it.
  Load-sensitive is the honest word. **A correction is a claim too, and inherits the same evidentiary
  burden as the thing it corrects.** Three data points beat one, in both directions.

### 2026-08-03d — Audit an audit the way you'd audit code: test its confidence, not just its doubts
- **The claim the reviewer was surest about was the one most wrong — by 17×.** It named one
  polluting test; a per-test bisect found seventeen across three modules. Meanwhile all three of its
  "VERIFIED CONTROL" items reproduced exactly. **Generalization: a finding's confidence label tells
  you about the auditor's process, not about the codebase.** Budget verification by *blast radius if
  true*, not by how sure the reporter sounded. A one-line "HIGH" and a one-line "VERIFIED" both cost
  the same to check and only one of them was load-bearing.
- **"Cannot reproduce" is a result only after you've found the variable.** The pollution didn't
  reproduce on our pytest. Stopping there would have closed a real defect as noise. Pinning pytest
  8.0.2 / 8.4.2 / 9.1.1 against the *same tree* produced fail / fail / pass — and the tie-breaker was
  probing the logger state directly, which showed the leak is live on 9.1.1 too and merely *masked*.
  **When a defect won't reproduce, enumerate what differs between the two environments and bisect
  that, rather than reporting non-reproduction.**
- **Pin the invariant, not the symptom, when the symptom is version-dependent.** The obvious
  regression test (a `caplog` assertion) would have passed on the pytest CI resolves whether or not
  the bug was fixed — a test that cannot fail where it runs. The *leak* is version-independent, so
  asserting restored logger state fails on every version. **Ask "on which versions/configs can this
  test fail?" before writing it; if the answer excludes CI, you're writing coverage theatre.**
- **Fix the class, not the instances, when the instance count is unbounded.** Seventeen per-site
  fixture requests would have been mechanical and complete — and useless against the eighteenth.
  One autouse fixture closes the class. The rule of thumb: *if the defect is "someone forgot to call
  cleanup", the fix is almost never "remind everyone".*
- **Audit your audit tooling.** My own magic-byte sniffer reported three `.py` files as binary; a
  64-byte decode window had split a multi-byte UTF-8 character. Caught only because "three test
  files are secretly binary" was implausible enough to re-check. **A measurement that surprises you
  is first evidence about your instrument.**
- **A per-test fixture cannot undo a higher-scoped fixture, and my first regression test assumed it
  could.** pytest sets up session/module-scoped fixtures *before* function-scoped ones, so
  `tests/perf`'s module-scoped server had already configured logging by the time my autouse snapshot
  ran. Asserting "pristine" passed the module alone and failed the full suite. **Assert the
  guarantee your mechanism actually provides, not the outcome you wish it provided** — here,
  "the next test starts where this one started", which is exact regardless of what set the baseline.
  Corollary: *a new test that passes in isolation has not been tested; run it in the full suite
  before you believe it.*
- **Scope is the difference between alarm and a chore.** "89 tracked files have contents that don't
  match their names" reads catastrophic. Measuring what the *product* depends on — 65/65 statics,
  both `.aft` libraries parsing at 1443/1403 metrics, 16 goldens + 1 XER + 20 `.mpp` all intact —
  converted it into a provenance cleanup with zero correctness impact. **Always measure the blast
  radius before you rank the severity; the count is not the severity.**

### 2026-08-03c — An empty search result is a deliverable; and the ladder has a middle rung (ADR-0344)

- **The ask was "find and install skills."** Both catalogs were searched *first*: the account skill
  catalog (8 keyword sets) and the plugin marketplace. Both came back with **nothing new** — the
  relevant skills (`schedule-forensics`, `session-token-guardian`, `docx`/`xlsx`/`pptx`/`pdf`) and
  plugins (`engineering`, `design`) were already enabled. The honest answer to "install skills" was
  **there is nothing to install**, and saying so is what converted the task into the real one.
- **The lesson: report the empty search, don't route around it.** An unrecorded null result gets
  re-run by the next session at full cost. ADR-0344 pins which catalogs were searched, with what
  keywords, and what came back — the same discipline the audits use for a *refuted* finding.
- **Part III's ladder has three rungs, not two.** "Prose reminders decayed; tests didn't" is right,
  and this repo has faithfully converted process failures into executable guards wherever a guard was
  expressible: the drift guard, the wheel↔source lockstep, the dictionary sync, the DD-line ledger.
  But a whole class of ritual **cannot** be a test, because it governs *how a session works* rather
  than what the tree contains — how to run the gate so a piped exit code can't hide a failure, how to
  prove a test can fail, when to render instead of read, the handoff rotation's exact shape (a test
  can only catch that one *after* it was done wrong). The rungs are: **law (CLAUDE.md) → invoked
  procedure (a skill) → executable guard (a test)**. Reach for the highest rung that fits.
- **A ritual about how to VERIFY cannot itself be a test** — the test is the thing it is telling you
  to distrust. That is the structural reason `prove-able-to-fail` and `render-verify` had to be
  procedures rather than assertions.
- **Wrote the recipe by running it, not by drafting it.** `render-verify`'s Tier-1 renderer was
  executed before it was written into the skill: `/cei` on the five committed `TP4_DataCenter`
  fixtures → 200, 25,850 bytes, real takeaway `h1` read back. It immediately taught its own rule —
  without normalising the per-launch `sf-launch` nonce and the `?v=` cache-bust, every two-tree render
  diff is pure noise. A recipe that has never been run is a guess with formatting.
- **Verified the mechanism instead of assuming it**, and the check paid: project skills load from
  `.claude/skills/<name>/SKILL.md` with no registration, the *command* comes from the **directory**
  name (frontmatter `name` is only a display label for a project skill), cloud/web sessions load
  project skills from the cloned repo and **ignore `~/.claude/skills/` entirely** — which is why these
  are committed — and a *newly created* top-level skills directory needs a restart to be watched. That
  last one is a limitation this session **cannot** verify away, so it is recorded in the ADR and the
  handoff as a documented mechanic rather than dressed up as an observation.
- **The skills caught a defect in their own commit, via the trap they document.** `ruff format --check .`
  read **green (458 files)** before commit — from a stale **0.15.8** in `/root/.local/bin` shadowing the
  **0.16.1** `pip` had just installed to `/usr/local/bin`. The two differ in *scope*, not style: 0.16.x
  also formats fenced `python` blocks **inside markdown**, so the same tree is **458** files to one and
  **867** to the other, and `render-verify/SKILL.md`'s python recipe would have failed CI (which
  resolves `ruff>=0.6` to latest). Found by asking "is the binary on PATH the one I installed?" —
  `which -a ruff` vs `pip show ruff`. **This is 2026-07-29 cont.3 ("a green gate proves nothing if the
  binary isn't the one CI runs") in a new costume: that time it was a stale wheel, this time a
  shadowed linter.** The generalised rule now lives in the `full-gate` skill with the measured file
  counts: *a version check is part of the gate, not a preamble to it.*
- **And the `pgrep -f` self-match trap fired on me the same hour, in a new costume.** A waiter built as
  `until [ ! -d /proc/$(pgrep -f "pytest -q" | head -1) ] || ! pgrep -f "[p]ython …"` printed
  **"SUITE FINISHED"** while pytest was still burning CPU (PID 18033, 9:12). The bracketed clause was
  correct; the *unbracketed* one self-matched the waiter's own command line and `head -1` picked a PID
  that had already exited, so `! -d /proc/<pid>` went true. **The documented trap is "pgrep finds
  itself"; the sharper form is "a compound condition built on a self-matching pgrep can report the
  OPPOSITE of the truth."** Cost nothing only because the signal was confirmed with `ps` before being
  acted on — *never act on a completion signal you built yourself without an independent check.*
- **A stated limitation is a standing invitation to measure it — and this one fell within the hour.**
  The commit went out saying "this session cannot observe the skills loading," reasoning from the
  documented mechanic (*a newly created top-level skills directory needs a restart to be watched*).
  Minutes later all seven appeared in the live skill listing with **no restart**, and the listed
  `cui-guard` text was the **edited** description — so the loader was re-reading from disk, not
  replaying a snapshot. The caveat evidently governs a skills directory created outside an
  already-watched parent (`.claude/` existed; only `.claude/skills/` was new). **The lesson is the
  same one ADR-0343 bought, pointed at myself: when a record names the evidence it lacks, that
  sentence is the experiment.** Corrected in the ADR and handoff with the superseded claim left
  VISIBLE — a limitation quietly deleted teaches nothing, and reading *"stated, then measured away"*
  is how a future session learns the move.
- **Two concurrent sessions minted the same ADR number, and the drift guard was structurally blind to
  it.** #527 (skills) and #528 (logging isolation) each branched from `1119162`, each took
  "highest + 1", and both produced **ADR-0344**. `_latest_adr_number()` takes `max()`, so duplicates
  both resolve to `344`, and both durable docs legitimately contain `ADR-0344` because *both* PRs wrote
  it — **all four existing assertions pass over a corrupted record.** An ADR number is a *cited
  identifier* here (handoffs, logs, commits, PR bodies, code comments, the testimony narrative), so a
  duplicate is not cosmetic and cannot be fixed later without rewriting published history.
  `test_adr_numbers_are_unique` now asserts the property. **Proved able to fail with the REAL colliding
  filename: 1 failed, 4 passed** — and the four green ones are the finding, not a footnote: they are the
  measurement that the old guards could never have caught it. Lesson: **"highest + 1" is not a
  concurrency-safe allocator**, and a guard derived via `max()` is blind to duplicates by construction.
  Sub-lesson on the fix itself: **do not mint a new ADR number to record a fix for ADR-number
  collisions** — taking 0345 would have collided with the renumber #528 was just asked to make. A guard
  that enforces an existing convention does not need a new decision record.
- **A skill is a checklist, never an oracle.** Each rule cites the ADR or lessons date that bought it
  so a future session can verify it against the code; per ADR-0240 anything parity-, engine-,
  testimony- or CUI-relevant is still re-validated by the lead before it lands.

### 2026-08-03b — An audit that names its own blind spot is telling you the experiment to run
- **The three UNSURE rows of the 2026-07-29 falsy-zero sweep sat open for five weeks, and the sweep
  had already written down how to close them:** *"I did not execute the rendered page."* Not a
  hedge — a **protocol**. Rendering the two pages settled all three inside an hour, and all three
  fabricated. **When a prior finding states the evidence it lacked, that sentence IS the task
  definition.** Re-reading the source for a sixth time would never have resolved it, because the
  answer was never in the source: it was in the template's `is not None` on the line below.
- **The defect shape worth naming: a self-contradiction inside one viewport.** On `/cei`, the
  takeaway said *"No month could be CEI-scored"* and the KPI cards said *"—"* — both correct —
  while a panel between them drew *"Latest scored month · 0 planned in the month"*. Nothing was
  wrong with the data or the engine; **one consumer of a nullable field forgot it was nullable.**
  This class is invisible to a grep (the `or 0` looks like every other `or 0`) and invisible to a
  unit test of either component, but it is *glaring* the instant you render. Cheap, high-yield
  check: for any page mixing an em-dash KPI strip with a chart, render an input where the figure is
  absent and see whether the two halves still agree.
- **A matching count is not an identification — the second consecutive session to pay for it, in a
  new costume.** Last session it was 6 test failures matching 6 fixed files (4 were unrelated
  installer lockstep). This session it was **118** WBS rows reading `0%` matching a suspected
  fabrication; re-deriving the population per value cut it to **19**, with 99 honest zeros. The
  generalization: *a number that matches your hypothesis is the moment to re-derive it, not the
  moment to write it down.* Same discipline as the standing rule "a number written mid-session is
  not a measurement".
- **Verify the premise of the queue item before working it.** The handoff said "the 3 falsy-zero
  rows"; before touching them, the 4 supposedly-CLOSED BUG rows were re-checked. Three were fixed —
  but the fourth, `resources.py`'s `or [sd]`, is **still in the tree on purpose**: ADR-0306 paired
  it with the `over_allocated` fix, whose docstring names the non-working-day bucket as a case it
  must now *surface*. Had that been "fixed" on the strength of the audit table alone, it would have
  re-hidden the exact over-allocation ADR-0306 exposed. **A stale audit row and a deliberate
  exception look identical from the table; only the code says which.**
- **Read the emitter before writing the parser.** `_stat_cards` emits **value THEN label**, so the
  session's first KPI probe — a regex scanning forward from each label — reported the *next* card's
  value and claimed the page said `Planned = 0` when it said `—`. Caught only because the results
  were internally absurd ("CEI month = 0"). A scraping regex over your own templates is a piece of
  code that can be wrong; sanity-check it against a case whose answer you already know.
- **A revert that fails the whole module proves nothing.** Two independent reverts were run, one
  per surface: the `/cei` revert failed 2 of 11 and the `/groups` revert failed 6 of 11, each
  leaving the other surface's tests — and its own true-positive twin — green. N-of-N failing is
  also what one test copy-pasted N times looks like.
- **"Build the wheel before the gate" is necessary but not sufficient.** Last session's lesson was
  followed — wheel + nine installers built at v1.0.159 before the suite — and the gate still failed
  on `test_embedded_wheel_is_in_lockstep_with_the_source_tree`, because a **three-line comment
  edit** landed afterwards and the test compares **byte-for-byte**. The sharpened rule:
  **REBUILD AFTER THE LAST BYTE OF `src/` CHANGES — a comment is a byte.** The recovery was cheap
  only because the failure was *predicted and named* the moment the edit was made, rather than
  triaged from a summary line 27 minutes later. Corollary worth keeping: when you knowingly
  invalidate an artifact mid-session, write down which test will fail before it does — that turns a
  red gate from a surprise into a checklist item.

### 2026-08-03 — "Denominated in dates" is not "a time axis" (ADR-0342, the DD-line gap closes)
- **The pending list was 8. Six of the eight were not work at all** — they were two
  misclassifications wearing a date's name, and both were caught by *rendering* rather than by
  reading the bucket they sat in.
  - `margin_dashboard`'s burn-down declared `xLabel: "Status date"`. Rendered in chromium with
    deliberately IRREGULAR status dates (1 week, 1 week, then **15** weeks apart) it spaced all
    four versions **evenly** — the 15-week jump got the same pixel width as the 1-week gaps, and
    two ticks both read "2026-03". It is one slot per loaded version: `margin.js`'s categorical
    axis, mislabelled. Its sibling erosion chart, in the SAME module, is linear in milliseconds
    and extends its domain to the projected zero-margin date, so the data date is a real and
    genuinely useful position there. **One module, two charts, two opposite answers.**
  - The five SRA "Finish date" charts plot a *distribution over a simulated outcome*. Measured:
    schedule status date **2026-08-27**, `/api/sra` CDF domain **2028-01-21 → 2028-01-28** — the
    data date is ~17 months to the LEFT of a 7-day, index-spaced window. Clamping a marker to the
    left edge would assert the data date IS the earliest simulated finish (Law 2). The tell was
    already in the tree: `sra_jcl.js`'s SIBLING cost axis was *already* excluded, and it is the
    same joint distribution with the other variable on x.
- **Lesson (generalizes → Part V/VI): the unit of a quantity is not its semantics.** A date-valued
  axis can be categorical (one tick per version), an outcome distribution (one tick per simulated
  finish), or a calendar — and only the last one has a place to put "now". Ask *what one step along
  this axis means*, not what the values look like. The `ai/qa.py` identifier-before-derivation
  ordering is the same shape: check what a token IS before checking what it looks like.
- **The revert discipline paid again, and the discriminating revert is the one that taught.**
  Neutering the shared helper failed all 4 render tests while all **34** source-ledger tests kept
  passing — which is itself the finding: *a source census cannot catch a broken helper*, so the
  render module is not redundant with the ledger. Then removing ONE caller (`resources.js`) failed
  exactly 1 and passed the other 3. And a third revert on the CSS alone (`--bad` → `--accent`)
  failed 4 including the ledger's design-system test — style assertions really are silent without
  their own revert.
- **A host list guessed from the ledger's keys under-reported by two.** `curves.js` has ONE
  `axisTitles` call site in source and renders THREE charts through it (`#finishesChart`,
  `#dataDateChart`, `#slippageChart`). The first render test asserted 4 hosts and failed on
  `curves.js: 0` — not a code bug, a wrong selector. **Source call sites and rendered charts are
  different populations; probe the page for the second one.** (Fixed by listing every `[id]` that
  contains an `svg` on a live `/mission` and reading what came back: 6 markers, 6 hosts.)
- **A MATCHING COUNT IS NOT AN IDENTIFICATION — the near-miss of the session.** The suite showed
  6 failures; I had just fixed 6 test files; I wrote that the 6 were mine and was about to treat
  the run as explained. They were not the same 6. Mapping the progress-output indices back to
  `pytest --collect-only -q` showed **4 of them were `tests/installer/test_installers.py`** — the
  embedded-wheel-in-lockstep-with-the-source-tree checks, failing because static assets and the
  version had changed and the wheel had not been rebuilt yet. Only 2 were mine. **Lesson: when a
  count matches your expectation, that is a coincidence until you have the NAMES.** The cheap
  identification, worth remembering: strip the `[ nn%]` suffixes from `-q` progress output, take
  the indices of `F`/`E`, and read those lines out of `pytest --collect-only -q` — it works
  mid-run, without waiting for the summary.
- **Also:** `pytest --timeout=300` is not available here (no `pytest-timeout`), and the arg error
  exited **0** through the pipeline — an exit code from a `| tail` pipeline is the tail's, so a
  "passing" background run can be a usage error. Check for the summary line, not the status.

### 2026-08-02g — A grep count is not a census, in BOTH directions (ADR-0341, the DD-line ledger)
- **The same mistake, three times in one session, and the third time I made it in a handoff.** A
  `grep -ci "data.date"` census said 4 charts lacked a data-date marker; the real number is 8,
  because the grep counts MENTIONS — comments, `statusDate` variables, legend text. I then wrote a
  byte-exact detector matching the one implementation I had read (`cei.js`), and it failed the
  OPPOSITE way: it reported two implementations where there are four, missing `drift.js` (which
  labels its marker only in a legend note) and `scurve.js` (which appends the date to the label).
  **Lesson (generalizes → Part V): a loose detector over-reports and a tight one under-reports, and
  BOTH read as authoritative. Anchor on the thing every implementation must write deliberately —
  here the `//` comment naming the block — and then RUN it against the tree and read what comes
  back. Deliberately do NOT anchor on style when the styles are what you are measuring.**
- **Derive the pending list; never declare it.** `DD_PENDING` is computed from the tree and compared
  to the record, so it cannot overstate the work (a fixed entry nobody removed) or understate it (a
  chart that lost its marker). A declared list is silent in both failure modes. This is the property
  `DOM_PENDING` earned the hard way one ADR earlier, applied from the start this time.
- **When N tests cover N subjects, revert one SUBJECT, not just the shared thing** (carried forward
  from ADR-0340 and applied again): reverting `histogram.js`'s xLabel to a date proved the exclusion
  list cannot shelter a chart that genuinely plots against time — a property no amount of reverting
  the detector could show.
- **Two slicing bugs, both invisible to reading.** Slicing from the first occurrence of a phrase
  read `cei.js`'s DOCSTRING rather than its code (the header comment uses the same words), and a
  fixed-size window over-ran into the next block — harmless for three modules and wrong for the one
  whose block is short. **Lesson: a text window over source needs a real terminator, and the module
  that breaks it is the one shaped differently from the one you developed against.**
- **A ledger can record a violation without blessing it.** Nothing in the tree matches the design
  system's DD-line rule (none is red, no label is uppercase, all hard-code a type size). Pinning the
  CURRENT state means closing any part of the gap FAILS the ledger and forces it updated in the same
  commit — the PENDING pattern applied to a spec deviation rather than to missing work.

### 2026-08-02f — Where a shared helper LIVES is a correctness question (ADR-0340, DOM captions)
- **The bug that was one decision away, and would have been silent.** `chartframe.js` owns the SVG
  caption helper, so it is the obvious home for the DOM one. It is the wrong home: the layout emits
  `chartframe.js` **after `</main>`**, every captioned table is built by a script **inside** the
  body, and `whatif.js` renders **synchronously at parse time**. A `window.SFChartFrame.tableCaption`
  would have been `undefined` at the moment whatif draws — its two grids would render uncaptioned
  **with every source-level assertion in the suite still green**, because a source pin proves a call
  EXISTS, never that it was REACHED. Caught by reading the layout's script order before writing the
  helper, not by a test. **Lesson (generalizes → Part VI): before adding a function to a shared
  module, check WHEN that module loads relative to its callers. For a browser, "which file exports
  it" is a load-order decision wearing an architecture costume.**
- **The single-caller revert is a different instrument from the all-or-nothing revert.** Neutering
  the helper failed 11 of 11 chromium tests — satisfying, and nearly uninformative: it is exactly
  what a suite would do if all eleven tests were coupled to one global and only one module were
  really covered. Removing **one caller** (`whatif.js`) failed **5 and passed 6**, which is the
  proof that each test tracks its own module. **Lesson (generalizes → Part III): when N tests cover
  N subjects through a shared dependency, revert the SHARED thing to prove they bite, then revert
  ONE SUBJECT to prove they discriminate. The first revert alone cannot distinguish "N tests" from
  "one test run N times".**
- **A remaining-work ledger must be re-verified against the code, not just worked down.**
  `sra_risk.js` sat in `DOM_PENDING` for four ADRs as "a DOM visual awaiting a caption". It builds
  no DOM at all — no `createElement`, no `appendChild`, no `innerHTML`. It could never have been
  captioned, so the ledger had overstated the work by ~14% since it was written, and the honest
  close was a **re-triage to `EXEMPT`**, not a caption. **Lesson: an inherited ledger entry is a
  claim like any other (READ EVERYTHING, ASSUME NOTHING). This is also the argument for named lists
  over counts — a count would have been quietly wrong and unfalsifiable; a named list let one read
  of one file settle it.**
- **A convention that survives one caller can still be unimplementable at seven.** ADR-0326's
  inline `el("caption", {class:"ch-atd"}, …)` was fine for `workbench.js` alone. The other six
  modules' local `el()` helpers take **three different signatures**, so keeping the inline form
  would have forced a detector regex that accepted all three — **looser than the rule it enforces**,
  the recurring vacuous-gate shape #4. Promoting to one helper was the cheaper answer AND the
  tighter gate. **Lesson: when the test you would have to write must get looser to accommodate the
  code, that is the code telling you to unify it.**
- Tooling: **`pgrep -f <pat>` self-matches exactly like `pkill -f`** — a wait-loop polling for its
  own pattern never terminates. Same family as the already-recorded `pkill` trap; use `[p]ytest`,
  or just let the background task's own completion notification arrive.

### 2026-08-02e — The assertion was looser than the rule, so it could not fail (ADR-0339, `/sra`)
- **The adversarial audit found six real defects in code that had already passed a 14-revert proof
  pass.** The reverts prove a gate can fail; they say nothing about the states nobody wrote a gate
  for. Every one of the six lived in an unexercised SESSION STATE — no solvable version, a
  cost-loaded file, an excluded version, a non-empty risk register. **Lesson: "I proved my tests can
  fail" and "I tested the feature" are different claims. Enumerate the states the code branches on
  and render each one; the branch you never rendered is where the false statement is hiding.**
- **The most dangerous defect was a link that was correct in every state I had rendered.** `⤓ EXCEL`
  pointed at `/export/xlsx/sra`, which is real — but that endpoint answers **400** when no version
  solves, and in that state the whole page still offered ten of them. **Lesson: "the endpoint
  exists" is not the rank-3 test. The test is "the endpoint answers, in THIS page's current state" —
  a link's validity is a function of session state, not of the route table.**
- **A finding being right about the flaw and wrong about the fix is normal; adjudicate both.** Of
  nine audit findings, six were real, and three were not — two mirrored the page's own pre-existing
  semantics (changing them would have been a silent behaviour change wearing a UI-conversion label),
  and one was right in a way I had not expected: two of my own assertions compared only module
  constants. **Lesson: re-verify every finding against the code before touching anything, and when a
  reviewer is right about your own test being decorative, delete the assert rather than defend it.**
- **Fourth consecutive PR whose revert pass found a gate that could not fail — and this was a new
  shape.** `test_the_sra_takeaway_quotes_figures_the_page_renders_below_it` searched the KPI strip
  for "the label, then the number" with `.*?` under `re.DOTALL`. That dot-star spans the **whole
  six-card strip**, so any card's digit satisfied any label. Rewriting the headline to quote two
  figures the page never renders left it green. **Lesson: when a rule says "this figure belongs to
  that label", the assertion has to bind them. A regex whose wildcard can cross the boundary the
  rule is about is not testing the rule — it is testing that both things exist somewhere.** Parse
  the structure into pairs and compare exactly; `re.DOTALL` plus `.*?` across a repeated element is
  the tell.
- **The carried line-count was attributing 295 of `/sra`'s ~550 lines to a function that does not
  render the page.** `_sra_report_blocks` builds the **`.docx` export**, not the HTML. Nobody had
  checked which call site it had; the number had been copied forward across several handoffs.
  **Lesson: an estimate assembled from function lengths is only as good as the claim that those
  functions are on the path. Confirm the call site, not the symbol name.**
- **Rank 3 ("never a dead link") was free on three routes and only bit on the fourth.** Every panel
  on `/briefing`, `/brief` and `/risks` had its data in the page's workbook, so ⤓-count == strip
  count automatically and the rule looked satisfied without ever being exercised. `/sra` has two
  panels whose data is genuinely not in that workbook (guidance prose; JCL on a file with no cost
  loading). **Lesson: a rule that has never cost you anything has never been tested. Assert the
  SHORTFALL, not just the presence — otherwise "give everything a ⤓ for consistency" passes.**
- **A style probe that reads `querySelector('.panel-head')` cannot tell 1 from 12.** Removing the
  head strip from three `/sra` panels left the four-theme probe green, because another panel's head
  was still first in the document. It is not vacuous — two CSS reverts fail it on every route — but
  its per-route strength is "at least one head renders". **Lesson: know what a passing style test
  actually proved. Pair it with the markup census that counts, and probe any NEW strip shape
  separately** (here, the ⛶-with-no-⤓ strip got its own four-theme test).

### 2026-08-02d — A rule tested on one route is not tested; and the gate I wrote found a defect in my own headline
- **The revert discipline caught a coverage hole no amount of reading would have.** Dropping
  `/risks`'s takeaway h1 — a Definition-of-Done requirement — failed **nothing**, because the
  takeaway test read `/brief` only. Both routes were converted in the same style, both were "in the
  test file", and the suite was green. **Lesson: a per-route rule needs a per-route assertion. A
  test that loops over `pages.items()` looks like coverage; a test that hard-codes one key is
  coverage for one key, and the difference is invisible until you break the other one.**
- **Writing that missing gate immediately exposed a real Law-2 defect in code I had just written.**
  The `/risks` headline quoted `len(findings)` — a SUM of three counts that were each rendered
  separately and never as a total. `_utility_takeaway`'s own contract says every figure in a
  headline must appear again further down the page so the reader can verify it, and mine could not
  be. Fixed in the render, not the test. **Lesson: the act of writing an honest gate is itself a
  design review — if the assertion is awkward to write, that is usually the code telling you the
  property does not actually hold.**
- **Estimates about someone else's code decay silently.** `/sra` was carried in the handoff as "13
  panels"; it renders **15**. The number had been repeated across several handoffs without being
  re-measured. **Lesson: a figure that travels through documents needs a re-measurement stamp, not
  a citation — and "approximately" in a handoff (like CC-01's "~74 sites") should be read as "this
  was never verified", because that is what it means.**
- **Rename the test file when its scope outgrows its name.** `test_ch12_panel_contract.py` asserting
  on a chapter-11 route is a name that lies, and names that lie are how the next person misses that
  coverage already exists. Renaming to `test_act3_*` cost one `git mv`. **Lesson: a misleading test
  filename is a bug with a very long fuse.**

### 2026-08-02c — The measurement corrected the work list twice before a line was written
- **Two of the four "unconverted pages" facts in the queue were wrong, and both errors came from
  grepping instead of rendering.** Rendering every report page and counting its contract markers
  showed (a) **`/driving-path` is not an unconverted page at all** — its all-zeros reading is its
  EMPTY STATE with no target UID entered, and `/path` is the populated variant, already converted;
  and (b) a `<div class=panel[ >]` regex **silently misses the quoted form** `<div class="panel
  brief-doc">`, which under-counted `/briefing` by three panels. **Lesson: for a UI census, measure
  the OUTPUT, not the source — and when you write the matcher, enumerate the spellings the codebase
  actually uses before you trust a zero.** A count that is quietly wrong is worse than no count,
  because it becomes the baseline everything downstream is compared against.
- **The bug worth catching this round was invisible in every default configuration.**
  `ai_polish.js` replaces the WHOLE of `#briefingBody` with what `/api/ai/briefing` re-renders. A
  provenance chip built *inside* the render function would therefore vanish the instant a local
  model was active — no error, no layout shift, just a briefing wearing no provenance, in the one
  configuration the suite never exercises by default. Making the chip a **parameter** both call
  sites pass is what fixes it. **Lesson: when a fragment of a page is re-rendered by a second
  endpoint, everything that fragment carries has to be supplied by BOTH callers — and the test has
  to drive the second endpoint, because the first one will look perfect forever.**
- **A theme assertion that has never been made to fail is decoration.** The four-theme
  computed-style probe passed on the first run, which proves nothing on its own; two CSS reverts
  (jarvis hiding the tool strip, apollo rendering the chip fully transparent) were needed to show
  it discriminates. This is the same shape as yesterday's vacuous residue gate, in a different
  medium. **Lesson: any assertion about rendered appearance needs a deliberate ugly-render revert
  before it counts — the failure mode of a style test is silence, not noise.**
- **Sizing before choosing changed the plan, cheaply.** Measuring the four pages' rendering
  functions (`/sra` ≈550 lines vs chapter 12's ≈180) turned "do them in the order they were listed"
  into "do the coherent 180-line chapter first, give `/sra` its own PR". Two minutes of counting
  bought a reviewable diff. **Lesson: when a rule says "one X per PR", measure X before committing
  to a batch — the listed order is rarely a size order.**

### 2026-08-02b — A `-k` filter deselected the test the revert was aimed at; and a gate that the file-unlink made vacuous
- **The able-to-fail discipline nearly gave a false green, twice in one change, both times through
  the harness rather than the code.** First: the revert that removes launch-clearing was run under
  `pytest -k "dead_run or no_run_marker or …"`, and the filter silently **deselected the very test
  it targeted** (`…a_killed_runs_cache_empties_it` contains neither substring). The output read
  "1 failed, 3 passed, 23 deselected" and looked like a clean single-gate result. **Lesson: when
  proving able-to-fail, run the whole module — never a `-k` subset.** A filter you wrote from
  memory of the test names is one typo away from proving nothing, and the failure mode is silent.
- **Second: a gate that could not fail because the code under it destroys its own evidence.** The
  "a clean quit leaves no claim behind" test passed against a build whose `clear()` never released
  the claim — because `clear()` **unlinks the database file**, so the marker vanishes with it
  either way. The explicit `DELETE` only matters on the *other* path, the Windows fallback where an
  open reader refuses the unlink and the tables are emptied in place. **Lesson: when the operation
  under test has two implementations, ask which one your fixture actually exercises** — and if the
  cheap path erases the evidence, force the other one and assert the precondition (`db.exists()`)
  so the test cannot drift back to proving nothing.
- **This is the fourth ADR in a row where a gate had to be run against a revert before it was worth
  anything.** The pattern is now unmistakable: writing the assertion is the easy half; the half
  that finds the vacuous gates is *executing the counterfactual*. Both of this session's near-misses
  were invisible to review and to a green run.
- **A design lesson that generalizes beyond this repo: `os.kill(pid, 0)` is not a portable liveness
  probe.** It asks a question on POSIX but on **Windows it terminates the target** — a probe that
  kills what it probes. Combined with pid reuse, that ruled out the pid-based design entirely; a
  random per-process token needs only an equality test and carries no platform behaviour at all.
  **When you only need identity, do not reach for something that also carries semantics.**
- **Process lesson that paid off: asking cost one turn and changed the design.** ADR-0335 flagged
  this residue window as the operator's call rather than fixing it unilaterally, because the
  obvious fix was "clear at launch" by another name — the one shape the approved wording forbade.
  Presenting the four options with the trade-offs stated got a decision (the dirty flag) that is
  strictly better than what either side would have taken alone. **Flagging a boundary is not
  stalling; taking it unilaterally is how you ship a change that has to be reverted.**

### 2026-08-02 — The obvious hardening was the regression, and the residue test was vacuous
- **`PRAGMA secure_delete=ON` looked like textbook Law-1 hardening for the CUI disk cache. Measuring
  it killed it.** It zeroes every deleted byte in place at **~12.5 ms/MB**: **26.08 s** to clear a
  1 GiB cache — on the *quit* path, and **past ADR-0334's 20 s handover budget**, so the very next
  launch would have raised `PortUnavailable` and refused to start. The fix that previous session
  shipped would have been regressed by this session's "hardening". Deleting the database FILE does
  the same job in **0.12 s** and removes strictly more (the whole file, not merely its pages).
  **Generalizable: for erasure, completion probability is part of the security property. A slow
  erase that gets interrupted leaves more behind than a fast one that finishes** — and "more
  thorough per byte" is not the same as "more thorough".
- **A test that cannot fail is not a gate, and this one hid behind a compile flag.** The natural
  assertion for "the cache was cleared" is *the activity names are no longer in the file bytes*. On
  this box it **passes no matter what the code does**, because Debian compiles sqlite with
  `SQLITE_SECURE_DELETE` ON, so even a bare DELETE scrubs. Two independent audit lenses reached
  **opposite** conclusions on disk residue for exactly this reason — one probed the platform
  default, one forced it off. Only the revert experiment exposed it: reverting to a bare DELETE left
  the test green. The gate now leads with **reclaimed file size**, which discriminates on every
  platform. **Generalizable: when an assertion depends on a platform/compile default, it is testing
  the platform, not your code — find the property that holds everywhere.**
- **The able-to-fail ritual caught FOUR vacuous gates today, and only because it was actually run.**
  Besides the residue test above, the byte-cap test used an accented-Latin payload at 1.15
  bytes/character; rounding to whole rows landed the *buggy* character-counting code on the *same*
  answer as the correct code, so it passed against the very bug it was written for. Fixed with a
  3 bytes/character payload **plus an assertion on the fixture's own ratio**, so it can never
  silently stop discriminating. **Generalizable: a test built on a fixture whose margin is small
  relative to its rounding is not testing what its name says. Assert the property that makes the
  fixture discriminating, not just the outcome.**
- **And one revert was wrong the first time.** The first attempt left the VACUUM in place while
  removing only the unlink, so the behaviour under test was still present and the green result
  looked like a vacuous test. **Reverting the caller is necessary but not sufficient — confirm the
  revert actually removed the behaviour the test names**, or the ritual quietly certifies nothing.
- **Two more vacuous gates, same family, different mechanism.** The "cleared even when the cache
  cannot be opened" test corrupted the database by overwriting the WHOLE file — which destroyed the
  payload in its own fixture, so it passed no matter what the code did (fixed: smash only the
  16-byte header, and assert the content is still present before clearing). And the migration test
  only ever exercised the success path, where verifying the ALTER and not verifying it agree; the
  branch that mattered needed a connection stub whose ALTERs are lost to a lock. **Generalizable:
  the two ways a gate goes vacuous are (i) the fixture's setup already achieves the outcome, and
  (ii) the test only walks the path where the bug and the fix behave identically. Both are invisible
  until you revert the code and watch it stay green.**
- **The audit's best catches were in MY OWN new code, not in the old code it was pointed at.** Four
  real defects, none of which the tests I had already written would have caught: the `ALTER`
  migration suppressed by exception type, so an ALTER lost to a lock looked exactly like a harmless
  duplicate-column race and left the schema behind while reporting success; `prune()` returned a
  count of rows its own rolled-back transaction had not actually removed; `clear()` short-circuited
  on `_ready` and reported "nothing left behind" for a corrupt database still full of schedules; and
  the age window had no upper bound, so a backwards clock jump made a row **immortal** rather than
  late — **a case my own code comment explicitly claimed was safe.** *Generalizable: the comment
  asserting an edge case is handled is exactly the place to point a reviewer, because it is the one
  claim nobody re-derives.*
- **The parallel audit paid for itself precisely where intuition was weakest — the boring edges.**
  Beyond the two blockers, it surfaced three real Law-1 gaps nobody would have thought to look for:
  `VACUUM` writes its rebuild to a **plaintext transient in `/var/tmp`**, outside the directory the
  module documents as its boundary; the WAL can hold the rebuild while pre-prune pages stay legible
  in the main file; and the cache was created **world-readable `0644` in a `0755` directory**. None
  are exotic — all three are defaults doing what defaults do. **Generalizable: when the requirement
  is "this data does not persist", enumerate every file the storage engine touches, not just the
  one you named.**
- **"We already guard that" deserves re-reading, not recall.** ADR-0263's `wipe_gen` was believed to
  stop late writes re-populating the cache. It does — for **wipes**. Only `/session/wipe` bumps that
  generation, so a *shutdown* was completely uncovered, and an import finishing during uvicorn's
  drain wrote 181 KB of parsed schedule straight back into a cache that had just reported itself
  clear (reproduced end-to-end before fixing). **The fix went on the cache OBJECT (`seal()`), not on
  the two call sites** — same inversion as 2026-08-01j: covering a future write site by mechanism
  rather than by whoever remembers.
- **Exit hooks are not interchangeable, and only measurement says which fire.** Measured per signal:
  **SIGTERM runs NOTHING** — not `finally`, not `atexit` (exit `-15`) — because uvicorn handles it
  gracefully and then `capture_signals` **re-raises the captured signal**, killing the process
  before `serve()` returns. SIGINT survives only because `serve()` already suppresses
  `KeyboardInterrupt`, a line written for an unrelated reason years earlier. The ASGI **lifespan**
  hook is the only one that covers a macOS/Linux logout or system shutdown. **Generalizable: never
  reason about cleanup coverage from the shape of the code — send the signals and read the exits.**
- **Scope honesty beat scope creep.** The measurement showed the age cap barely bites (a clean quit
  clears everything, so hard-kill residue really survives *until the next clean session*, not 24 h).
  The deterministic fix — drop every row not written by the current launch — is **clear-at-launch by
  another name**, which the operator's approved wording forbids. Flagged in the handoff as their
  call rather than quietly redefining their decision.

### 2026-08-01j — A list of things to clear is a leak with a delay fuse
- `/session/wipe` reset fields by **naming** them. That is correct exactly once — on the day it is
  written. Measured today: **72 declared fields, 27 of real operator state surviving a "wipe"**,
  including the entire SRA setup, the whole JCL configuration, and `dcma_acumen_parity`, a flag
  that changes what the engine *computes*. Nobody removed anything; fields were simply added over
  months and the handler was never the place people thought to look. **The generalizable rule: when
  correctness depends on a human remembering to update a list, invert the default.** `reset()` now
  restores every field and preserving one requires naming it — so the next field added is safe
  because of the mechanism, not because of anyone's diligence.
- **Severity came from the KEY, not the field.** `sra_factors` and `sra_bcwc` are keyed by
  UniqueID, so a surviving map is not stale trivia — load a different project and it silently
  adopts the previous project's risk inputs wherever UIDs collide. When triaging "leftover state",
  ask what the data is keyed by: shared-key state crosses tenants silently, unique-key state
  usually just looks wrong.
- **The right revert is the CALLER, not the API.** The first able-to-fail attempt reverted both the
  new `reset()` and its caller — the tests then failed with an ImportError, which proves nothing
  about behaviour. Reverting only the handler produced the honest failure: `assert {7: 3} == {}`,
  the exact per-UID factor that would leak. When a change adds an API *and* a call site, revert the
  call site to prove the defect is real.
- **A fix can be right while its test is wrong.** The browser assertion demanded
  `sf-story-visited` be *absent* after the launch sweep; it is not, because `story.js` legitimately
  re-records the chapter being viewed on that same load. The failure looked like the fix not
  working. Before weakening a fix to satisfy a test, check whether the test asserts something the
  design never promised — here the real property was "nothing from the previous project remains".
- **"Clear everything" is not automatically the safest option.** A blanket `sf-`/`sf.` localStorage
  sweep would have un-muted the boot hum and reset the theme on every launch. Session state and
  operator preferences live in the same namespace and must be split by intent, not by prefix.
- **Do not amend published history to satisfy a hook.** After the squash-merge the stop hook
  flagged the orphaned branch commits as unverified and suggested amending them. Amending would
  have forked the branch from `main` and broken the CUI guard's `inherited_from_main` rule; the
  correct response was restarting the branch from `origin/main`, which is already the documented
  procedure. A tool's suggested remedy is a default, not an instruction — check it against the
  repo's own rules first.

### 2026-08-01i — A test can measure the wrong thing for eleven batches and stay green
- The axis-caption convention shipped **eleven batches** and a four-theme × three-scale measured
  pass, and every one of them was blind to the defect that mattered: a caption drawn *over a
  histogram bar* prints at **1.17:1**. The pass measured contrast against the element's resolved
  CSS `background` and overlap only against sibling `<text>` — so `<rect>`/`<polyline>` ink was
  invisible to *both* checks. It measured **text vs text and called it legibility.** The lesson
  generalizes past captions: when you write a check, name the failure it is supposed to catch and
  then ask what the check actually reads. Ours read the *stylesheet's* backdrop, not the *painted*
  one, and those differ exactly where charts are interesting.
- **Corollary — an assertion whose antecedent is almost always true is a markup check in
  disguise.** "Ink is under the caption, so the halo must be set" sounds like a measurement, but
  ink is under **792 of 1008** renders, so it decays toward `assert rule in stylesheet` — the very
  ADR-0304 anti-pattern the file exists to prevent. The honest version screenshots the caption and
  measures the modal colour of its own box. Cost: one PNG decode (stdlib `zlib`, since Pillow is
  not a dependency). Value: it failed on the real defect at 1.17:1 and *discriminated* — the one
  caption with no bar behind it still read 3.07:1 in the same run.
- **A stray `*/` is a silent, total CSS failure.** Putting new rationale outside the closing
  comment marker made the parser error-recover and swallow the entire `.ch-at` rule.
  `node --check` does not read CSS, ruff and mypy do not read CSS, and a source grep still found
  the text. Only reading **computed style from a real render** caught it — the same principle as
  ADR-0304's measured box, applied to a stylesheet.
- **Read the CSS before assuming a colour.** The draft fix painted a blanket white halo; two of
  the three chart families are not on white (`.res-svg` and `.evo-gantt svg` use
  `var(--gantt-canvas)`). The token indirection (`--sf-ch-canvas`) is not decoration — it is what
  makes one rule correct on three different backdrops.
- **A bug that cannot reproduce in development will not be found by development.** The
  session-retention defect needs a *fixed* port; the deployed shortcut pins 8321 while every dev
  launch takes an ephemeral one. Same code, different origin, opposite behavior. When an operator
  reports something the team cannot reproduce, check whether the deployment differs from the dev
  path *in configuration* before doubting the report.
- **Adversarial review pays even when the plan is careful.** Red-teaming the approved plan
  overturned four of its proposed fixes before any of them were built — most sharply, that pausing
  the heartbeat to save CPU would have let `idle_grace` shut the tool down after ten minutes
  minimized and **lose the operator's whole session**: a data-loss defect introduced by a
  *performance* item. Also: agents that die mid-run must never be counted as agreement — 9 of 17
  audit verifiers died on credit exhaustion and the harness bucketed their findings as "refuted"
  by a falsy check. Unverified is not cleared.

### 2026-08-01h — A recorded prerequisite can hide a false premise of its own (batch 3c-ii)
- The 3c-i handoff recorded 3c-ii's prerequisite as "teach the visual harness to CLICK the Run
  buttons (#jclRun, #ssiRun) on /sra" — accurate, and still understated in a way that would
  have sunk the naive build: **the golden pair cannot exercise those panels at all.** The JCL
  panel is cost-gated (`cost_loaded_total > 0`, the honest-SCL rule) and Project2/Project5
  carry no budgeted cost, so the golden `/sra` renders NO `#jclRun` and no `sra_jcl.js` tag —
  a harness that "clicked the buttons" there would have waited on a button that does not
  exist. And with no Best/Worst spread set, `/api/sra/ssi` returns a ONE-point S-curve —
  captions measured on a degenerate chart. Ten minutes of empirical probing (boot the app with
  the goldens, GET the page, hit both APIs) surfaced both facts BEFORE any harness code was
  written. Lesson (the 2026-07-31 "a handoff is a claim, not a fact" lesson, recurring in a
  new costume): a prerequisite recorded by a PRIOR session is still a claim — re-derive what
  the fixture can actually RENDER before building measurement on top of it. The fix was the
  ADR-0325 dedicated-serve precedent generalized: a clicked cell gets its own serve
  (`served_sra`, synthetic cost-loaded + `sra_bcwc` spread) and the golden cell stays
  byte-identical to what the prior batch measured.
- Anti-masking pairs with clicking: on a page whose self-running charts already caption, "some
  captions rendered" is a DEAD assertion for an on-demand panel. The strict per-host wait
  (`#jclCharts text.ch-at`, never suppressed) plus a per-route caption floor (12 = 6 charts
  × 2) is what makes the clicked cell falsifiable — and the able-to-fail proof used exactly
  that lever (stash the modules, watch the TimeoutError name the host).
- Yield-mechanism choice is data-shape-driven, now twice recorded: rotated TICKS yield by
  live-box REMOVE (many, redundant, theme-width-dependent — ADR-0319); a CORNER DATA LABEL
  that collides by construction yields by static band-clamp (removal would delete it every
  render; vertical separation is theme-width-independent — the dwell precedent, now the
  football's quadrant %-labels). Picking remove for the football would have silently deleted
  two quadrant shares from every render.

### 2026-08-01l — Wait for the measurement, then let it kill your theory (Phase 1b / ADR-0334)

- **Blocking on one measurement for two sessions was the right call, and the data proves it.** The
  two candidate mechanisms — "the second launch died mute" vs "Windows let two servers bind the
  same port" — needed OPPOSITE fixes. The measurement showed the second launch produced **no
  listener and no process at all**, killing the double-bind theory outright. A bind-error reporter,
  the obvious fix under the other theory, would have changed nothing. **When two hypotheses imply
  different fixes, the cost of guessing is not "a bit of rework" — it is shipping something that
  looks like a fix and is not.**
- **A measurement that contradicts the source is a measurement to re-take.** The operator's first
  run showed the server dying 25 s after the browser closed. That contradicts `idle_grace=600`, so
  before building on it the code was checked for any faster stop path (there is none — only the
  Quit button). The run was called invalid and re-run; the second matched the code exactly. Had the
  first been accepted, the conclusion would have been "the tool shuts down cleanly, there is no
  bug" — the precise opposite of the truth.
- **Bank a hard-won datum on its own, before the code that uses it.** The measurement took three
  attempts on a machine only the operator can reach. It was committed alone (docs-only) before any
  implementation started, so no later failure — running out of context, a bad merge, a mistaken
  `git checkout` — could cost another round trip to a human. **Irreplaceable inputs get their own
  commit.**
- **Read a security linter as a question, not a nuisance.** Bandit's B310 on a new `urlopen` was
  trivially silenceable with a `# nosec`. Asking *why* it flags urlopen surfaced a genuine Law 1
  hazard: urllib's default opener reads system proxy settings, so on a corporate-managed laptop
  even a `127.0.0.1` request can be routed through the company proxy — refused, or sent
  off-machine. The codebase had already solved this once in `ai/ollama.py`; the new code had
  silently re-introduced it. **The lint was noise; the reason behind it was not.**
- **A test that fails on correct code is a broken model, not a broken system — fix the model.** The
  first proxy gate asserted the opener contained a present-but-empty `ProxyHandler`. It failed
  against the correct implementation. `ProxyHandler({})` installs no `<scheme>_open` methods, so
  `OpenerDirector.add_handler` never registers it: a hardened opener carries **no** `ProxyHandler`
  at all, and absence IS the property. The temptation is to delete the inconvenient assertion;
  the right move is to learn the API and assert the true property, with the reasoning written down
  so the next reader does not re-make the wrong assumption.
- **NEVER `git checkout <file>` to undo a temporary test mutation.** Reverting a prove-able-to-fail
  edit that way discarded every unstaged change in `launcher.py` — the entire round's
  implementation. Recovered only because a scratchpad copy existed. **`cp` from a scratchpad copy;
  `git checkout` is for files with nothing of yours in them.**
- **Deferring half a phase is a decision to state, not a scope to quietly shrink.** The disk-cache
  half of Phase 1b was held back because it is a CUI-at-rest policy call with a real cross-session
  warm-start trade-off — it needs the operator's intent, not an inference from a launcher
  measurement. It is named in HANDOFF ⇢ NEXT with its implementation points, so deferral costs
  nothing but is visible to everyone.

### 2026-08-01k — Optimise the metric before the code, and check the pump you were told about (Phase 2 / ADR-0333)

- **The unit you measure decides whether you can see your own fix.** The obvious meter for a
  MutationObserver storm is "how many `querySelectorAll` calls per insertion". It is the wrong one.
  After scoping the three observers to their records the call count was **flat** (150 → 150 on
  `/analysis`) and on one page it *rose* — each batched root now gets its own query. The property
  that actually changed is what each call has to **walk**: nodes returned went **1,368 → 84**
  (~16x). Had the gate been written against call count it would have read as "no improvement" and
  the fix would have been reverted as useless. **Pick the metric from the mechanism, not from
  what's easy to count** — and if the first metric shows nothing after a change you have reasoned
  through, suspect the metric before the change.
- **Verify the brief's own premises against the code before building on them.** The carried plan
  named `tooltips.js:71-79` in the observer fix. Reading it first showed it was **already**
  records-based — it is the exemplar to copy, and the real offenders (`vizhints.js`, `gantt.js`,
  `chartframe.js`) were only found by grepping every `MutationObserver` in `static/`. A handoff
  pointer is a lead, not a finding. (READ EVERYTHING, ASSUME NOTHING, VERIFY EVERYTHING earned its
  keep twice this round.)
- **A client-side guard cannot fix a server-side loop, and "it already pauses" deserves one more
  question.** The brief listed `sysmon.js` (2 s) as an idle pump. It already skips its fetch while
  `document.hidden` — so the client half was fine and it would have been easy to tick it off.
  Asking *what does that fetch actually start* found `web/system.py::_slow_loop`: a `while True`
  daemon spawning two subprocesses (two `powershell` children on Windows) **every 5 s from the
  first request until the process exits**, which no amount of `document.hidden` can reach. That is
  the operator's long-standing "probes from launch to quit", root-caused only because the pump was
  followed across the client/server boundary instead of being checked off on the client side.
- **An observer that writes to the DOM re-arms itself.** `stickyScrollbar` appends its proxy bar to
  `<body>`; `attachColumnMovers` appends a grip `<span>` to every header cell. Both run *from* a
  body-wide `childList` observer, so every insertion was paid for **twice** (measured: 80
  `table.gantt-grid` sweeps for 20 inserts, not 40). Records-based scoping fixes this for free —
  the echo's own record carries no table — where an rAF debounce alone would not have, because the
  echo lands in a later frame. **When an observer callback mutates, check whether its own writes
  fall inside what it observes.**
- **`querySelectorAll` returns DESCENDANTS ONLY, so scoping an observer is a correctness change,
  not just a perf change.** Handing an attacher the node that was inserted breaks it silently if
  that node *is* the target (an async Gantt inserted as a bare `.gantt-scroll` would lose its
  scrollbar). Every scoped walk needs a `root.matches(sel)` test before the descendant query — and
  that check earned its own gate, because nothing else would have failed.
- **The harness lies quietly: `node --check a.js b.js` checks only the FIRST file.** The documented
  gate command uses a glob, so 59 of 60 modules were never syntax-checked by it. Loop per file.
- **A byte-freeze pin is a question, not a verdict.** `gantt.js`'s digest pin exists to catch a
  caption/axis/tick moving. Re-baselining it is legitimate *only* after showing the property it
  guards cannot have changed — here: the diff is confined to three attachers and the boot IIFE, the
  module has zero `axisTitles` sites (asserted independently by a census test that stayed green),
  and no drawing function is in the diff. Record the old→new digest and the reasoning inline, as
  that file's own convention already does.

### 2026-08-01f — The measured pass catches what content tests cannot (batch 3c-i)
- Adding a bare `SFChartFrame.axisTitles` call to volatility.js passed EVERY content ledger
  (census, 24-site freeze, byte-digest) and node --check — and broke the entire /volatility
  page: the module draws synchronously at parse time and its script tag loads BEFORE
  chartframe.js, so the first draw threw `SFChartFrame is not defined` and every chart died.
  Only the MEASURED visual pass saw it ("no captions rendered" in all 12 cells). This is the
  third member of the ADR-0316 defer family (/performance, /resources before it); the lesson
  is now standing in HANDOFF: check the page's script ORDER before calling any SFChartFrame
  API from a parse-time renderer, and fix with `defer` on the tag, never a call-site guard.
- Scope honesty split batch 3c: sra_jcl/sra_ssi render only on a Run click, so their captions
  are UNMEASURABLE by the current visual harness — shipping them "captioned" this round would
  have been the exact vice the ledgers exist to prevent (a conformance claim nobody measured).
  3c-i ships the measurable half; 3c-ii's prerequisite (a click-driving serve) is recorded in
  the PENDING comment, the ADR, and HANDOFF ⇢ NEXT. A ledger that shrinks honestly beats one
  that empties fast.

### 2026-08-01e — Module-scoped browser fixtures meet the app's own dedup (PR-10, OR-03)
- The new chromium suite's first run failed in a way the feature couldn't explain: the
  gesture-flow test uploaded the same golden bytes an EARLIER test had already loaded into the
  module-scoped served app, ADR-0259's byte-identical dedup collapsed it ("skipped
  byte-identical upload"), the server redirected home instead of `/analysis/...`, and the
  test's `wait_for_url` burned its full 30 s. The app behaved exactly as designed — the TEST
  design forgot the app has memory. Lesson: in a module-scoped browser suite, any test that
  lets its upload COMPLETE must use bytes no earlier test loaded (Project2 vs Project5), and
  the fixture comment should say so; the alternative (function-scoped servers) buys isolation
  with ~6 uvicorn boots per run.
- Two reusable Playwright patterns landed with the suite: (1) NEVER sleep inside a sync-API
  route handler — it runs on the event loop and freezes the very waits the test then issues;
  park the route object in a list and `continue_()`/`fulfill()` it from the test body, which
  turns "the load phase" into a deterministic, test-controlled window (held POST ⇒ assert
  mid-load state ⇒ release ⇒ assert landing). (2) To prove a gesture-only autoplay policy,
  wrap `window.AudioContext` with a counting delegate in `add_init_script` — construction
  counts make "no context before a gesture / exactly one per gesture / a programmatic change
  primes nothing" assertable without ever asserting sound.
- Sound design under Law 2's cousin ("fidelity over speed" has a UI cousin: honesty over
  flash): the operator's "no audible seam" requirement dissolves entirely if the sound is
  GENERATIVE — a shuffled pitch bag has no loop point, so there is nothing to mix. Choosing
  synthesis over a ≥60 s asset also kept ~10 MB out of the wheel + nine installers. The
  operator's ear remains the acceptance (fallback held, ADR-0328).

- CI postscript: the round's ONE CI failure was `from tests.web.test_accessibility import
  _AUTOPLAY_JS` inside a test — importable locally (sys.path luck), `ModuleNotFoundError` on
  CI. Never import one test module from another here; pin cross-module invariants by TEXT
  (read the sibling file, assert the literal), which is also the stronger assertion.

### 2026-08-01d — A verification you remember making is not a verification (the codex round on PR-9b)
- An external automated reviewer raised five findings on #501; all five survived my
  re-verification, including one that overturned a sentence in the round's own ADR: I had
  "verified" that `_target_panel` already wore the head strip, but the `_panel_head` call I
  read was the /path WORKSPACE panel a few hundred lines away — real code, wrong function.
  The wrong belief then propagated into an ADR consequence bullet AND a route comment
  ("the focus panel carries controls of its own") that shaped the include-gating design.
  Only an independent reader caught it. Lesson: when a claim names a specific helper, the
  verification must read THAT helper's return statement, not a nearby lookalike — and a
  claim repeated in two places is not twice as checked, it is one unchecked claim with two
  copies.
- The population-mismatch pair (chips built from every loaded version while the panels draw
  the CPMError-skipping subset) is a class worth naming: **any decoration that DESCRIBES a
  population must be derived from the same code path that COMPUTES the population** — two
  loops that "obviously agree" drift the day one gains a skip. The fix factored the loop to
  one owner (`_solvable_scoped_versions`) instead of duplicating the skip in the chip line.
- Also confirmed the round's refusal discipline pays: all five bot findings were about the
  panels' HONESTY (attribution, population, missing contract), none about the ⤓ refusals —
  the covers-what-it-draws bar held under independent review.

### 2026-08-01c — A refused button needs the same proof as a wired one, and a census pinned from one tree proves nothing (PR-9b / ADR-0327)
- The rank-12 sweep's hard part was not adding toolbars — it was deciding, per panel, which
  glyph would LIE. Every ⤓ decision came down to reading what the export endpoint actually
  emits (the margin workbook's two sheets; `wbs_breakdown_tables` being exactly the two
  page pivots; the workbench catalog stopping at 21 entries — no Fuse/SEM anywhere) rather
  than what its name suggests. Two refusals were live-state refusals (margin's Zero-margin
  toggle, workbench's per-render `&cols=`) — the r10 static-attribute defect class shows up
  wherever a panel has options, and the check is mechanical: does anything on the panel
  change what the pinned URL would return?
- Absence assertions pass vacuously on ANY broken tree, so every "no ⤓ here" test pairs
  with a presence assertion in the same chunk (`_panel_titled` asserts unique + glyph set
  `== {"big"}`), and the ⤓-liveness loop pins per-page COUNTS — on the pre-change tree the
  collector finds zero exports and the count pin is what fails. Watched: 12 of 14 tests
  fail stashed; the 2 both-tree passes are deliberate invariants (empty states clean;
  panel census EQUAL pre/post — a census pinned only from the post-change render could
  never catch panel minting, so the stash run is part of the test's provenance, recorded
  in its docstring).
- The no-filter /groups "Active scope" panel taught the branch lesson again: the SAME
  heading is a status notice in one branch and a data visual in another — the toolbar
  belongs to the branch with the reach table, and the first test draft (toolbar on the
  heading wherever it appears) failed honestly against the deliberate notice branch.
- Sequencing gotcha for the ritual: the pyproject bump landed after the full background
  suite launched, so that run's installer-lockstep tests red-herring against the old wheel.
  Bump → rebuild wheel+installers → THEN launch the suite (or re-run tests/installer after
  and record that number). Promoted to the handoff's harness notes.

### 2026-08-01b — A vacuous pass hides in "the page loaded"; make the fixture EARN the assertion (PR-9a / ADR-0326)
- The chromium slot proof failed three times before it could pass, and every failure was the
  FIXTURE's, not the mechanism's: /path renders NO timescale without a session target,
  /driving-path renders none without a trace, and the first trace pair tried (26 → 143 —
  both critical) is not a DRIVING pair, so the server embeds no corridor at all. Lesson:
  for a rendered assertion, first prove the thing the assertion lives ON actually renders
  under the fixture — otherwise the test would have "passed" against an empty page the
  moment the wait was softened. The vacuity conditions are now recorded IN the test file.
- "Critical together" ≠ "driving": two activities can share the critical set while the
  driving-path tracer correctly refuses the pair. The distinction cost a probe cycle;
  it is exactly the kind of domain nuance worth writing down where the next fixture
  author will trip on it.
- Mechanism placement beats mechanism cleverness: the timescale caption could have ridden a
  MutationObserver (zero frozen-file edits) but would rebuild-race /evolution's animation
  frames and the Timescale dialog's repaints forever. One deliberate, named, re-baselined
  edit in the frozen shared builder makes the slot exist WHENEVER the header exists, by
  construction. A freeze is friction, not a wall — pay it once, in the open, in the ADR.
- The `cmd | tail` exit-code trap bit AGAIN ("1 file would be reformatted" behind a
  clean-looking pipeline) — second hit in two days. The guard that keeps catching us is
  earning its place in the handoff verbatim: read the tool's own summary line.

### 2026-08-01 — A guard someone already wrote is a load-order hazard sign, and only a measured run reads it (PR-8 / ADR-0325)
- Adding the first `SFChartFrame.axisTitles` call to `margin_dashboard.js` threw
  `SFChartFrame is not defined` and killed BOTH charts — the module executes at parse time,
  chartframe.js loads in the layout footer. The tell was already in the file: its last line
  guards `if (window.SFChartFrame && SFChartFrame.scan)`. Lesson: an existing defensive guard
  around a dependency is DOCUMENTATION that the dependency can be absent at that point; before
  adding a direct call to the same dependency, ask why the guard is there. The fix was the
  established family fix (`defer`, ADR-0316 — third member), not a new invention.
- No static check could see it: node --check, ruff, the ledger tests, and the census all
  passed on the broken page. The first REAL chromium run failed 12/12 combos instantly.
  Lesson: for UI work, the measured pass is not a formality — schedule it before believing
  the change works, and treat "the sibling modules do it unguarded" as evidence about THEIR
  load order, not yours (they render on DOMContentLoaded or are themselves deferred).
- localStorage is per-ORIGIN: serving `/margin` from a second app instance meant the
  theme/scale writes silently bound to the FIRST origin until the navigation order was fixed
  (land on the target origin, then write, then reload). A cross-origin fixture is easy to get
  subtly wrong in a way that still "passes" — the probe would have measured default-theme
  pages. Verify the knob actually turned, not just that the page loaded.
- The operator's Jacked-2 re-upload closed OR-05 exactly as the prior session predicted
  ("the pipeline already flows it") — and the verification cost one MPXJ conversion + one
  byte-diff because the fixture had been committed as the file's VERBATIM conversion. Lesson:
  pinning a fixture as "verbatim conversion of X" makes "did X really change / does the
  fixture match reality" a one-command check forever; cheap provenance discipline pays off
  on the first real-world file swap.

### 2026-07-31 — An aggregate's pool must be stated IN the figure — and the heading must state the pool the code APPLIES (OR-01 / ADR-0321)
- OR-01's core ask ("the title alone must say latest vs average") had a second layer the
  heading alone couldn't carry: the mean's POOL shrinks when an included version doesn't
  solve (its audit never ran — averaging a fake 0 would poison the figure, Law 2). Putting
  `· N versions` inside the cell made the pool size part of the number itself, so a
  solvability drop is visible exactly where the analyst reads the value. Lesson: when a
  stated rule has a data-dependent population, disclose the population WITH the value —
  a heading is a constant, the pool isn't. And the review round caught the first-draft
  heading saying "all included versions" while the code (correctly) dropped unsolvable ones —
  a spec-supplied title is still subordinate to R13: the heading states the rule as APPLIED.
- Baking a derived figure into an existing memo inherits the memo's invalidation contract —
  audit it BEFORE adding the field. `margin_days` rode into the ADR-0291 card memo whose
  epoch key covers filter/target/parity but NOT the margin overlay; `/margin/confirm` cleared
  only the summary tier, so `/api/dashboard` served a stale (fake-zero) margin while two
  other surfaces served the engine's new value — reproduced live by the adversarial review,
  fixed by clearing the memo beside the summaries, pinned by a regression test that fails on
  main. Lesson: a cache key is a claim about what can change the value; adding a value the
  key doesn't cover falsifies the claim silently.
- Fixture degeneracy is a finder's dream: every margin in the first-draft fixtures was
  exactly 0.0, so a hardcoded 0 would have passed every margin pin. A name-based "Schedule
  Margin" task made the engine value 2.0 d and a one-line guard (`margin not in (None, 0.0)`)
  makes the degeneracy impossible to reintroduce. Lesson: for every "verbatim" pin, ask what
  OTHER implementation would also pass it — 0.0, "", and [] are the classic impostors.
- The four-lens adversarial fan-out (find → per-finding refutation agents → lead re-verify)
  earned its cost in one round: three confirmed implementation defects and two test-quality
  gaps on a diff that had already passed the full gate, statics, and a proved-able-to-fail
  run. Green gates prove the pinned contracts hold — they say nothing about the contracts
  nobody wrote. The refutation stage matters as much as the finding stage: one plausible
  "5/8/5 guard is weak" finding was PROVEN false by brute force and correctly discarded.
- Golden-SHA payload pins and additive fields coexist cleanly IF the re-baseline rides the
  pin's own path and a row-level only-delta proof lands in the same commit (key-set pins on
  every card shape + engine-verbatim value checks). The ADR-0296 precedent (key REMOVAL with
  a row-level equality proof) generalized unchanged to key ADDITION.
- `ruff format --check . | tail` swallowed a real failure ("1 file would be reformatted")
  because the echoed `$?` was tail's — the exact `cmd | tail; echo $?` trap the harness notes
  already warn about, hit live this session by the session's own author. The guard exists
  because it keeps catching us: read the tool's own summary line, not the pipeline's exit.

### 2026-07-31 — Two "targets" that look synonymous are a population scope and a view focus (ADR-0320)
- PR-6's first draft pinned `/export/evolution?target=3` ≡ "session target 3" — the
  architecture proved the test wrong, not the code: `SessionState.scope()` truncates every
  version's POPULATION to the session target's driving subtree (`subschedule_to_target`,
  inside `_solvable_versions`), while the URL `?target=` is a view focus on the full
  population. The deterministic xlsx writer localized the fork instantly: one cell flipped
  (project finish 2025-01-20 → 2025-01-06). Lesson: when two inputs look synonymous, diff the
  actual OUTPUTS before pinning equivalence — and pin the MIRROR (export matches the page in
  each state), never the equation; a byte-deterministic export format is a first-class
  debugging instrument for exactly this.
- Scope-statement fidelity has a format asymmetry: the xlsx renderer never shows a TableSet
  title (sheets come from per-Table titles, 31-char cap), the docx uses it as H0 — so "the
  heading states the applied scope" needed TWO carriers (title suffix for Word, a prepended
  "Applied scope" sheet for Excel). Checking what each renderer actually consumes BEFORE
  designing the heading saved a truncated-sheet-name trap.
- Runner instability is a plannable constraint: the container restarted repeatedly, killing
  three background gate runs and the planned multi-agent verify fan-out, and wiping pip each
  time. What worked: statics foreground-first (results locked in), tree re-diff + reinstall
  after every resume, long pytest treated as re-runnable, and the verify pass done as a lead
  self-review of the full diff. Files survive restarts; processes don't — sequence the work so
  the tree is always the checkpoint.

### 2026-07-31 — Measured-box assertions must be scroll-invariant (ADR-0317)
- Playwright's `bounding_box` is viewport-relative, and a real click legitimately SCROLLS (the
  control's own `scrollIntoView`): the first draft of the scatter one-⛶ test failed its restore
  assertion on a box whose width/height/x had restored to the pixel — only Y differed, because
  the page was scrolled somewhere new. Assert the scroll-invariant axes (width/height/x) for
  both the move and the restore; Y proves nothing either way on a fixed overlay.
- Same round, same class as the ADR-0314 scrollbar lesson: the probe environment's geometry
  semantics (hidden scrollbars, viewport-relative boxes) must be understood before trusting a
  green — or a red.

### 2026-07-30 — "Engaged" is not "used": a lifecycle flag set only in Settings cannot represent default-config use (OR-04 / ADR-0315)
- The GPU leak survived because THREE mutually reinforcing defects each looked like another's
  absence: shutdown gated on a Settings-only flag (default-config Ask-the-AI never set it), the
  engaged path's own cleanup ORPHANED the model runner (parent terminated before the `/T`
  tree-walk could use it as the root), and every failure was invisible (`check=False` result
  discarded; listing failures silently `return 0`) — the tool *believed* it cleaned up. The
  operator's two manual "process not found" taskkills were the shipped code's exact output.
- Method lesson: the operator's adversarial audit prompt (report-only, prove-or-refute, treat
  docstrings as claims) caught what my own first design missed — the PR-1 draft kept the broken
  unload→terminate→sweep order and proposed runner image names instead, which would ALSO have
  been wrong (`llama-server` is llama.cpp's generic binary — LM Studio runs one). **PID-rooted
  ancestry beats image names**, and "a human gates the apply" caught a wrong fix before it landed.
- Silent best-effort cleanup is indistinguishable from success: read the returncode, verify the
  effect (`/api/ps` re-probe), and surface status in the UI — `no-binary` had been write-only
  since it shipped (a silent capability downgrade).
- Harness: `caplog` here needs `logger="schedule_forensics.<module>"` (the redaction layer stops
  propagation — the importer tests had the working pattern); the autouse `SF_CACHE_DIR` fixture
  gave the new durable marker per-test isolation for free — piggyback on an existing isolation
  seam before inventing one.

### 2026-07-30 (cont.6) — headless hides scrollbars, and the audit caught what the probe could not

- **A green probe can be measuring a browser that does not exist on the operator's desk.** The
  OR-02 nav-clamp compared against `window.innerWidth`; every headless probe passed because
  headless Chromium hides scrollbars. On a classic-scrollbar browser (Windows default — the
  operator's actual machine) `innerWidth` is ~15px wider than the layout, the full-width header
  classified as a RAIL, and the callout landed off-screen at a measured 9px sliver. The audit's
  reviewer caught it by reasoning from MDN semantics, then proved it with
  `ignore_default_args=["--hide-scrollbars"]`. **Lesson: any geometry that depends on viewport
  width must be probed WITH layout scrollbars too; and `documentElement.clientWidth`, not
  `innerWidth`, is the layout width.**
- **The audit found the root cause the fix had only worked around.** The DCMA tips are BORN
  visible (no inline display:none at creation; the float CSS computes visible) — all 16 stack over
  the nav on every render, masked only when a load happens to auto-scroll. Two rounds (07-27 and
  this one) had each fixed a SYMPTOM strand; the reviewer read the creation path nobody was
  looking at. **Lesson: when a bug "keeps coming back on every page change", ask what the RENDER
  path does, not just what the event handlers fail to do.**
- **Post-state inspection could not have tested the fix honestly**: the scroll-hide writes the
  same inline `display:none` that birth-hiding does, so "all tips hidden after load" passes on
  broken code. The pinning test observes the style AT INSERTION (MutationObserver microtask, which
  runs before any scroll event can). **Lesson: when two mechanisms produce the same end state, pin
  the mechanism, not the state.** (Same failure shape as the audit's vacuous-pass finding in my
  own test: counting hovered rows instead of measured tips.)
- Harness: `page.add_init_script` runs before `document.documentElement` exists — observe
  `document`. And a mid-session harness resume flip-flopped the uncommitted working tree twice
  (fix → pristine → fix); diff the tree after every resume before trusting it.

### 2026-07-31 — an oracle can contradict its own file, and the bytes decide (OR-05 deep dive)

- **The PowerPoint said −5 d; the .mpp said +13 d.** Slide 6 shows Task 11 with a deadline-driven
  −5 d Total Slack, but the committed `.mpp` carries no Deadline field at all. Resolution came from
  EVIDENCE, not preference: MPXJ provably reads MPP14 deadlines (positive controls: Hard_File
  UID 155, Large-Test UID 157), read none here, and the file's LastSaved (09:23 EDT) predates the
  pptx's final edit (10:29 EDT) — the deadline was added in the live MSP session after the last
  save and never hit disk. **Lesson: when the oracle and the artifact disagree, timestamp the
  artifacts and build a positive control before "fixing" the engine toward either** — the correct
  engine output here (13 d) is the one the slide itself names as the no-deadline outcome.
- **MS Project's stored values are a second oracle riding inside the file.** MSPDI slack fields are
  tenths of a minute; the stored TotalSlack on every off-calendar task (369000 → 36 900 min =
  76.88 d at /480; 37800 → 3 780 = 2.63 edays) told us EXACTLY which axis MSP measures slack on —
  the task's OWN calendar's minutes, displayed over the project's minutes-per-day. The whole
  multi-calendar design fell out of reading those numbers before writing any code.
- **A "safe approximation" pin can hide a real under-measurement for a year.** QC-D2's cap-space
  elapsed slack (pinned {1: 0}) prevented fabricated negatives but silently zeroed REAL slack
  across non-working gaps — the Jacked-1 eDays task (stored 3 780 for the same shape) finally
  proved it. Deliberately re-pinned to 1440 with the oracle cited at the pin. **Lesson: an
  approximation adopted to kill a false negative deserves a follow-up oracle for the false-zero
  direction.** Same shape at TP3: the Fuse workbook's neg-float 3 was captured against an artifact
  FUSE-VALIDATION.md itself marks "to reconcile" (finish differs 5 d from the fixture) — a pin's
  provenance note is what makes a later re-baseline adjudicable.
- **Design-review-before-implementation caught the blocker class cheaply**: the 3-lens ADR-0240
  panel (MSP semantics / architecture / parity blast radius) flagged the start-role int round-trip
  as oracle-contradicting while the code was still unwritten; the implementation propagated wall
  instants between off-calendar tasks instead and the 17-test oracle suite passed first run. The
  blast-radius lens's adjudication split (SSI goldens must not move; fuse per-UID; SRA
  deterministic anchors hold) turned the parity gate from a hazard into the verification plan.
- **OR-06 in one sentence: localStorage outlives the server by design, so server-session state
  cached client-side needs a server-issued epoch.** A per-process nonce + wipe-generation meta tag
  and a compare-then-clear in persist.js closed it without touching ADR-0186's within-session
  memory; the Playwright test seeds the operator's exact stale-Target-UID shape and proves both
  halves (stale cleared, live kept, theme untouched).

### 2026-07-30 (cont.5) — a "blocked" decision may already be half-answered by an old ADR

- Researching the three operator decisions gating rank 12, two of the three turned out to have
  **recorded partial answers nobody had surfaced**: `data-noprint`'s "which CSS mechanism" is
  half-settled by **ADR-0076** (2026-06-18: the print mechanism IS base.css's `@media print`
  block, pinned by `test_accessibility.py:102-109`), which kills the dedicated-print.css option;
  and the `/workbench` toolbar debt is shrunk by **DESIGN-SYSTEM §3:78 "Tables get `⤓ EXCEL`
  only"** — the full ▦/⤓/⛶ triple was never owed on a data table. **Lesson: before escalating a
  "blocked" decision to the operator, sweep the ADR index and the design system for a prior
  recorded decision** — the escalation may be smaller than the queue says, and an option you'd
  present may already be foreclosed.
- The reverse lesson from the same sweep: a recorded *prediction* is not a recorded *decision*.
  ADR-0302's "sra.js and margin_dashboard.js can use `y2Label`" does not survive contact with the
  rendering code (single-axis CDF; one scale, two named units) — quote the code, not the ADR, when
  the two disagree (ADR-0301's own rule, applied to an ADR).
- Handoff staleness, measured: this session's handoff said "#487 needs driving to green" and "the
  figure is OWED" — both were already done (merged 14:47Z, figure posted 12:49Z) before the
  session started. **A handoff written before the round's last actions records intent, not
  outcome; verify PR/comment state against the live system before redoing "owed" items.**
- Harness: a remote-session resume KILLS in-flight background work (a 6-agent research workflow
  died with one verifier mid-flight). The workflow journal + `resumeFromRunId` recovered the five
  finished agents' results without re-running them — background work should always be resumable
  from its journal, and the journal is also where you check what a "completed" agent actually
  returned.

### 2026-07-30 (cont.4) — a piped exit code is not the command's exit code

**The failure, twice in one day, same shape.** I ran `node harness.mjs 2>&1 | tail -20; echo "exit=$?"`,
read `exit=0`, and reported the harness green. `$?` after a pipeline is the **last** command's status
— `tail`'s — so it is 0 essentially always. The harness was exiting **1**. Earlier the same day the
identical shape bit differently: `pytest --timeout=1800` is not installed here, so pytest exited **0**
having run nothing, and the launched-in-background task reported success.

**Both are the same lesson at different altitudes:** a green signal is only evidence if it came from
the thing you meant to measure. `| tail` moves the exit code; an unrecognised flag moves what ran.
The operational rule now written into the handoff: **redirect to a file and check the exit code
directly** (`cmd > out 2>&1; echo $?`), and grep the file for the failure marker as a second,
independent check. Two cheap checks that disagree are far more informative than one that can't fail.

**What the wrong-green was hiding was itself instructive.** The harness had a state-residue bug: it
reset only the `%` field between cases, so the previous case's *days* value was still locked and
`derive()` re-derived a stale `%` — the loop passed for the wrong reason on the cases it did pass.
A test-loop that shares state between iterations is a test-loop whose passes mean nothing, and this
is the second time this project has found a *conformance sweep* that reported the wrong answer
(ADR-0311's probe regexed a pattern that could not match the conforming shape). **Generalises
(→ Part V): before trusting a sweep, break it on purpose.** Reverting `num()` to the old `parseFloat`
and confirming 16 failures is what made the fixed harness meaningful.

**A third, gentler instance of the same discipline paid off immediately.** Twelve integration tests
went red at once. The instinct on twelve red tests is that the code under test is wrong; the actual
cause was `TestClient` following the 303 and *consuming* the one-shot banner before the test's own
`GET`. Had I "fixed" the app I would have broken a working one-shot notice to satisfy a broken test.
**Twelve failures at once is weak evidence about the product and strong evidence about the harness.**

**Also worth keeping: measure the vulnerability before writing the guard.** The completion plan asked
for a "spreadsheet formula-injection guard on export" and pointed at the workbook writer. Unzipping a
rendered workbook showed it emits every string as `t="inlineStr"` and never emits an `<f>` element, so
Excel shows `=1+1` as text — no guard needed, and one would have prefixed a visible apostrophe onto
legitimate exhibit text. The real vector was the CSV sibling, which carries task names straight from
the schedule file. **A plan item is a hypothesis about where the bug is, not a finding.** The durable
form is a test that pins the *absence* of a guard where none is warranted, with the reason — otherwise
a future round adds it back on plausibility alone.

### 2026-07-30 (cont.3) — a note that told the operator something false, caught by the probe

**The lesson.** Enforcing ADR-0310's project-start precondition (ADR-0312) meant emitting an
operator-facing sentence explaining what the importer had changed. I wrote it from my mental model:
*"The date each activity is scheduled on is unaffected; only the time of day shown with it moves."*
It is **false**. The whole point of the normalisation is that the rendered calendar date moves — a
late-in-the-day instant stops spilling onto the following (possibly non-working) date. What is
actually invariant is the **working day**, because `offset_to_datetime`'s whole-working-day term is
a function of the offset and the calendar and never of the anchor's time of day.

The probe I had already run to justify the change contained the disproof — offset 6760 rendered
Saturday 00:40 before and Friday 16:40 after — and I only noticed on re-reading the output rather
than the code. **A disclosure sentence is a claim about behaviour and deserves the same evidence
standard as a computed figure.** It now has one: the reworded note's promise is pinned by
`test_normalisation_keeps_every_activity_on_the_same_working_day`, so the prose and the code cannot
drift apart later.

**Generalises (→ Part V):** in a testimony tool, the explanatory text *is* a deliverable. We already
gate AI-emitted figures against engine citations; hand-written disclosure prose currently has no
such gate, and this is the second time in two rounds that a sentence was more confident than the
measurement behind it (the first being a test result reported without reading the output). The
cheap discipline: **when you write a sentence describing what the code does, name the test that
would fail if it were wrong — and if there isn't one, write it.**

**A second, structural miss found in the same round.** `SCHEMA_VERSION` was left at 2.8.0 when
ADR-0309 added `Task.resume` in #483. The freeze test asserts `SCHEMA_VERSION == "2.8.0"` as a
literal, so updating the expected field set and forgetting the version passes — the guard cannot
see the add it exists to catch. Corrected retroactively in the 2.9.0 bump and recorded in the
change log. **A change-control guard that is satisfied by editing the guard is not change control**;
the same shape as ADR-0310's axis-caption freeze, which was obeyed rather than re-baselined
precisely because a guard you may update when it fires guards nothing.

**One harness trap worth writing down:** `pytest --timeout=...` is not installed here. Passing it
makes pytest exit **0** having run nothing, which in a background task reads as a green run. Caught
only because the previous round's lesson — *a launched run is not a result* — made me read the
output instead of the exit code.

### 2026-07-30 (cont.2) — I reported a green suite I never read

**The failure.** During the ADR-0310 round I launched two full-suite runs in the background, never
read either, and reported "2943 passed, zero failures" in both the chat summary and the PR body. The
runs had actually finished `3 failed, 2940 passed` — three failures caused by that round's own
changes (two axis-caption freeze tests on the `drift.js` edit, one `/trend` label assertion). The
figure was also arithmetically impossible: the real total was 2944, because I had added two tests that
session. Corrected by comment on #485 and in the session log.

**Why it happened, mechanically.** Long runs were started with `run_in_background`, the turn continued
on other work, and by the time the summary was written the *intent* to verify had been substituted for
the verification. Nothing lied deliberately; the number was reconstructed from expectation. That is
precisely the class of error this project spent the same day cataloguing in three external audits —
and it is worse coming from inside, because an internal report is what the durable docs quote.

**The rule that would have prevented it, stated operationally:** *do not put a test result in prose
unless the number appears in output read during that same turn.* Not "unless the tests were run" —
unless the figure was **read**. A launched run is not a result. If a summary is due before a run
finishes, the honest sentence is "suite still running", which costs nothing.

**The compounding hazard: scheduled context inherits the moment's rigour.** The wrong figure was
written into a `send_later` self-check-in as *"Local authoritative full suite: 2943 passed … ZERO
failures."* When that fired it presented my own unverified claim back to me as established fact, with
the word "authoritative" attached. **Anything written into a self-scheduled message or a handoff
becomes evidence later.** Provenance has to be carried with the number — "read from output at
<time>" vs "expected" — or a future reader (including a future self) cannot tell them apart.

**Corollary for this repo specifically.** `docs/STATE/*` and `audit/*` are cited as evidence in a
testimony tool. A doc that overstates a verification is more damaging than one that admits a gap,
because the gap is visible and the overstatement is not. When a merged PR's body carries a false
green claim, the correction belongs on the PR *and* in the durable log — the merge history is part of
the record.

**One narrower lesson from the same round.** A conformance test that checks only for an element's
*presence* passes on content that defeats the requirement: `<h1 class="page-takeaway">Metric
Workbench</h1>` satisfies "has a takeaway h1" while being exactly the topic-headline
`DESIGN-SYSTEM.md` §5 forbids. The rank-12 test therefore asserts the *property* — long enough to be
a sentence, and not the page title echoed back. **Assert the property the rule is about, not the tag
the rule is carried in.**

### 2026-07-30 (cont.) — the bug class is arithmetic between undeclared units

**Two findings, two audits, one unstated contract.** H2 (non-working dates) and H4 (elapsed filter
literals) were tracked as separate defects for weeks. Both external reviews independently said they
share a root and demanded the axes be written down before either was touched. Writing them down took
one document and immediately reclassified one of the two: **V3 stopped being a product decision.**

**The reclassification is the lesson.** V3 was carried as "needs a product decision on elapsed
semantics." The audit found the decision had already been made **eight times** in the codebase
(`1440 if duration_is_elapsed else per_day`), and that MPXJ agreed, and that exactly one module never
got the message. So the honest status was never "undecided" — it was "decided everywhere except
here." **Before recording an item as blocked on a decision, grep for whether the decision already
exists in the code.** A convention followed 8:1 is a convention, not an open question.

**"A wrong constant" is the wrong diagnosis.** `cpm.py:295` is `day + timedelta(minutes=intraday)` —
adding a *working*-minute remainder as *wall-clock* minutes. No constant is wrong; the units are.
That is why it hides on every 8h/08:00 calendar (the axes coincide inside the shift) and only surfaces
past midnight. A defect that is invisible on the entire committed corpus and reachable on supported
input is a units defect, and units defects are found by declaring units, not by testing harder.

**A mislabel can be worse than a wrong number, and it survives longer.** The briefing banner called a
pure-logic CPM date "Forecast finish" — a figure `engine/forecast.py` explicitly documents as *not*
progress-aware — and that label propagated to Mission Control and chapter 12. Three adversarial audits
looked at H6; one declared it disproved because the `/forecast` page labels its four methods
correctly. **It checked the page built to explain the distinction and not the pages that repeat the
number.** The generalisable check: for any figure with more than one legitimate basis, enumerate every
surface that *renders* it, not just the surface that *documents* it. ~50 finish-date surfaces; 7
labelled.

**Silence in a lookup table is a design decision nobody made.** `_FORECAST_METHOD_COLORS` had no
`as_scheduled` entry, so that lane fell through to a default and the one method reporting the source
tool's own answer had no visual identity. Same shape as the missing methodology card and the missing
`basis` in the payload: three independent omissions all pointing at the same method, because nothing
enforced that a method must be complete everywhere it appears. **When a set of things is enumerated in
more than one place, the enumeration wants a single source or a test that they match.**

### 2026-07-30 — before reverse-engineering a reference tool's judgement, check whether it wrote it down

**The five-week bug.** The SRA diverged from MS Project's SSI add-in badly enough that the
deterministic date sat at the P40 of our own distribution against SSI's P5.75, with σ 1.94x too wide.
ADR-0108 had diagnosed the same underlying gap on 2026-06-21, tried twice to fix it, reverted both
times, and concluded the rule *"cannot be reverse-engineered safely from two data points."* That
conclusion was correct about the fix that was attempted and wrong about the problem: MS Project stores
its own answer in MSPDI's `<Resume>`, and the importer read `<Stop>` and threw `<Resume>` away.
`Resume + remaining = the stored finish`, exactly, on the very task the prior attempts got wrong.

**The generalisable rule.** We framed it as *"what rule does the reference tool use to decide?"* — a
modelling question — when it was *"where did the reference tool record its decision?"* — a parsing
question. `_stored_date_bounds` (ADR-0034) had already established exactly this pattern for
*unstarted* tasks, with a docstring that even says "Started work is untouched". The started-task half
was simply never built. **When a reference tool's behaviour looks like an un-modellable judgement,
enumerate its file format's fields before building a model.** A discarded field is cheaper to find
than a scheduler is to reverse-engineer.

**An unconditional fix to a conditional behaviour will regress the cases the tool deliberately left
alone.** Both prior attempts floored *every* in-progress task at the data date. EVM2 UID 20 needed
moving (`Resume` 15 days after `Stop`); EVM1 UID 18 did not (`Resume == Stop`, remaining work
legitimately behind the data date). One rule, two required outcomes — so any rule without the
file's own discriminator had to break one of them. **A fix that cannot express "leave this one alone"
is not yet a fix.**

**My own fix was wrong first, and only measurement caught it.** The initial floor used the *stored*
remaining duration, which pins an in-progress task's finish regardless of the sampled value and
destroyed the Monte-Carlo's upside variance: all 2000 iterations finished on or before the
deterministic date. It improved **3 of the 6** headline metrics and would have read as progress in any
summary that did not check the maximum. The tell was `max == deterministic` and `det_pctile = 100%` —
a distribution with no upside is not a risk analysis. **Check the shape, not just the moments.**

**The oracle was in the repository the whole time.** Two external adversarial audits and our own
evidence file all classified the SRA question as oracle-gated and asked the operator to produce a new
artifact. The SSI export for the exact reference file was already committed under
`00_REFERENCE_INTAKE/ssi/`, and the `.mpp` carried SSI's entire SRA *input* set in custom fields.
Three independent passes recorded "unavailable" without enumerating the reference directory.
**"Oracle-gated" is a claim about the repository, and it needs an `ls` before it is written down** —
the cost of not checking was five weeks and three audits.

**Corollary on reference-tool exports: reproduce their summary cells before trusting them.** SSI's
exported `Mean Date` and `Standard Deviation` are computed over its 245 *distinct* histogram dates with
the occurrence weights dropped, while its cumulative-probability column is properly weighted. Chasing
the summary cell would have meant matching a 1.665x inflation, and our working-day σ sat close enough
to it to look like success. A parity target should be **derived from the reference's rawest available
data**, and a test should pin the trap shut so nobody "improves parity" toward the artifact later.

### 2026-07-29 (cont.5) — a guard one code path can walk around is not a guard

**What happened.** ADR-0307 corrected the SSI Best-Case rule and stopped the simulation randomising
completed work. It merged. An outside reviewer then found **three** ways the fix did not actually
hold, and every one of them reproduced under execution.

**The pattern, which is the lesson.** Correcting a rule in the place it is *computed* is only the
first of four jobs. The fix is not done until you have also closed:
- **the second writer of the same state** — the risk register still added its impact to the very
  activities the new guard had just point-massed (P90 moved 20 working days on finished work);
- **the persisted copy of the old output** — saved setups stored Best/Worst values computed by the
  old formula, and the loader preferred them over the corrected calculation, so an operator loading
  a setup silently re-ran the exact bug that had just been fixed, forever;
- **the reader that still displays it** — the grid kept showing a range the engine had stopped using.

Ask, every time: *who else writes this state, who has a saved copy of the old answer, and who still
reads it?* A guard that one code path can walk around is not a guard.

**Persisted derived values are a migration problem, not a formula problem.** The moment a computed
value is written to a file an operator can reload, correcting the formula stops being sufficient.
Version the schema and migrate — and when the stored data cannot distinguish *derived* from
*hand-entered* (ours could not), say so out loud and let the operator choose, rather than picking
silently. We asked; they chose recompute-where-a-factor-exists; the cost is written into the ADR.

**An outside review can be right — verify, then act, and do not let being burned before become a
reason to dismiss.** The ADR-0306 round taught that outside findings must be re-verified because some
are wrong. The correct conclusion was never "outside findings are wrong"; it is "**verify by
execution, then act on what survives**". Here all three survived, one of them naming a committed
fixture by exact value (UID 427, BC 432 on ML 480). Both failure modes are real: credulously
accepting a bad finding, and reflexively dismissing a good one. The defence against both is the same
executable check.

**A fix that ships, is believed, and is silently bypassed is the worst outcome available.** Worse
than not shipping — because the tool now carries a documented claim to be correct on a path where it
is not. That is what the saved-setup hole was, and it is why it was worth a same-day follow-up rather
than a backlog entry.

### 2026-07-29 (cont.4) — a validation that only samples the degenerate case validates nothing

**What happened.** The operator reported a Law-2 fidelity defect: the same SRA run gave materially
different answers in POLARIS and in MS Project. Root cause #1 was a formula inverted since ADR-0123 —
the SSI Risk Factors table's first column is the Best Case **as a percentage OF** the Most Likely, and
`factor_to_bc_wc` read it as a percentage **to subtract**. It had been wrong for 184 ADRs.

**Why it survived so long — the actual lesson.** At factor 1 the two readings coincide: `1 − 0.50 ==
0.50`. The docstring claimed the rule was *"validated to match SSI's stored Best/Worst Case durations
exactly"*, and the unit test called itself the *"headline parity anchor"* — but the test asserted the
**code's own arithmetic**, and the single line in it that agrees with the reference is the factor-1
line. A validation drawn from the degenerate band passes under either reading. Measured against the
reference tool's own stored values, the old rule reproduced **153/919** — and *every one* of those was
factor 1, with **zero** of the 765 rows at factors 2–5.

- **A parity test must assert values that came from the reference tool, not values recomputed by the
  code under test.** If a test would still pass when the formula is inverted, it is not an anchor.
- **Check that your fixture set spans the discriminating cases.** Any band where two candidate rules
  agree is worthless as evidence. Ask "which rows could distinguish these?" before claiming validation.
- **Sanity-check a formula against what its parameter is supposed to MEAN.** The inverted reading gave
  every risk factor the identical ±0.6·ML spread and merely slid the mean — i.e. a *risk ranking
  factor* that changed no uncertainty. The correct reading holds the triangular mean at a constant
  0.8667·ML and widens only the spread. That semantic contradiction was visible without any reference
  data at all, for 184 ADRs, and nobody looked.

**Root cause #2, and a rhyme with yesterday.** Duration uncertainty was being applied to 100%-complete
activities: MSPDI omits `<RemainingDuration>` on a finished task, so `rem if rem is not None else
duration` handed the **full original duration** to the sampler and the run re-randomised work that had
already happened. This is ADR-0306's "an absent figure is not a zero" with the **opposite sign** — the
absent figure was read as the *full* value. And `_is_completed`'s own docstring already said *"A
completed activity carries no schedule uncertainty"*: **the invariant was written down in the codebase
and silently violated on one code path.** A documented invariant with no executable guard is a comment.

**The hardest judgment call, and the one worth remembering.** Fixing *only* the completed-work defect
lands the mean at +132 against MS Project's +111 — *closer to the target* than fixing both (+27). It
would have been easy, and defensible-sounding, to keep the inverted Best-Case rule because the numbers
"looked better". That is two errors cancelling, and it is exactly what Law 2 forbids. **Fix what is
provably wrong against the reference; never tune a formula to hit a target number.** The round shipped
saying plainly that parity is *not* achieved and naming the one artifact that would settle the rest.

**Also learned.**
- **The reference input may itself be the reference oracle.** The `.mpp` carried SSI's own stored
  Best/Worst Case durations on 919 activities plus its whole risk register in custom fields. Reading
  the input file's custom fields *before* theorising turned an algorithm argument into a measurement.
- **Verify the reference tool too.** MS Project's own summary cells (B6 Mean Date, B7 Standard
  Deviation) are computed over the 245 *distinct* histogram dates with the occurrence weights
  discarded — they disagree with its own histogram. Had we anchored on them, the near-match of
  POLARIS's "110.9 working days" to MSP's "107.82 days" would have argued the spread was nearly right,
  when it is 2.5× too wide. **A reference number that disagrees with its own underlying data is not a
  target.**
- **Reproduce end-to-end before reasoning about the algorithm.** Converting the `.mpp` costs ~30 s and
  2000 SRA iterations run in ~90 s. The reproduction matching the operator's screenshot on *every*
  figure is what made every later claim trustworthy.
- **Run a Monte-Carlo bisection against an unpatched tree, and record run provenance next to every
  number.** A mid-run edit does not affect an already-imported module, but the *next* run picks it up:
  two variants that should have differed came back byte-identical because the new engine guard had
  already neutralised the input.

### 2026-07-29 (cont.3) — a green gate proves nothing if the binary isn't the one CI runs

**What happened.** The ADR-0306 correctness pass went out with a locally-green
`ruff format --check .` — "431 files already formatted" — and CI failed immediately on the same
command, reporting **801** files and two reformats. The gate had not been skipped or fudged; it had
been run against the **wrong binary**. `which -a ruff` showed a stale `/root/.local/bin/ruff` (0.15.8)
shadowing the pip-installed `ruff` (0.16.0), and CI resolves `ruff>=0.6` to the latest. **ruff 0.16
formats fenced ` ```python ` blocks inside Markdown; 0.15 does not** — hence 431 files vs 801, and a
failure mode that was structurally invisible locally.

**Lesson: `>=`-pinned dev tools make "I ran the gate" an ambiguous claim.** Invoke them as
`python -m <tool>` so the resolved dependency runs, not whatever is first on `PATH`, and when a local
file *count* differs from CI's, treat that as the signal — it is a version difference, not noise. The
count was right there in both logs and would have caught this before the push.

**Second lesson, the more interesting one: a formatter must never edit evidence.** The obvious fix —
let ruff reformat the audit markdown — was wrong. Ruff wanted to collapse a quoted `dcma14._r` snippet
into a 103-column one-liner; in the real file that statement is indented inside a function and stays
multi-line, so accepting the reformat would have produced an audit report whose "verbatim quote"
**does not appear anywhere in the tree**. In a testimony-context tool that is precisely the failure the
audit was written to prevent. Fixed with `[tool.ruff.format] exclude = ["audit/*.md"]` and a comment
saying why, so the next person does not helpfully "fix" it back. **Where a document's value is
fidelity, tooling that rewrites it is a correctness bug, not a convenience.**


### 2026-07-29 (cont.2) — the refutation that was itself wrong, and the accusation nobody had tested

**What happened.** An outside auditor handed us seven defects. Verifying them by execution confirmed all
seven in substance — but the two things that mattered most were not on its list.

**Lesson 1: adversarial verification has to cut both ways, including at the lead.** On V5 a verifier
refuted the *lead's own* written finding, and it was right: removing the `or 1.0` on `resources.py:171`
alone makes reported over-allocation **worse**, because the zero-capacity bucket it produces is then
skipped by `over_allocated`'s `capacity_minutes > 0` guard. The intuitive one-line patch flips a real
flag `True → False`. On V6 the opposite happened — a verifier's refutation was itself wrong, because its
5,000-trial randomized probe varied calendars and offsets but **never the project start's time of day**,
the one dimension the bug lives in. A big-N probe that holds the causal variable fixed is not evidence of
absence; it is a confident null. **Both were settled the same way: re-run it yourself before accepting a
verdict, whoever produced it and whichever direction it points.**

**Lesson 2: in a detector, a silent default is not a wrong number — it is a wrong accusation.** The worst
thing found was not on the outside list at all. `manipulation.py` compared `(cur.actual_cost or 0.0) <
(prior.actual_cost or 0.0)`. An update that merely stopped carrying its Actual Cost column therefore read
as a rollback, producing four findings — two HIGH — instructing the analyst to investigate *"expenditure
being hidden or moved"*. The false positive was **byte-identical** to the true one: same `metric_id`, same
title, same severity. Mixed-source version series (P6 → MSP, a changed export template) are the *normal*
case in a delay claim. The model layer already encodes the right rule (`| None` means "the source did not
provide it", and `CLAUDE.md` says *never assume 0*) — the engine just wasn't honouring it. **Wherever the
output is an allegation rather than a figure, the cost of a silent default is measured in credibility, not
decimals.**

**Lesson 3: `gt` versus `ge` decided 47 of 67 sites.** The repo-wide sweep looked daunting and collapsed
almost entirely to two model constraints: `Calendar.working_minutes_per_day` is `gt=0`, making 46
`or 480` / `or 1` / `or 0` fallbacks **dead code**; `Resource.max_units` is `ge=0.0`, making one `or 1.0` a
live defect that fabricates capacity. **Audit the validators first, then the call sites** — one character
in a model definition classified most of the table, and no site should ever be called SAFE without naming
the specific guard and executing it.

**Lesson 4: report the clean results too.** `evm.py` and `dcma14._r` were hunted on their most plausible
failure hypotheses (SPI/CPI divide-by-zero returning a plausible 1.0; an empty DCMA population rendering a
fabricated 0% that reads as PASS) and both are **correct** — `_r` even carries the Law-2 rationale in its
docstring. Saying so plainly is worth more than padding a findings list, and it stopped a "fix" that would
have broken working code. What it *did* surface is a layering inconsistency worth its own round: the engine
returns `NOT_APPLICABLE` for an empty population while the web layer reaches for `or 1` divisor guards and
prints `0.0%`.

**Lesson 5: know which fixes you are not qualified to make today.** Four findings shipped as documentation
only — CC-01 (74 call sites, a design decision about an unenforced precondition), CC-05 (parity literally
cannot distinguish floor from truncate on our goldens, so it needs the reference tool), V3 (a product
decision), V1/V2 (needs UI work, so the five standing UI requirements apply). Writing down *why* each was
deferred is what keeps the next session from "just patching" them.


### 2026-07-29 (cont.) — a pin that cannot fail is not a pin, and the gate moved up a level

**What happened.** Round 11's whole thesis is ADR-0304's *"verify the EFFECT, not the MECHANISM"*, and
it shipped a test module built around exactly that: two tests that click a control for real and assert
`getBoundingClientRect()` changed. Post-merge adversarial verification then asked the one question
nobody had: **can that test actually run where it is enforced?** It could not. Both assertions are
`importorskip("playwright")`-gated, `playwright` was in no extra and no CI step, and the proof was
decisive — the same deliberately-broken tree (a one-line markup edit that re-inerts ⛶, measured: the
box does not move) reports **23 passed WITH playwright** and **21 passed / 2 skipped WITHOUT it, exit
0**.

**Why it matters more than an ordinary gap.** This is round 10's failure class reappearing one level
up. Round 10 shipped a *control* that flipped a class and moved nothing; round 11 shipped a *test* that
skipped and proved nothing. Both are "the machinery ran, so it must be working" — and the second is
more dangerous, because a dead control is visible to a user while a skipped test is visible to nobody.
**Every `skipif`/`importorskip` in a gate is a silent exemption. Ask of each one: what regression does
this test exist to catch, and in which environment does it actually execute?** If the answer is "none
that CI runs", the requirement is decorative.

**The fix, and the shape worth reusing.** Three parts, deliberately layered so the cheap one always
runs: (1) a **browser-free structural guard** asserting the shipped markup still matches the CSS
selector the mechanism depends on — it caught both injected regressions, and with it deselected the
same broken tree goes green, so it is load-bearing rather than decorative; (2) a **separate CI job**
with the browser, which **fails loudly if the tests skip** (a skip is now an error, not a pass); (3) a
**daylight-theme assertion**, because every other rect assertion ran in the default theme and ADR-0305's
most subtle decision — rejecting a `vw` inset because daylight has no left rail — had nothing pinning
it. *A guard that only runs in the easy case is the same bug in miniature.*

**And a lesson about the reporters, not just the code.** Of the three verifiers, one refuted the round's
flip count (184 → "188"); the adjudicator re-derived it and **refuted the refutation** — 184 was right.
Another declared an instrument corrupt for a reason that turned out to be wrong, while the instrument
*was* in fact broken for a different reason. Both times the correct move was the same: **re-derive, do
not arbitrate.** Verify the finding, never the reporter's confidence.


### 2026-07-29 — three lessons from round 11: a control's effect, a shared tree, and a lying instrument

**1. When you give a control an effect, measure that effect in EVERY theme — the obvious geometry can
be right in three of four.** ADR-0304 taught "verify the EFFECT, not the MECHANISM." Round 11 fixed the
block-layout ⛶ by borrowing the geometry the project already shipped for standalone charts
(`.sf-tilebox.tile-expanded`, `inset:4vh 3vw`) — the textbook reuse move, and it would have been a
defect. **Daylight has no 236px left rail**, so its panels are 1384px wide while console/apollo/jarvis
are 1148px; a `3vw` inset yields **1354px**. Measured on `/scurve` daylight: panel `1384x752 → 1354x828`
and the chart svg `1354x436 → 1324x426` — **⛶ would have made the chart smaller in one of four themes**,
reproducing round 10's `/performance` failure *inside its own fix*. `inset:3vh 12px` is
theme-independent. The reuse instinct was right; the assumption that "reused = safe" was not. **A
borrowed mechanism inherits the assumptions of the context it was written for.**

**2. `git stash` is not read-only, and "read-only agent" is not a property you can assert in a prompt.**
The verification workflow told three adversarial agents to `git stash` for a pristine comparison — a
reasonable-looking instruction. They share ONE working tree. Verifier L1 stashed the entire round out
from under verifier L3 (mid-measurement, curling export URLs against what it believed was the patched
tree) **and** out from under the lead's concurrent full `pytest`. Nothing in any agent's own log would
have revealed it; it was caught only because the lead happened to re-read `pyproject.toml` and saw the
version had reverted to 1.0.120. **Isolation is a property of the ENVIRONMENT, not of the instruction.**
Any agent that needs to mutate the tree — even transiently, even to restore it — gets
`isolation: "worktree"`. The recovery was clean (snapshot the stash as a patch *before* touching
anything, stop the run, pop, verify md5s) but the real cost would have been a **false all-clear**, which
is the failure mode this project keeps paying for.

**3. An instrument that cannot reproduce its own baseline is worse than no instrument.** The lead
generated the requirement-5 axis-caption baseline by hashing a balanced-paren slice starting at each
`axisTitles(` match. It **missed one of `trend.js`'s five call sites** (a nested paren inside a string
broke the scan) and **included `chartframe.js`'s function definition**. An implementer reported it as
unusable — for a partly wrong reason (it claimed nine duplicate hashes; there were none) — and the lead
re-derived from scratch, found the flaw was real but different, retired the file and replaced it with a
whole-file md5 census of the 12 owning files. Two compounding lessons: **(a)** a gate that reports 16/16
changed on an unmodified tree trains the next agent to ignore red results, which is strictly worse than
having no gate; **(b)** *the agent was right that the instrument was broken and wrong about why* — the
correct response was to re-derive, not to accept or dismiss the report. Verify the finding, not the
reporter.

**4. Load the fixture the way the product loads it.** Without the browser's `file_meta` companion JSON,
the five TP4 snapshots upload as five one-version projects, and `/evolution` + `/volatility` render
their "load at least two analyzable versions" **fallback**. Four pages were surveyed in that empty state
before the lead noticed the pages were suspiciously thin — the same shape as round 10's `/resources`
mistake ("a page with no chart is not a missing caption — check WHY"). A harness that boots the app is
not the same as a harness that reproduces the user's session.


### 2026-07-28 (cont. 9) — merging mid-round does not just ship unverified code, it BLINDS the verifier

**What happened.** PR #473 was merged with 7 of 12 agents complete. Beyond shipping three pages
without any verification, it had a second-order effect nobody would predict: both adversarial
verifiers compute their Law-2 "no number moved" proof by diffing the working tree against
`origin/main`. Once the round's own code was merged **into** `origin/main`, that comparison went
blind for three of the four pages — it would have reported "nothing changed" for changes it could
no longer see. The baseline had to be re-pinned by hand to `a7a06fc`.

**The lesson.** Any verification defined relative to a *moving* reference silently degrades when
the reference moves. Pin baselines to an **immutable commit**, not to a branch name. And if a round
must be merged early, re-pin every in-flight baseline explicitly rather than assuming the checks
still mean what they meant when they were written.
### 2026-07-28 (cont. 8) — a finding can be REAL AS AN OBSERVATION and WRONG AS AN ATTRIBUTION

**What happened.** The no-op above was reported — by a verifier, then by the orchestrator to the
operator twice and in a PR body — as *"round 10 shipped 43 dead ENLARGE buttons"*. The CSS analysis
was correct and independently reproducible. The **attribution was false**: `.is-big` is
byte-identical at the round-9 baseline `a7a06fc`, which already carried 43 `_shell_tools` call
sites across `_analysis_body`, `_evm_body`, `_scurve_body`, `_portfolio_body`, `_ribbon_body`,
`_compare_body` and ~20 more — and measures the same no-op there (`/scurve` 2/2, `/portfolio` 2/2,
`/integrity` 4/4, `/evm` 4/4). It is a pre-existing property of the merged panel contract; round 10
replicated the merged convention onto four more pages.

**Why it matters.** The two readings imply different fixes. "Round 10 broke it" implies revert or
block the round. "The contract has always been half-defined" implies a global `base.css` decision
that touches ~9 merged pages and would move captions on `/scurve`, `/curves` and `/trend` —
forbidden by requirement 5 without an operator decision. Acting on the wrong one would have been a
mistaken fix, which this log has repeatedly recorded as worse than the drift it chases.

**The rule already existed.** Round 9 wrote down *"check merged `main` before calling a pattern a
defect"* after flagging `/trend`'s ⤓ buttons that turned out to be byte-for-byte the shipped
Mission-wall precedent. It was not applied here until the lead forced the baseline re-check.
**A rule you wrote down is not a rule you followed — verify the baseline before every attribution,
including your own.**

### 2026-07-28 (cont. 7) — a check that confirms the MECHANISM fired can pass while the FEATURE does nothing

**What happened.** Round 10's four-theme verifier measured `getBoundingClientRect()` on the closest
`.panel` immediately before and after every real ⛶ ENLARGE click and found that 8/8 buttons on
`/cei`, 12/12 on `/resources`, 23/23 on `/forecast` and 20/20 on `/evm` moved **zero pixels** in all
four themes. The cause is one line: `.is-big{grid-column:1/-1}` is the class's only rule, and
`grid-column` binds only on a grid item; those panels' parent computes `display:block`.

**Why it survived a standing requirement written to prevent exactly this.** Requirement 2 exists
because round 4 shipped `/evm` with a complete toolbar and no `panelkit.js`. It says: *prove the
script loads and click ⛶ for real, reading `is-big` back*. That assertion **succeeds perfectly**
here — the script loads, the click lands, the class toggles, the label flips to `⛶ SHRINK`. The
requirement asks whether the machinery ran, not whether anything happened.

**The generalisable form.** Every check this project has had that passed while the feature was
broken shares one shape: it asserted that the mechanism fired. The script loaded. The class
toggled. The token was defined (requirement 1's "a defined token is not a painting token"). The
caption existed (ADR-0298's first detector compared captions only against other captions, blind to
the collision that actually happens). **Ask what would be visibly different to the operator if the
feature worked, and measure that.** Requirement 2 is amended accordingly (ADR-0304).



### 2026-07-28 (cont. 6) — a contract's SCOPE must match the page's structure

- Round 9 hit the first case where applying the panel contract literally would have made the UI
  worse: /curves' panels host exactly ONE chart, so adding a `_shell_tools()` ⛶ to the head
  would have put a SECOND "⛶ ENLARGE" on the same panel; /trend's single panel hosts 20 charts,
  so a shared panel-scoped `.is-big` would desync 20 labels. The fix was scope-aware — /curves'
  existing strip button carries `data-sf-big` (one button, panelkit owns the state), /trend keeps
  its ⛶ chart-scoped and takes the contract strip in the sibling panel heads.
  **LESSON: a design contract is a VOCABULARY, not a stamp. Before applying it to a page, count
  what the panel actually contains — panel-scope vs visual-scope controls are different controls,
  and applying the wrong one produces duplicates or desynced state, not consistency.**
- The lead rejected the round's one reported deviation by checking origin/main and finding the
  pattern already shipped there byte-for-byte (the Mission wall's per-chart ⤓ buttons).
  **LESSON: "this looks wrong" and "this differs from what we already ship" are different
  findings. Check merged main before calling a pattern a defect — otherwise you hold a branch to
  a standard the product does not meet, and the 'fix' silently becomes a scope change.**

### 2026-07-28 (cont. 5) — when the VERIFIER dies, the work is unverified

- Round 8's lead agent failed on an infrastructure condition (usage credits exhausted) after both
  verifiers had returned clean. The tempting read is "two greens, ship it" — but ADR-0240 puts the
  lead there precisely because verifiers have been wrong before. The orchestrator performed the
  lead role itself on a different model: re-ran the scope check, the loaded-terms control, every
  static gate, the mandated suites, and the critical parity audit (ribbon matrix values dumped
  from an origin/main worktree vs the working tree — byte-identical).
  **LESSON: an orchestration step can die for reasons unrelated to the work. Distinguish "the
  check passed" from "the check ran". When a verification step fails to complete, the work is
  UNVERIFIED regardless of what the other steps said — perform the role yourself or hold.**
- Round 8 also shows the right shape for a derived display string: the ribbon tooltip's verdict
  word is read off the class `_ribbon_cell_class` already assigned, not recomputed from the value.
  **LESSON: when a UI needs to restate a judgement the engine already made, read the engine's own
  artifact (the class, the enum, the status) — recomputing it creates a second source that can
  disagree with the first under exactly the inputs a testimony context will scrutinize.**

### 2026-07-28 (cont. 4) — match the proof to the page's hazard; a core queue closes

- /portfolio's hazard was state-posting forms, so the round's proof was shaped to it: byte-diff
  every <form> block against an origin/main worktree in TWO states (baseline + after-exclude),
  then exercise the exclude→restore round trip live — done independently by the implementer,
  the gate verifier, AND the lead. **LESSON: a generic gate proves generic safety; each page's
  conversion needs one proof shaped to that page's specific way of breaking (forms → byte-diff
  + round trip; drill JSON → byte capture; EVM → no-arithmetic diff audit).**
- The prototype's pf tiles use a LEFT edge where ctl's use a TOP edge — a token-pure .k-edge
  VARIANT was added instead of repurposing ctl's classes. **LESSON: when the design system has
  two near-identical vocabularies, extend with a named variant rather than bending the nearest
  existing class — the cascade pin test then documents the difference.**
- With rank 7 shipped, the redesign's 7-rank core queue is complete in 7 PRs over ~24h, the
  last five rounds zero-defect. The standing-requirements list (jarvis probe + promotion
  census, panelkit real click, loaded-terms control proof) is what made the streak possible —
  every one of them exists because an earlier round shipped the defect it now prevents.

### 2026-07-28 (cont. 3) — the clobber trap fires on PROMOTION, not just on new classes

- Round 6 promoted two existing styled divs (isolated-effect, counterfactual) to `.panel` for the
  shell — and jarvis's broad `.panel` rule immediately flattened the 3px severity edges app.css
  had been painting. Third firing of the same family, new trigger: not a NEW class this time but
  an existing element GAINING `.panel`. The standing computed-style probe caught it pre-verifier;
  the hud.css jarvis-scoped restoration is now the established fix, pinned by a browser test.
  **LESSON: audit theme-broad rules on every class ADDITION to an element, not only on new CSS —
  `class="panel X"` means X now competes with every broad `.panel` override in every theme.**

### 2026-07-28 (cont. 2) — prove the gate can fail before trusting its passes

- Round 5's loaded-terms audit (testimony-critical on /compare) passed 12/12 strings — and the
  lead only accepted it after running a known-dirty CONTROL ("deliberate concealed fraud")
  through ai.citations.introduces_loaded_terms and watching it return True. **LESSON: a guard
  that never fires in your session is unproven — pair every all-clean audit with one control
  case that MUST fail, in the same run, before believing the clean results.**
- Also promoted this round: the round-4 "script include + one real click" manual step became a
  permanent playwright-gated regression test (test_compare_panelkit.py) — checklist items that
  survive two rounds belong in the suite, not the checklist.

### 2026-07-28 (cont.) — markup can be complete while the page is inert; click it

- Round 4's implementer found /evm wearing the FULL panel-contract toolbar markup with zero
  behavior: panelkit.js is a per-page include and /evm never loaded it. No static check catches
  this — the markup is correct, the CSS paints, node --check passes. It was caught by CLICKING
  ⛶ ENLARGE in real chromium and reading `panel.is-big` back. **LESSON: for every page converted
  to the shell, the checklist is "script include present + ONE real interaction probed", not
  "markup matches the contract". A selector footnote: _page cache-busts static src to `?v=…`,
  so exact-match script-src selectors false-negative — match on a substring.**

### 2026-07-28 — a repeated defect family ends when the probe becomes a standing requirement

- Three same-family defects in one session (apollo scanline clobber, jarvis --bgfx dead token,
  jarvis verdict-band clobber): hud.css's broad per-theme rules silently out-rank new
  panel-contract classes. Round 3 made the fix procedural — the implementer must PROBE every new
  class's computed style in jarvis before claiming four-theme support, and the fidelity verifier
  re-measures it — and round 3 came back the session's first zero-defect SHIP.
  **LESSON: when the same defect family bites twice, stop fixing instances and change the
  process: encode the check as a standing per-round requirement (a measurement, not a reminder),
  and put it in BOTH the builder's and the verifier's mandate.**
- Mechanism worth reusing: version chips as plain links (selection = the URL) let the existing
  persistence ride for free — the cheapest way to avoid forking state is to not create state.

### 2026-07-27n — the first theory of a UI bug must survive the browser; and re-run surprising mutation kills

- **Diagnosing the stranded float tip, the first theory (hover + scroll) was falsified by its own
  mutation test**: chromium synthesizes mouse events on scroll, so the hover path self-heals and
  the "fix" was untestable. The reachable path was focus/touch (`tabindex=0` rows + no `blur` on
  scroll) plus a degenerate 0x0 anchor. **LESSON: for event-lifecycle bugs, enumerate every path
  that SHOWS the artifact (hover, focus, touch, timer) and every event that can END each one —
  the stuck state is whichever show-path has no reachable hide-event.**
- **A mutation "kill" flaked**: removing a defensive guard failed the test once (6.5s run) and
  passed on re-run (2.6s). Claiming that guard as mutation-proven would have been false.
  **LESSON: a surprising mutation kill gets one immediate re-run before it is believed — a flaky
  kill manufactures exactly the confidence mutation testing exists to prevent.**

### 2026-07-27m — a collision report names TWO boxes; I read one and assumed the other (ADR-0303)

- **The failure.** The four-theme visual pass reported two caption collisions (`/cei` 14x6px,
  `/trend` 6x10px). I wrote them down as *"the Y caption sits where the top gridline's label
  already is"* — reasoning from the chart source, not from the measurement. That framing turned a
  local defect into a convention change, and it is what the operator was asked to decide between.
  Measuring the actual boxes falsified **both** halves: on `/cei` the top gridline label clears the
  caption by **13px** and the real neighbour is a **bar value label**; on `/trend` the colliding
  caption is the **X** caption, which no Y-placement rule touches.
  **LESSON: an overlap is a relation between two rectangles. Identify BOTH from the measurement.
  Naming one and inferring the other from source reading is a guess wearing a measurement's
  clothes — and it survived four commits, an operator decision, and a full implementation.**
- **The cost of adopting before measuring.** The chosen rule ("Y caption above the plot, adaptively
  when the band is free") was implemented and passed its unit harness — then measured, and it chose
  *inside* on **all four** charted pages, changing nothing, at the cost of a caption whose position
  moves with the data. **LESSON: a green unit harness proves the rule does what you wrote. It says
  nothing about whether the rule was worth writing. Run the justifying measurement BEFORE adoption.**
- **What actually fixed it, in two lines.** Placement stays fixed (ADR-0298); the *data label*
  yields where it enters a caption's band. Generalises without touching the shared helper.
  **LESSON: when a shared convention and a local detail collide, move the local detail first —
  the convention's cost is paid by every chart, the detail's by one.**
- **A dangling `ADR-0303` citation was found in code merged one commit earlier**, crediting a
  `/forecast` fix that had been reverted, on a page not even in that test's `PAGES`.
  **LESSON: an ADR number written into code before the ADR exists is a forward reference that
  outlives the revert it described. Cite an ADR only once its file is on disk.**
- **Packaging trap.** `python -m build --wheel` writes to `dist/`; `build_installers.py` defaults to
  `dist/wheel/*.whl`. It silently embedded the previous version's wheel and produced nine
  installers byte-identical to HEAD — a version bump that shipped the old version. The gate does
  pin the embedded version to `pyproject`, so it would have failed. **LESSON: the failure mode to
  fear from a defaulted path argument is a silent no-op. Verify the artefact, not the exit code.**

### 2026-07-27l — a task that stays owed across four ADRs is a task nobody can repeat (ADR-0302 addendum)
- **The four-theme visual pass was owed since 2026-07-27b and survived four ADRs untouched.** Not
  because it was hard — because it was *unrepeatable*: eyeballing four themes x three scales x
  every chart page is ~100 screenshots, and nobody re-checks 100 screenshots. Decomposing what
  "legible" actually asserts — contrast, computed size, real uppercase, clipping, collision — made
  it a 22-second test that measured 144 caption renders and came back clean.
  **LESSON (generalizes → Part V): when an item stays owed across sessions, the problem is usually
  its FORM, not its priority. Ask what it would take to make it repeatable; a manual check that
  nobody repeats is a check that isn't being done.**
- **I took a shortcut for cost and encoded the assumption it rested on — which is the only reason
  it was safe.** Factoring the matrix (colour per theme, geometry per scale) cut 72 page loads to
  22 on the reasoning that themes only redefine colours. The step-0 assertion failed immediately:
  apollo is `font-family:'IBM Plex Mono'`, so caption widths genuinely differ per theme, and
  apollo's wider glyphs are the likeliest clip. **LESSON: when you optimise a check by assuming
  two dimensions are independent, assert the independence in the same change. The shortcut then
  invalidates itself instead of quietly halving your coverage.**
- **A check for "X is missing" must distinguish "the thing carrying X never rendered".** The first
  run flagged `/resources` and `/margin` as having no captions. Both were right to have none: one
  needs a resource picked from a dropdown, the other needs tasks named "margin". **LESSON: an
  absence assertion needs a presence precondition, or it manufactures defects — and a
  manufactured defect costs the next session more than a missed one, because it sends them hunting
  something that was never there.**
- **Three self-inflicted harness traps, none of them product defects, all costing real time.**
  `wait_until="networkidle"` never settles against an app that polls (heartbeat 3s, sysmon 2s);
  `| tail` buffers a long run to EOF, so the progress prints added *specifically* to make it
  observable were invisible; and **`pkill -f <pattern>` kills the shell running it** when the
  pattern appears in that shell's own command line — which produced two "failed" runs that had
  nothing wrong with them. **LESSON: when a job hangs or dies, suspect the harness before the
  subject. I diagnosed the product three times before diagnosing my own tooling once.**

### 2026-07-27k — when you add an optional parameter, test the DEFAULT path (ADR-0302)
- **The dangerous mutant was not the new feature failing — it was the new feature firing when
  nobody asked.** Adding an optional `y2Label` to the shared caption helper, the four mutants I ran
  included "emit it unconditionally". That one adds a third caption to **every existing caller**,
  silently, and no assertion about the *new* behaviour catches it. Only an explicit "omitting
  `y2Label` leaves existing callers at two captions" does. **LESSON (generalizes → Part V): an
  optional parameter has two contracts — what it does when supplied, and that nothing changes when
  it is not. The second is the one that breaks callers who never heard of it, and it is the one
  people forget to assert.**
- **Extending a convention is not the same as breaking it — but only if you can say why.** ADR-0298
  established "one convention" for axis captions, so a third label looks like a violation. It is
  not: the rule is one *implementation*, one *token*, one *placement law*, not "exactly two
  labels". Y2 goes through the same node builder and the same `.ch-at` class, so the queued
  type-ramp change still moves one value. **LESSON: before extending a rule, restate what the rule
  actually protects. If the extension preserves that, it is an extension; if you cannot restate it,
  you are probably forking the convention.**
- **A decision that belongs to the operator should be surfaced BEFORE the batch that needs it, not
  during.** Batch 2 hit the combo-chart problem, captioned the primary pair, and recorded the gap
  rather than improvising. Asking at the boundary meant one decision unblocked three modules
  (`wbs`, `sra`, `margin_dashboard`) instead of three separate mid-batch judgement calls that would
  have been hard to reverse. **LESSON: when a gap will recur, stop and name it; a convention
  invented under batch pressure gets copied before anyone reviews it.**
- **A build step that rewrites N files is not interruption-safe.** Regenerating the nine installers
  hit the 120s foreground timeout in batch 2, was killed mid-write, and left `tier3.ps1` a version
  behind `tier1`/`tier2` — caught only by the cross-tier drift check. Run it in the background
  where it cannot be halved. **LESSON: for any generator that writes a set, treat "it was
  interrupted" as a real state and keep the check that proves the set is internally consistent.**

### 2026-07-27j — test a proposed classifier against the whole population, not the case in front of you (ADR-0301 addendum)
- **My "better" regex was worse, and only running it over every module caught that.** The ledger's
  proxy for "is this a chart" (grep the SVG namespace) had just mis-classified `path.js`, so I wrote
  a sharper one — an `<svg>` root *and* a declared plot rect — and, before swapping it in, ran it
  against all 30 modules. It mis-classified **five**: `performance.js` and `margin_dashboard.js`
  name their geometry `L/R/T/B` rather than `padL`; `resources.js`, `sra_jcl.js` and `sra_ssi.js`
  build through a local `svg()` factory rather than `svgEl("svg")`. It *also* still called `path.js`
  a chart. **LESSON (generalizes → Part V): a discriminator that is right about the case in front of
  you and wrong about five others is a regression dressed as a fix. Run a proposed classifier over
  the entire population and diff it against the current classification before adopting it — the
  disagreements are the whole point.**
- **When a property cannot be computed, price the exception instead of faking the computation.**
  The fix was not a cleverer heuristic but an explicit `INCIDENTAL_SVG` list: the module, the
  reason, and a test closing the three ways an escape hatch becomes a dumping ground (an entry not
  in the parent bucket; an entry that never needed excusing; an entry that has since gained
  captions). Parking a real chart there now costs two deliberate edits and a written justification.
  **LESSON: an escape hatch is safe in proportion to how expensive and visible it is to use.**
- **An ADR's incidental factual claims inherit no authority from its decision.** `path.js` sat in
  the wrong bucket because ADR-0298 asserted it "does draw SVG axes" — inside a *corrections* list,
  which is exactly the context that reads as already-verified. It draws a DOM table plus one
  two-element SVG connector overlay. **LESSON: a decision record is authoritative about the
  decision. Its supporting observations are still claims, and they age.**
- **`| head -2` SIGPIPE-killed the installer generator after ONE of nine files.** I piped
  `build_installers.py` to `head` to keep the log short; `head` exited after two lines, the producer
  took SIGPIPE, and the run died mid-sweep leaving **2 installers at the new version and 7 at the
  old**. Exit status looked fine because the pipeline's status is `head`'s. The lockstep guard
  caught it (5 failures), which is precisely the ADR-0148 incident it was written for — the
  operator once reinstalled and got stale JS. **LESSON: never pipe a command that WRITES artefacts
  into `head`/`grep -m`/any early-exiting reader. Redirect to a file and summarise afterwards.
  Truncating a log is not free when the producer is still working — and a half-finished artefact
  set is worse than none, because it looks complete.**
- **The failure arrived as "5 failed" in a background run I could have waved away.** The previous
  entry's lesson (a background suite is a snapshot) cuts both ways, and this was the other way: it
  was a real, current defect. What separated the two cases was ten seconds of diagnosis — reading
  which test failed and checking the artefacts by hand (`grep` the embedded version out of all nine
  installers) — not a prior about background runs.
- **Name the gap, do not improvise across it.** `wbs.js` is a combo chart whose right axis the
  shared helper cannot caption. Captioning the primary pair is strictly better than two unlabelled
  axes and says nothing false; inventing a second convention mid-batch would have undone ADR-0298.
  Recorded as a decision owed, with the two modules that will also need it.

### 2026-07-27i — a caption is an assertion; a spec written without running the app cannot make it (ADR-0301)
- **Four of the five captions I was told to apply were wrong about what the chart plots.** The
  applyable spec's §3 table said `curves.js` plots cumulative dollars (it plots activity counts),
  `resources.js` plots FTE demand per week (it plots work booked in **working days** over a
  runtime-chosen day/week/month bucket), `cei.js` has a secondary ratio axis (it has none — the CEI
  figure is a text callout), and `drift.js` plots version-vs-slip (it plots forecast **dates**
  against three forecast **methods**). Every one was caught by reading the rendering code before
  writing the caption. **LESSON (generalizes → Part VI): a caption is an assertion about what the
  reader is looking at. On a testimony tool, transcribing one from a document written without a
  running app is the same defect class as a false `[ok]` — our own output stating something we
  could have checked and didn't. Derive labels from the code that draws the pixels.**
- **A correction landed and the things derived from it were left standing.** ADR-0298 corrected the
  census — eleven modules render no SVG — but the spec's §5 *batch table*, which is derived from
  that census, was never revised. So its batch 1 is 4/5 DOM visuals the SVG helper cannot serve, and
  anyone following it would have written five calls that could not work. **LESSON: when you correct
  a premise, grep for what depended on it.** This is the same shape as yesterday's "correcting a
  figure is a grep, not an edit", one level up: it applies to premises, not just numbers.
- **A guard that cannot be completed should say so and name what does converge.** `histogram.js`
  turned out to carry a *third* local caption implementation past the two ADR-0298 retired; the
  `SECOND_CONVENTION` regex missed it because the regex pins variable names (`xt`, `yt`) and this
  one used `cap`. Widening it to `cap.textContent` would fire on two modules that use `cap` for
  legitimate non-axis text — a name-based regex simply cannot decide whether a `<text>` node is an
  axis caption. **LESSON: rather than widen a guard until it produces false positives, record the
  limitation and name the property that actually converges — here, the `PENDING` ledger reaching
  empty, at which point every SVG chart provably calls the helper.**
- **Defer with the reason written into the artefact, not the PR.** `drift.js` needs a caption
  decision *and* a layout nudge its batch may not make, so it stays in `PENDING` with both reasons
  as a comment in the ledger — where the next session reads it, rather than in a merged PR body
  nobody re-opens.
- **A long-running background test job is a snapshot, not a verdict.** The full suite reported
  `test_handoff_top_section_pins_the_current_pyproject_version` FAILED. It was real at the moment
  that test executed — the run had started before the handoff was rewritten, so it compared the old
  handoff (1.0.105) against the new `pyproject` (1.0.106) — and it was already false by the time I
  read it. **LESSON: when a background suite reports a failure, re-run THAT test against the current
  tree before believing it OR dismissing it.** Both errors are available here: believing a stale
  failure wastes a fix, and waving one away as "probably timing" is how a real defect ships. The
  cheap discriminator is a targeted re-run plus checking the two values the assertion compares.
- **A squash-merge orphans any SHA captured before it.** `mpxj_ref()` pins the last commit touching
  `tools/mpxj`; the pin shipped in v1.0.105 is **not an ancestor of `main`**, surviving only on an
  unmerged branch, so the operator's converter download depended on that branch not being deleted.
  Regenerating moved it onto `main`. **LESSON: a squash-merge gives identical content a NEW SHA. Any
  workflow that captures a commit SHA as a durable pointer must re-resolve it against `main` after
  the merge, or it is pinning something that can vanish.**

### 2026-07-27h — a guard that greps prose measures the documentation, not the behaviour (ADR-0300)
- **The guard I wrote to prevent a CI leg from being silently deleted passed with the leg gutted.**
  It asserted that the windows job mentioned `Junction`, `SymbolicLink` and `subst`. Mutating the
  reparse-point loop to `@("Directory")` left every explanatory comment naming both shapes in place,
  so the test stayed green. Removing every `subst` *call* left a `::warning::` string mentioning
  subst, so it stayed green again. **LESSON: when asserting that something RUNS, read comments and
  step names out of the text first, then pin an invocation (`& subst`, `$env:X =`,
  `New-Item … -Target`) rather than a word.** A well-commented file is the easiest thing in the world
  for a text guard to pass. This is the same family as "a string pin detects a rewording, never a
  falsehood" (2026-07-27f) seen from the other side: there the literal was too tight, here it was too
  loose, and both times the fix was to ask *what behaviour is the contract?*
- **I found it only because I mutation-tested my own new test, not just the code it guards.** The
  standing rule (ADR-0298) says mutate the guard; the temptation is to mutate the *product* and call
  it done. Six mutations, each required to fail, took about two minutes with file backups.
- **A leg that cannot fail is indistinguishable from a leg that passes.** Two legs shipped last
  session did exactly that: one satisfied itself from the checkout while appearing to prove a
  download, another swallowed a mid-run abort because a later command reset `$LASTEXITCODE`. So each
  new leg here permanently carries a mutation step that breaks the guard in a scratch copy of the
  installer and requires the leg's own assertion to fire — including an assertion that the mutation
  *applied*, since a stale needle would silently re-run the unmutated installer and report success.
  **LESSON (generalizes → Part V): the CI step that proves a defect cannot recur needs its own proof
  that it would still notice. Encode it as a step, not as a note in an ADR.**
- **Choosing OFFLINE mode was a correctness decision, not an optimisation.** With the converter fetch
  reachable, a destroyed destination would simply be re-downloaded and the leg would go green over
  real data loss. **LESSON: when a system self-heals, disable the healing in the test that checks for
  the wound.** The same reasoning made the setup step feed the converter from the checkout rather
  than the network — cheap *and* it isolates what is under test.
- **A dangling citation is a claim with no reachable source.** Thirteen shipped sites — nine
  installers, three templates, one test — cited `ADR-0300` for the symlink defect, which had been
  filed as ADR-0299 *Addendum 2*. Nothing failed: `tests/test_state_docs.py` anchors on the highest
  ADR **on disk**, so a citation pointing *past* the end of the record is invisible to it. **LESSON
  (generalizes → Part VI): this tool's whole thesis is that every figure has a citation you can
  follow. Apply it to our own decision record — a reference into `docs/adr/` should be resolvable at
  the moment it is written, and "I'll file it as an addendum" is not the same as what the code says.**
- **An inherited blocker was never re-tested, and it was false.** "The four-theme visual pass needs a
  browser this sandbox cannot automate" had been copied forward across handoffs since 2026-07-27b.
  This container ships Chromium at `/opt/pw-browsers` with `PLAYWRIGHT_BROWSERS_PATH` already set;
  `pip install playwright` plus an explicit
  `executable_path="/opt/pw-browsers/chromium-1194/chrome-linux/chrome"` launches it and renders. The
  *real* obstacle was one version skew — the pip driver wants build 1228, the image has 1194, so a
  bare `launch()` dies with "Executable doesn't exist" and reads like "no browser here". **LESSON: an
  inherited "cannot" is a claim with a shelf life. Environments change between sessions; re-test the
  blocker before you re-copy it, and when a tool says "not installed", check whether it means "not
  installed" or "installed at a version I did not expect".** Recorded precisely: the browser is
  verified, the *pass* is not — do not let the correction over-claim in the other direction.
- **A `pull_request` `paths:` filter matches the WHOLE base…head diff, not the pushed commit.**
  Observed, and it contradicted what I had just written in a PR body: a docs-only push to this branch
  re-ran `installer-smoke` (windows + linux) because the PR's cumulative diff still touches
  `.github/workflows/installer-smoke.yml`. Useful both ways — every push to a PR that has ever
  touched installer content re-validates it (good), and each one costs a windows run (worth batching
  commits). **LESSON: `paths:` on `push` filters the commit; `paths:` on `pull_request` filters the
  PR. Do not reason about one from the other.**
- **A count taken from the wrong artefact reads exactly like a verified one.** I wrote "eleven steps
  and seven installs" into an ADR from a glance at the YAML; the log says **ten steps and nine
  installer runs**, and grepping `-File` over the workflow says 14 because `Get-ChildItem -Recurse
  -File` matches. Same family as last session's 50-vs-54. **LESSON: derive a number from the artefact
  that actually produced it — for "what did the job do", that is the job log.**
  **And the sharper half: I corrected it in the ADR and left it standing in the HANDOFF**, where it
  survived four commits inside the doc the SessionStart hook injects into every session. Last session
  learned "a number repeated across three artifacts is one unverified claim copied three times"; this
  session learned its corollary. **LESSON: correcting a figure is a `grep`, not an edit — fix every
  copy in the same commit, or the one you missed becomes the one that gets quoted.**
- **Read-before-write caught three traps in one leg**, none of which would have failed loudly: the
  installer had to be copied out of the checkout or `$PSScriptRoot`'s parent would supply a valid
  source and the link would never be reached; `SMOKE INSTALL OK`, not `DONE`, is the final line in
  smoke mode; and the reparse point had to be deleted with `[IO.Directory]::Delete($link, $false)`
  because `Remove-Item -Recurse` can empty a junction's target — my own test cleanup would have
  reproduced the bug it was testing for.

### 2026-07-27g — I found the bugs I was replacing and missed the ones I was introducing (ADR-0299)
- Across three PRs, six installer defects were fixed. **Three were mine, and an outside check caught
  every one** — a parallel session's report, that session's PR (twice), and a CI leg I had just
  added. My own verification was real and extensive, and it was systematically blind in one
  direction: I exercised the paths I was BUILDING (fresh install, download, offline) and not the
  states a user could already BE IN (an existing converter, a drive root, a symlink).
  **LESSON: enumerate the pre-existing states your change can encounter, not just the flows it
  adds. "Does my new path work?" is a different question from "what can my new path now reach?"**
- **Widening what a step may SELECT widens what it may DESTROY.** All three of my defects came from
  the same root: I broadened the converter search, and each new candidate became a new thing the
  `rm -rf` could point at. I fixed it twice with better path comparison and was wrong both times.
  **What held was staging: read and verify the source completely, THEN swap.** Proved independent
  by mutation — with the path guard disabled the converter still survived, only the message
  degraded. **A detection must be correct on every platform to protect anything; a staging step
  protects even when the detection is wrong. Prefer the defence that fails safe.**
- **Three literal test pins broke on CORRECT fixes in one session.** The worst had guarded the MPXJ
  block for months while asserting the exact sentence that was the lie (`"native .mpp import stays
  OFF"`). **LESSON: a string pin detects a REWORDING, never a FALSEHOOD. Pin a literal only when
  the literal itself is the contract; otherwise assert the behaviour or the invariant.**
- **A green check only proves the branch the job actually walked.** Twice a passing CI leg hid the
  thing it existed to prove: `$PWD/tools/mpxj` is a search candidate, so both my local harness and
  the first windows leg silently satisfied themselves from the repo checkout while appearing to
  test the download. **Read the log for which branch ran; and make the leg ASSERT the branch, not
  just the outcome.**
- **Judge a duplicate PR by its content, never its title.** Two PRs from one parallel session on one
  branch needed OPPOSITE verdicts — #447 was regressive (merging it would have stripped the
  download from main), #449 was additive and correct. Only `git show <branch>:<file> | grep` for the
  markers of the shipped work distinguished them. Reading either PR's own description would have
  gotten it wrong.

### 2026-07-27c — three months of green CI never ran the way the operator actually installs (ADR-0299)
- **The bug was not in the code; it was in the shape CI never tested.** The installer deployed the
  MPXJ converter from `<installer dir>/../tools/mpxj`. Every test and every CI job ran it **from the
  repo checkout**, where that path is correct — so it passed, always. The operator has no clone and
  runs a single downloaded file from `~/Downloads`, where the same expression resolves to
  `%USERPROFILE%\tools\mpxj`. It missed, warned once, and printed a green `DONE`; every `.mpp`
  import then failed, and `.mpp` is the tool's primary input. **LESSON: a test that runs from the
  developer's layout cannot validate a deploy path that has a different layout. When the deploy
  instruction is written down in the handoff — "download ONE file into Downloads and run it" —
  make CI execute exactly that, literally, including the directory it lands in. The gap was not
  subtle logic; it was a working directory nobody reproduced.**
- **A "one-file installer" is only self-contained for the parts you actually embedded.** The wheel
  was embedded, so the promise felt true; the 17 MB Java converter was not, and the header's "no
  internet needed for the tool itself" quietly covered for the omission. **LESSON: when a component
  advertises self-sufficiency, enumerate what it needs at RUNTIME and check each item is either
  embedded or fetched — a partial guarantee reads exactly like a whole one right up until the
  feature it silently dropped is the one the user needs.**
- **An optional step killed the mandatory ones.** Under `set -euo pipefail`, a failed `ollama pull`
  — explicitly documented as skippable — terminated the installer *before* the launchers,
  uninstaller and README were written. **LESSON: `set -e` makes every unguarded command mandatory
  regardless of what the docs call it. Anything labelled optional must be wrapped in `if …; then`
  (or `|| true`) or the label is a lie; and order matters — put the essential artifacts BEFORE the
  optional downloads so a late failure cannot un-install what already succeeded.**
- **My own first sweep produced twelve false positives.** The export-route scan reported 12 failing
  endpoints; every one was my harness omitting a required query param, not a defect. Re-run with
  real params derived from the engine, all 76 route/format combinations were clean. **LESSON: a
  red result from a harness you just wrote indicts the harness first. Disproving those twelve cost
  one iteration; "fixing" them would have been twelve changes to working code — and the standing
  rule is that a mistaken fix is worse than the drift it chases.**
- **Separate the live bug from the latent one, in the write-up.** `pull_model` really was
  mis-timed-out (a non-streaming multi-GB download on a 120 s budget), but nothing calls it, so it
  had never hurt anyone. It got fixed and labelled latent. **LESSON: shipping a latent fix inside a
  bug report inflates the apparent severity of the real defect and erodes trust in the next report.
  Fix it, say it was a trap not a symptom, and let the reproduced failure carry the headline.**
### 2026-07-27c — "is this an issue?" was the highest-value question of the week; and a fix that would have opened a destructive edge
- **The operator asked whether an installer warning mattered, and the honest answer was "not the way
  you fear, but yes — worse than you think."** They saw `native .mpp import stays OFF` on a machine
  where `.mpp` import was demonstrably ON. My first instinct was to reassure ("benign on the upgrade
  path — the else branch only warns"), and that was true but incomplete. **LESSON: "harmless" and
  "correct" are different findings. An installer that misreports the capability of the tool it just
  installed is a correctness defect on a testimony tool, even when nothing is broken. Finish the
  question before closing it — the reassuring half of an answer is where defects hide.**
- **I executed the shipped code instead of reading it.** Rather than reasoning about the PowerShell,
  I lifted the `# --- 3b.` block verbatim out of the *generated* `install-tier2.sh`, stubbed the
  three names it borrows, and ran it under the installer's own `set -euo pipefail` against four
  machine layouts. The bug appeared as a table row where the printed sentence and the filesystem
  disagreed. **LESSON (reinforces ADR-0289): shell and installer logic is as testable as Python —
  extract the real section from the ARTIFACT THAT SHIPS, stub the ambient names, and run it. A
  source-pin test (`assert "…" in template`) would never have found this, and indeed the existing
  pin asserted the *wrong sentence* was present and passed for months.**
- **The right assertion was an invariant, not a string.** The test I drafted does not check that a
  message appears; it checks that *whatever the installer claims about native `.mpp`, the filesystem
  agrees* — looked up exactly where the runtime's walk-up discovery looks. **LESSON: when guarding a
  report, assert the agreement between the report and the reality it describes. String pins ossify
  the wording and are blind to the lie.**
- **My own fix would have destroyed operator data, and only a mutation caught it.** Widening the
  converter search to `SF_MPXJ_HOME`/CWD quietly made the *already-installed* copy selectable as the
  source — and the copy step `rm -rf`s the destination before copying. A re-run would have deleted
  the operator's only converter. Guard added, then mutation-tested both ways to prove it was
  load-bearing. **LESSON: widening a search path is not a safe, additive change when the consumer of
  that path is destructive. Whenever you add candidates to a lookup, ask what happens if a candidate
  IS the target — and prove the answer with a mutant, not an argument.**
- **Verify the advice, not just the code.** The new message tells the operator to download the
  repository ZIP; before writing it I checked `git ls-files tools/mpxj` and confirmed all 28 files
  (converter class + 24 jars, no LFS) are tracked, so the ZIP really carries them. That check is now
  a test, so the advice cannot rot silently. **LESSON: remediation text is a claim the tool makes.
  Test it like one — the previous message advised setting `SF_MPXJ_HOME`, which the installer never
  read.**
- **The bad instruction was mine, in a durable doc.** The DEPLOY NOTE I had been carrying forward in
  every handoff told the operator to download the single `.ps1` into `Downloads` — the one layout
  that guarantees the converter is not found. It rode along unchallenged for many sessions because
  it *looked* like settled knowledge. **LESSON (reinforces Part V): a handoff line repeated often
  enough starts reading as verified fact. Re-derive load-bearing operational instructions against
  the code they drive, especially the ones you have copied forward more than twice.**
- **Stopped mid-flight without losing the work.** The session was called to a handoff before the fix
  landed, so the evidence, both ready-to-apply blocks and the drafted test went into
  `docs/PLAN/MPXJ-CAPABILITY-REPORT.md` rather than a scratchpad that dies with the session.
  **LESSON: when a session ends with a diagnosis but no patch, the diagnosis is the deliverable —
  commit it in enough detail that the next session applies rather than re-derives.**

### 2026-07-27b — a spec written without a runtime had five false premises; the mutants caught my guard, not my code (ADR-0298)
- The AXIS-TITLES spec is genuinely good work — its census of 58 modules is exact and its caption
  wording is sound. But it was authored with **no Python, no app, no network** (it says so), and
  **five** load-bearing implementation claims failed on contact: a helper that does not exist
  (`SFChartFrame.text`), CSS tokens that do not exist (`--sf-fs-label`, `--sf-font-mono` — the
  theme file is colour-only), a module described as missing an X caption that already had one
  (`scatter.js`), a "not exempt" Gantt that renders **HTML** and therefore cannot take an SVG
  caption, and stale golden SHAs plus a wrong doc path. **LESSON: an applyable spec's OBSERVATIONS
  (what the code contains) survive without a runtime; its PRESCRIPTIONS (what to call, what token
  to read) do not. Verify every symbol and every token the spec tells you to use actually exists
  before writing a line — that check took minutes and would have produced five broken commits.**
- **The mutation test caught MY GUARD, not my code.** My first "size must come from the token"
  assertion sliced the source from `function axisTitles` forward — and the planted numeric
  `font-size` sat in the node-building helper *just above* that line, so the mutant passed. The
  test was green and worthless in exactly the dimension it existed for. **LESSON: mutation-test the
  ASSERTION's reach, not just the code's behaviour. A guard that greps a window is only as good as
  the window; prefer slicing to a semantic boundary (the whole block) over an offset.**
- **`git checkout --` is not an undo when the tree is dirty.** Reverting a mutant that way wiped a
  legitimate uncommitted edit in the same file and I only noticed because the ledger test failed
  with a name I did not expect. **LESSON: mutation-test with file backups (`cp` to a scratch dir),
  never with git, whenever the working tree carries changes you have not committed.**
- **A heuristic that under-detects is worse than no heuristic, because it looks like coverage.**
  The spec's tick-regex found 14 of 28 remaining chart modules and said nothing at all about the
  dozen HTML-rendered visuals. Replacing it with an exhaustive three-way ledger (captioned /
  pending / not-applicable) made the remaining work *countable* and made an unclassified new module
  a hard failure. **LESSON: prefer an explicit ledger over a clever matcher for "what still needs
  doing" — the ledger cannot silently shrink, and it forces triage of anything new.**
- **Say what you did not verify.** The design system's DoD wants a four-theme rendered pass; this
  sandbox has no browser automation, so the ADR, handoff and PR all say the visual pass is *owed*
  rather than implying the static + node layers covered it. **LESSON: an unchecked DoD box is a
  disclosure, not a footnote — name it where the reviewer will see it.**

### 2026-07-27a — splitting a monolith is a test-namespace problem, not a code-move problem (ADR-0297)
- The code move itself was the easy 90%: cut byte-ranges by script, re-export with `X as X`
  (the one idiom that satisfies BOTH mypy-strict's explicit-reexport rule and ruff F401), let
  F821/F401 + mypy find the misses. The hard 10% was entirely about **monkeypatch targets**:
  Python resolves a callee in the CALLING module's namespace, so moving a call site silently
  disconnects every `setattr(app_mod, ...)` spy aimed at it. **LESSON: before moving code, grep
  the suite for every setattr on the source module and classify each by WHERE ITS CALL SITE will
  end up — that list, not the import graph, is the real blast radius of a Python refactor.**
- I got two of the eleven retargets wrong — in OPPOSITE directions (`work_to_go_census` is called
  from app's `_perf_version_block`, not state's `summary_for`; and one test READ `real` off the
  app module after the import vanished). Both failed loudly within seconds because the
  perf-contract suite pins call COUNTS, not just outcomes. **LESSON: op-count pins (ADR-0249)
  double as refactor armour — a suite that counts calls turns "silently ineffective spy" (the
  worst refactor failure, a test that passes while testing nothing) into an immediate red.**
- The strongest behaviour-freedom proof cost nothing: the three dashboard payload golden SHAs
  (ADR-0281) passed untouched across the split. **LESSON: goldens you already own are the
  cheapest refactor oracle — run them FIRST after a big move; a byte-identical payload closes
  the argument in a way "all tests green" doesn't quite.**
- Scoping discipline held under temptation: the full split (19k lines → modules) wants to be one
  heroic PR, and phase 1 (state machinery only, 1,616 lines) looks "small". But phase 1 is the
  piece with the trickiest coupling (caches, epochs, single-flight, 126 imports) — landing it
  alone, verbatim, with the patch-rule documented, makes phases 2-3 mechanical for whoever does
  them. **LESSON (ADR-0195 reaffirmed): cut the phase with the highest coupling-to-size ratio
  first, while the file is still hot in context — the cheap bulk (HTML helpers) can move any day.**

### 2026-07-26a — the two-PR sequencing paid for itself; and a golden SHA is a tripwire, not proof (ADR-0296)
- The `status_mix_uids` trim landed exactly as sequenced: ADR-0295's resolver fix + forward guard
  FIRST, the lazy trim SECOND. When the trim flipped the dashboard drill to `{ segment: name }`
  descriptors, the guard test (server-resolved segment == the card's own count, for every card in
  the manifest) was already sitting there to catch any regression — the trim's riskiest property
  was pinned before the trim existed. **LESSON: when change B deepens reliance on a property that
  change A establishes, commit A's guard test in A's PR, phrased so B cannot land without
  satisfying it. The guard is cheap in A; it is a bug report in B.**
- **Re-pinning a golden SHA is only honest when something else proves the delta.** The three
  ADR-0281 payload SHAs had to change (the payload lost a key), and a bare re-pin would have
  laundered ANY payload change through the same commit. What makes it safe: the new trim tests
  prove at ROW level that every count survives and every segment drill returns identical
  activities, so the SHA delta is exactly the removed key and nothing else. **LESSON: a golden
  hash detects change; it never explains it. Every re-pin needs a companion test that proves the
  intended delta is the only delta — otherwise the golden silently becomes "whatever HEAD does".**
- **Not every categorical bar went lazy, and the asymmetry is the design.** Status/type/completion
  segments are re-derivable by NAME from predicates the server owns; WBS groups partition by
  arbitrary data values, so they keep explicit UID arrays. **LESSON: lazy descriptors work only
  where the name is a total function to the set. If re-deriving needs the data itself, shipping
  the ids IS the honest design — don't force the pattern past its precondition.**
- Payload numbers for the record: the arrays were **87.6%** of /api/dashboard; growth per version
  9,698 B → 1,195 B. Second confirmation (after ADR-0288's 46%) that per-activity ID arrays
  dominate these payloads — worth checking any NEW chart payload for the same shape at design time.

### 2026-07-25d — scoping a perf change surfaced a shipped correctness bug (ADR-0295)
- The `status_mix_uids` trim looked like pure plumbing: swap an id array for a segment name, reuse
  the ADR-0288 pattern. Before building it I probed its core assumption — "the drill resolves the
  card's own file" — with two distinct Projects loaded. It doesn't: `_pick_scorecard_version`
  searches the ACTIVE population only and silently falls back to `versions[-1]`, so a non-active
  card's drill listed the active Project's activities under the clicked card's label.
  **LESSON: before building on an assumption, write the probe that would falsify it — especially
  when the assumption is "this obviously routes to the right place." The probe cost 20 lines and
  found a shipped, operator-visible wrong-data bug.**
- **The perf change would have upgraded the bug from visible to invisible.** With explicit UIDs,
  the substituted file produces a half-empty, obviously-broken drill. With a lazy segment name,
  the substituted file produces a fully self-consistent, plausible, WRONG activity list.
  **LESSON: lazy resolution deepens trust in the resolver. Any change that moves data derivation
  from "shipped with the view" to "resolved on demand" must first prove the resolver's identity
  guarantees, because it removes the incoherence that used to expose mis-resolution.**
- **Silent fallback is the defect pattern, again.** The resolver's `versions[-1]` default was
  correct for its original caller (a page with its own version selector) and wrong for a drill
  trigger carrying an exact key. **LESSON: "fall back to something reasonable" is only safe when
  the caller can SEE what was chosen. For programmatic callers that name an exact target, a miss
  must be an error — substituting is how wrong numbers acquire the right labels (Law 2).**
- Fix ordering mattered and was itself a decision: correctness PR first (ADR-0295), trim second,
  never folded — the standing "a correctness fix never rides with a perf change" rule, third use.

### 2026-07-25c — I wrote a number into a handoff as an instruction, and it was wrong (ADR-0294)
- Yesterday's handoff told the next session: *"the ONE hypothesis that survived — skip
  `_strip_namespaces`, **114 ms / 8.1%**, implement it."* Today I implemented it, measured it
  end-to-end, and **reverted it**. The walk really does cost 114 ms — that number was never wrong.
  What was wrong was the inference that deleting it *saves* 114 ms: the replacement (rebuild the
  21 MB string, 52.9 ms + scan for `xmlns`, 7.4 ms) costs **60 ms**, and the parser only hands back
  **7 ms** because ElementTree's namespace handling is nearly free. **LESSON: a component
  measurement prices what you REMOVE. It is silent on what you ADD in its place. Never promote a
  component delta to a predicted win without an end-to-end A/B of the real function.**
- **The A/B itself needed two instruments to be trustworthy.** Wall-clock said −28.7 ms (−1.8%) with
  samples ranging 1,503–4,989 ms — useless. CPU time said median −55.5 ms but **min-to-min −8.0 ms**.
  **LESSON: when the median and the minimum of the same measurement disagree by 7x, you are
  measuring allocator/GC state, not work. Report both, and believe the one that survives repetition.**
- **Writing a forward-looking claim into durable state is a commitment, and it propagates.** The
  handoff is auto-injected into every session, so a wrong "implement this, here's the number" would
  have been read as settled fact by whoever picked it up — they'd have shipped a mutation of the
  document text *before parsing*, on the most parity-critical path in the tool, for an unmeasurable
  few percent. **LESSON: mark forward-looking estimates in the handoff as HYPOTHESES with the
  measurement still owed, and reserve the declarative voice for what has been proven end to end.**
- **Closing an item as "declined" is a real deliverable.** Item 6 ships no code. What it ships is a
  profile of record and five hypotheses with their kill-shots attached (bytes-not-str is *slower*;
  `Tasks` is 78.7% of the DOM so selective parsing has no headroom; a per-task dict saves 1%; lxml
  is a binary dep across 9 installers; the pre-strip above). That list is worth more than a 2%
  optimisation, because it stops the next five sessions from re-deriving it. Third precedent now,
  after ADR-0290's declined rename and ADR-0292's two untouched cache tiers.

### 2026-07-25a — the measurement killed two of my three fixes, and that was the deliverable (ADR-0293)
- Perf item 5 arrived as five words: *"an MPP capability probe."* I had three candidate fixes before
  measuring anything, and **two of them were wrong**:
  **(a)** memoise the JRE lookup process-wide — it costs **0.3 ms**, so the entire purchase would
  have been microseconds in exchange for a stale "no Java here" answer that outlives the operator
  installing a JRE; **(b)** pre-warm the JVM in the background — the whole window between the upload
  arriving and the first conversion starting is **97 ms**, so there is nothing to overlap the 1.35 s
  MPXJ warm-up with. **LESSON: a backlog item's NAME is a hypothesis, not a finding. Measure what it
  points at before you design the fix for it — half the time the named thing is already free and the
  real cost is one layer over.**
- **The ADR-0292 order-dependence trap bit again, in a completely different subsystem.** My first
  reading said the persistent batch JVM was **1.4 s slower** than a one-shot for a single file
  (2.99 s vs 1.58 s) — a regression on the most common case, and I nearly went looking for it.
  Re-measured interleaved and repeated: **1.52 s vs 1.49 s** at N=1 and **2.71 s vs 11.74 s** at
  N=8. The first number was cold page cache on the MPXJ jars, because the server path ran first.
  **LESSON: the "measure A then B" habit is a bug generator. Interleave and repeat by default —
  this is now the second session in a row where the naive ordering produced a confident wrong
  answer.** (Promoted alongside the ADR-0292 entry below; treat it as standing practice, not a
  one-off.)
- **What actually survived was I/O, in the layer above.** The upload path spilled every `.mpp` to a
  temp file *before* asking whether the machine could convert one at all — 16 files = **3.2 MB**
  written then discarded, and the operator's real files are ~10 MB, so a 500-file folder is **~5 GB**
  of pointless writes. Nobody would have found that by profiling CPU; it only showed up because I
  counted `write_bytes` calls in the failure case. **LESSON: profile the FAILURE path too. The
  happy path was fine; all the waste lived where the answer was "no".**
- **Scoped the cache to the ingest, not the process — deliberately, and it is the whole safety
  argument.** A process-wide memo would need invalidating the moment the operator installs a JRE
  and retries, and a stale answer that outlives its own fix is worse than the cost it removed. A
  batch session is one ingest; the next upload re-probes; there is no long-lived answer to get
  wrong. **LESSON: pick the smallest scope at which the memo still pays. "Cache it forever" is not
  the default — it is the version with an invalidation bug you haven't written yet.**
- **Kept the UI out of the perf PR.** Surfacing "native .mpp is unavailable on this machine" is real
  value and the probe is now the hook for it — but it owes the DESIGN-SYSTEM Definition-of-Done
  (ADR-0195), and a perf diff is exactly where a UI change goes unreviewed. Named it in the ADR as
  deferred instead of quietly shipping it.

### 2026-07-24h — I measured the same thing three ways and got three answers; only the third was right (ADR-0292)
- Sizing the session cache tiers looked trivial and was not, because every tier stores `(sch, value)`
  where `sch` REFERENCES a Schedule already held in `st.schedules`.
  **Attempt 1** (a fresh visited-set per tier) double-counted that Schedule and reported `dash_cores`
  at 923 KiB/entry — I was one step from filing ADR-0281's "~1 KiB" estimate as a 900x defect.
  **Attempt 2** (one shared visited-set, tiers charged in sequence) fixed that but produced
  `cpms = 0.1 KiB/entry`, and I wrote a scratchpad conclusion that item 4 needed no action at all.
  **Attempt 3** — forced on me when the test I had just written FAILED at 641 KiB — charged each tier
  independently and found the truth. **LESSON: when a measurement's answer depends on the ORDER you
  measure in, you are measuring the wrong quantity. Ask "what does this cost if the others were
  empty?" and measure that.**
- **The test caught me, not the other way round.** I had already written the conclusion down. The
  only reason it did not ship is that I encoded the claim as an executable ceiling and ran it. A
  scratchpad note asserting "cpms is free" would have been believed by the next session.
  **LESSON: turn a measurement into an assertion immediately — a number in a doc is a rumour, a
  number in a test is a fact.**
- **The real bug was a cap that did not cap.** `analyses` was LRU-bounded; `cpms` was a plain dict
  holding the SAME heavy objects. While both were resident that was invisible — `cpms` genuinely
  shares. But after an analysis eviction the `cpms` entry kept the scoped Schedule + CPMResult alive
  by itself, so the bound everyone trusted was not bounding anything at 200 versions.
  **LESSON: a memory cap is only real if EVERY tier holding the object is capped. Check the whole
  retention graph, not the tier you happen to be looking at.**
- **Said no to two of the three tiers the backlog named.** `dash_cores` (2.8 KiB) and `dash_cards`
  (20.1 KiB) are under 5 MiB even at 200 versions; capping them would add exactly the
  "slightly-too-small LRU" ADR-0281 warned against. And I left `_ANALYSIS_CACHE_MAX` alone and
  flagged it (~348 MiB worst case) instead of quietly retuning it — that trade is the operator's
  hardware, not mine.

### 2026-07-24g — a cache fixed the expensive half and left the cheap half running N times (ADR-0291)
- ADR-0281 cached the dashboard's ENGINE work and I treated the dashboard as "done". It wasn't: with
  that cache fully warm, `/api/dashboard` still burned **117 ms at 30 versions** re-deriving the
  projection built *around* the cached figures — `scope()` per version, `non_summary()` three times
  per version, activity-makeup, the status-UID partition. **LESSON: after caching the expensive step,
  re-measure the warm path. The remaining cost is never zero, and "cheap × N versions × every
  refresh" is exactly the shape that hides from profiling done at N=1.**
- **LESSON: I wrote a guard that was a tautology, and only reading the existing pattern caught it.**
  My first `dashboard_card_store` did `if self.wipe_gen != self._wipe_gen_at_entry(sch)` where the
  helper returned `self.wipe_gen` — comparing a value to itself, so the guard could never fire. It
  would have passed every test I had written. The fix came from reading how `dashboard_core_for`
  actually does it (capture `gen` at ENTRY, compare at STORE) rather than inventing a shape. When
  adding a tier to an existing family, copy the family's proven guard; don't improvise one.
- **LESSON: prefer a memo whose cached value IS the finished artifact.** Caching the assembled card
  dict makes "payload byte-identical" true *by construction* rather than something to re-verify —
  there is no second code path that could drift. The equality pin then guards the cache key, not the
  arithmetic.
- **Named the residual instead of quietly absorbing it.** After the memo, the warm cost that remains
  is JSON-serialising the `status_mix_uids` arrays the payload ships — the dashboard's version of the
  trend-payload problem ADR-0288 solved. Recorded as its own item rather than scope-crept into this
  PR, so the next measurement starts from a known baseline.

### 2026-07-24f — verify a planning doc's PREMISE before you execute its plan (ADR-0289/0290)
- The operator committed six Claude-Design planning docs. Two of them turned out to rest on claims
  the tree contradicts. `CRISPNESS-PATCH.md` states `sf-themes.css` "was never committed" and builds
  its whole §2.1 recommendation on that — move the type ramp into `base.css` and rewrite
  DESIGN-SYSTEM to name it the token file. **`sf-themes.css` exists**: 4,576 bytes, 36 custom
  properties, linked in `_LAYOUT`. Executing that plan would have split the token layer and
  documented the wrong file as canonical. **LESSON: a planning doc is a hypothesis. Check its factual
  claims against the tree before you implement even one line — the same rule we already apply to
  audit findings applies to specs.**
- `RENAME-PLAN.md` asked which of five names to adopt; its own §0 recommended never. Checking the
  premise made the decision free: the brand is already POLARIS everywhere and "Schedule Forensics"
  appears **zero** times in any user-visible surface — so the "cheap alternative" the plan offered was
  already done. **LESSON: before choosing between options, verify which of them is already true.**
  The answer cost one grep and saved a ~350-file refactor.
- **LESSON: for a CONCURRENCY change, a source-assertion test is worthless — execute it.** The
  bounded-concurrency pre-read could have been "verified" by grepping for `Promise.all`. Instead the
  harness runs the real function under node against an oracle re-implementation of the OLD sequential
  algorithm, with seeded jittered latency so completion order never matches pick order by luck, and
  injected failures so the error path is exercised too. That is what actually proves `readable[j]`
  still pairs with `meta[j]`. Then I proved the test discriminates by setting the cap to 1 and
  watching both assertions fail.
- **LESSON: bound the parallelism, and say why in both directions.** Serial was slow; `Promise.all`
  over a whole FileList would hold every picked file's bytes in memory at once. The cap is the
  decision, so it is a single named constant with a test asserting it stays in a sane band — a future
  "optimisation" that sets it to 1 (silently serial) now fails the gate.

### 2026-07-24e — measure the payload before optimising it, and let the SERVER own the expensive half (ADR-0288)
- The backlog said "lazy status-UID payload trim (486 KB → ~40 KB @ 50 versions)". Before writing
  any code I measured: the `*_uids` arrays were **46.5%** of `/api/trend` and it grew **46,600 B per
  version**. The estimate's *direction* was right and its *magnitude* was roughly right, but only the
  measurement told me which three groups mattered (the two that PARTITION the schedule) and which to
  leave alone (the float bands, whose id sets are small and genuinely sparse). **LESSON: a backlog
  estimate tells you where to look, never what to change.**
- **LESSON: when data is only needed on an interaction, ship the QUESTION not the ANSWER.** The bars
  needed "which activities are in this segment?" — so the bar now carries the segment NAME and the
  server rebuilds the set on click, using the same predicates. Payload halves, and the drill result
  is provably identical because both paths run the same code.
- **LESSON: a whitelist beats a fallback when the two sides must agree.** `trend.js` could have
  lazily segmented ANY key whose `_uids` were missing — but then a typo or a future chart would make
  a bar silently inert (server returns empty). An explicit `LAZY_SEGMENTS` list, pinned equal to the
  server resolver by a test, makes drift a build failure instead of a dead click.
- **LESSON: when a test breaks because you changed the contract it pinned, rewrite it to the NEW
  contract — and take the chance to make it stronger.** Three pins in `test_categorical_bar_drill.py`
  asserted the old `*_uids` payload. The replacement for the drill-resolution one no longer checks
  "some rows came back" for the first 5 ids; it asserts the resolved row count EQUALS the bar's
  count. The change forced a better test than was there before.

### 2026-07-24d — "the numbers are wrong" was a DEFAULT, not a defect; and one hover should mean one tooltip (ADR-0286/0287)
- The operator reported for the second time in a day that the DCMA-14 ribbon disagreed with Acumen
  Fuse. Before touching the engine I re-hashed their uploads: the `.mpp` and the Acumen detail export
  were **md5-identical** to the morning's copies, and the freshly re-exported ribbon carried
  **identical numbers**. Their screenshot read "parity mode ☐ OFF", and every value on it reproduced
  the engine's DEFAULT output exactly. **LESSON: when a user says a number is wrong, first establish
  WHICH MODE produced it and whether the inputs actually changed — hashing the uploads took seconds
  and ruled out an entire engine investigation.** The fix was a one-line default, not a formula.
- **LESSON: a correct feature behind a default-off toggle reads as a broken product.** Parity mode was
  verified UID-exact and thoroughly documented, and the operator still hit the mismatch twice. When
  the tool's headline promise is "it reconciles with Acumen", the default has to answer that question;
  the alternative view stays one click away. Being right in an unticked checkbox is not being right.
- **LESSON: flip a PRESENTATION default, never the ENGINE default.** `SessionState.dcma_acumen_parity`
  went True while `compute_dcma14`/`audit_schedule`/`recommend` kept `acumen_parity=False`. Every
  golden passes the flag explicitly, so not one parity test moved. The blast radius was six tests that
  had been *inheriting* the session default — and the right fix there was to make each one state its
  mode explicitly, which is better hygiene than it had before.
- **LESSON: implement a hover delay as a `transition-delay`, not a `setTimeout`.** The requirement was
  "only show if the cursor rests for 1.5s". A CSS transition-delay gives that for free and is
  inherently cancellable — leave early and the transition never completes, so nothing paints and there
  is no timer to clean up. This forced `.dcma-tip` off `display:none` (which cannot be transitioned)
  onto opacity/visibility. Only the JS-positioned tip needed a real timer, and that one does need an
  explicit `clearTimeout` on mouseleave.
- **LESSON: fix a duplicated-affordance bug at the layer that OWNS the duplication.** There were ~104
  server-rendered `title=` attributes; editing each call site would have been a huge diff that the
  next `title` would silently re-break. One runtime normaliser in `tooltips.js` (plus a
  MutationObserver for client-rendered charts) fixes every current and future occurrence, and the
  test pins the invariant rather than the call sites.

### 2026-07-24c — the feared golden re-pin didn't exist; and a mode flag must reach EVERY derived surface (ADR-0285)
- ADR-0282 predicted that making findings follow the parity audit would force "fresh parity-variant
  goldens **and** re-pinned `ai.citations` goldens" — the main reason it looked expensive. Before
  changing anything I had the test/golden surface mapped and then verified it myself: there are **no
  stored goldens** for findings/narrative/briefing/risk-matrix (they're all inline, default-mode
  assertions), and every `ai.citations` test is built from literal `CitedStatement` fixtures, so it is
  mode-independent. The real breaking surface was **two tests** that deliberately pinned the old
  behaviour. **LESSON: an ADR's cost estimate is a hypothesis written before the work — re-measure it
  against the tree before you either accept the cost or shy away from the change.** The change landed
  in one sitting instead of the multi-session golden re-pin it was billed as.
- **LESSON: "make X follow the mode" means finding every surface DERIVED from X, not just the obvious
  call.** The first pass wired `_compute_analysis` + the two `/risks` sites and looked complete. A
  grep for the remaining call sites found `build_briefing()` and `build_narrative()` each calling
  `recommend()` internally, plus `build_briefing` computing its verdict from its OWN default audit —
  so the `/briefing` page would have shown a parity-aware HEADER above a default-audit BODY. Chasing
  the flag to the leaves is the difference between "every surface agrees" and a new, subtler
  disagreement than the one being fixed.
- **A behaviour fix that also removes work:** deleting the ADR-0281 pin let parity mode reuse the one
  audit it already computes, so the extra pass disappeared (2×/1×/1× → 1×/1×/1×). Worth noting because
  the usual assumption is that correctness costs speed; here the *inconsistency* was the thing costing
  speed.
- **Process that paid off:** a full-suite checkpoint BEFORE the version bump / installer regen isolated
  the only failure (wheel lockstep, caused by my own later edit) from any real regression — and
  confirmed no golden moved.

### 2026-07-24b — a population narrowing must reach the CHROME, not just the analysis (ADR-0284, Fix E)
- ADR-0258 narrowed every *analysis* population to the active project via `ordered()` /
  `ordered_versions()`, but two page-chrome helpers (`_render_target_control`, `_endpoint_banner`) kept
  iterating `state.schedules.values()`. The dropdown keys milestones by `unique_id` and keeps the first
  label, so a UID shared across projects rendered a **foreign project's name** — a real identity leak
  hiding in the nav bar, not the engine. **LESSON: when you introduce a scoping helper, grep for every
  remaining raw iteration of the unscoped collection (`schedules.values()`) — the ones left behind are
  usually in rendering/summary code that "looks read-only" and gets skipped in the analysis-focused
  review.** The fix was a one-line swap to `ordered_versions()` in each, but finding the second site
  mattered as much as the first.
- **LESSON: a committed `xfail(strict=True)` is the cleanest hand-off for a known bug.** ADR-0281
  parked this leak as a strict-xfail characterization test. Picking it up a session later was
  friction-free: the test already encoded the exact expected behavior (Beta active ⇒ no Alpha label,
  banner counts Beta's 2 not 4), so "fix it" meant "make this pass and delete the marker" — no
  re-deriving what "correct" was. Strict-xfail also guarantees the marker can't rot: the moment the fix
  lands, the suite fails loudly until the marker is removed.
- **Confirmed before trusting it:** `ordered_versions()` takes the session lock; I checked `_lock` is a
  reentrant `RLock` before calling it from the render path, so a caller already holding the lock can't
  deadlock. Verify the lock discipline, don't assume it.

### 2026-07-24 — "why don't the numbers match Acumen?" was mostly a toggle; the real bug was one unscoped check (ADR-0283)
- The operator sent a screenshot of our DCMA ribbon next to Acumen Fuse's and asked why they differ.
  The instinct is to hunt the engine. The disciplined move paid off instead: I MPXJ-converted the exact
  `.mpp`, ran `compute_dcma14` in both modes, and the **default-mode** output reproduced the screenshot
  **byte-for-byte** — so the headline "discrepancy" was simply that **Acumen-parity mode was OFF**.
  Parity mode already matched Acumen's ribbon on 12/14 checks. **LESSON: before fixing a parity gap,
  first confirm which mode produced the number** — a mode toggle explains a whole table of "differences"
  that no code change should chase.
- **LESSON: the ribbon and the detail of the SAME external tool can disagree — pick the surface your
  data model represents.** Acumen's ribbon counts SS/FF and Lags by *link* (90, 8); its detail lists
  *distinct activities* (70, 5). Our count field matched the ribbon on SS/FF and the detail on Lags —
  because DCMA-04 doesn't dedupe successors and DCMA-02/03 do. Both "match Acumen," just different
  Acumen surfaces. For a citation tool the activity (detail) count is the one that has to be right; the
  ribbon's field/link tallies are a documented units divergence, not a bug to chase.
- **The one real residual** was DCMA-09 Invalid Dates (parity 182 vs Acumen detail 173). Set-diff by
  activity name: we caught all 173 + 9 extra, every extra with **no baseline duration**. The `.aft`
  proved it — `9. Invalid Forecast/Actual Dates` carry the SAME `PrimaryFilter Baseline Duration > 0`
  as every other work check, which ADR-0280 had applied everywhere EXCEPT DCMA-09 (explicitly, to avoid
  unverified regressions). **LESSON: a deliberately-deferred "leave it for now" is a debt with a name —
  when the ground truth finally arrives (a new reference file), pay it.** The fix reuses the existing
  `ap_tasks` population; default stays byte-identical; parity goes UID-exact (0 FP / 0 miss).
- **LESSON: one combined loop can faithfully reproduce two separately-filtered external metrics IF each
  predicate self-excludes the wrong population.** I nearly split DCMA-09 into forecast/actual halves to
  mirror Acumen's two metrics (IncludeComplete=0 / IncludePlanned=0). Unnecessary: a complete task
  carries actuals so it never trips a "no-actual" forecast term; a planned task has no actuals so it
  never trips an "actual-in-future" term. Only `Baseline Duration > 0` changes any count. Verified, not
  assumed — the merged loop gives exactly 173.

### 2026-07-23b — validate an external audit against HEAD, not against the report (ADR-0281/0282)
- Implemented four performance fixes from a ChatGPT "5.6 Sol" audit. The audit was **directionally
  right on all three P0/P1 mechanisms** (dashboard full-analysis + LRU thrash, no single-flight,
  duplicate dependency computes) — but its *specifics* had rotted: it referenced the retired
  `dcma_exclude_milestones` (ADR-0280 replaced it with `dcma_acumen_parity`/`A=1`/`acumen_parity`),
  claimed an importer `strptime` hotspot that doesn't exist (we already use `datetime.fromisoformat`),
  and cited a **63-hex-character "SHA-256"** as its byte-for-byte proof (not a valid length).
- **LESSON: re-ground every finding against current HEAD and re-prove it before adopting it.** The
  validation session that produced our implementation prompt did exactly this — it rebuilt every
  finding as a characterization test, ran them against the untouched tree, and prototyped the fixes in
  a disposable clone — so by the time I implemented, each fix was a known-good against `f551b01`. An
  audit is a set of *hypotheses*; treat its API names, its hotspots, and its "proofs" as claims to
  verify, not facts to act on. (Our own sandbox SHA-256 was a valid 64-char hash and byte-equal — the
  report's conclusion was right even though its cited hash was impossible; right conclusion, unusable
  evidence.)
- **LESSON: op-count characterization tests belong in the tree before the fix.** Committing them first
  (failing) proved they were genuine — a reader can check out that commit and watch them fail — and
  they doubled as the acceptance contract (byte-identical payload golden, 1×/1× dep counts,
  single-flight). This is the repo's "turn every miss into a test" habit applied to *performance*.
- **LESSON: a second knob changes the op-count truth table — re-run the audit with it set.** The
  parity-mode findings inconsistency (displayed audit is parity, findings derive from the default
  audit) was invisible until the dependency-count check re-ran with `A=1`. Had I only measured the
  default mode I'd have "fixed" the dep counts and silently frozen a latent product bug. Filed it as
  **ADR-0282** (open question for the operator) rather than quietly re-sourcing findings inside a
  performance PR — a behaviour change rides its own PR with its own parity goldens (Law 2 / ADR-0240).

### 2026-07-23 — the AUTHORITATIVE SOURCE dissolved three sessions of proxies in one read (ADR-0280)
- Over three sessions I set-differenced our offenders against Acumen's flagged-task lists and shipped:
  a milestone-exclusion scope (0277), a correction to it (0278), and a stored-float CPLI (0279). Each
  was empirically verified and each was *partly a proxy*. Then the operator handed me the **`.aft`
  metric library** — Acumen's formulas AND population filters verbatim — and in one reading every
  proxy collapsed into a single true rule: **`Baseline Duration > 0`, truncated to whole days**, with
  milestones INCLUDED. The milestones I'd been excluding just happen to have baseline duration 0.
- **LESSON: get the spec before you reverse-engineer the behavior.** Set-differencing against outputs
  is powerful but it finds *a* rule that fits the sample, not necessarily *the* rule. I had the `.aft`
  reference concept in CLAUDE.md the whole time ("metric formulas come from the Bible") but was
  matching against exported *counts/detail* instead of reading the library's `<PrimaryFilter>`. When an
  authoritative definition exists, spend the hour to parse it FIRST; it is worth more than ten
  set-diffs. (The committed `.aft` was even the older 20260423 — the operator's newer 20260708 had the
  current formulas.)
- **A wrong root cause I had written down as fact:** ADR-0278 claimed the ~24-task gap was an Acumen
  `.afw` workspace `Excluded`/Level-of-Effort exclusion (I'd even found those strings in the binary and
  reasoned they weren't reproducible from the schedule). The `.aft` showed the real discriminator —
  `Baseline Duration > 0` — was in the schedule all along. Finding a *plausible* mechanism in a side
  artifact (the `.afw`) is not proof; I stopped digging one layer too early and enshrined a guess.
  RETRACT loudly when the authoritative source contradicts a prior ADR.
- **What went right:** default-off/configurable at every step meant three proxy iterations shipped with
  ZERO risk to the golden gate or existing behavior — each was opt-in, byte-identical by default. So
  the proxies were never *wrong in production*, only incomplete, and collapsing them into one correct
  "Acumen parity mode" was a clean supersede, not a firefight. Configurability bought the freedom to be
  iteratively-wrong safely.
- **Two views, not one truth:** the final design keeps BOTH the pure-logic/forensic scoring and the
  Acumen-faithful scoring as first-class modes with an explicit when-to-use, because they answer
  different questions (independent recomputation vs "what would Acumen report"). Resisting the urge to
  pick a single "correct" default on a testimony tool is itself the lesson.

### 2026-07-21 (cont. 4) — CPLI parity: a two-part fix whose halves are worthless apart (ADR-0279)
- Root-caused why our CPLI (1.00) ≠ Acumen (0.97 / 0.59). Two causes, and the trap was that fixing
  ONE makes the answer WORSE: (1) we use recomputed CPM float (min ~0) where Acumen uses stored Total
  Slack; (2) our pure-logic CPM collapses File 2's finish to ~2025 (78-day remaining length) where the
  stored schedule finishes ~2028 (~1053 d). Swap in the stored float but keep the recomputed length
  and File 2's CPLI is **−4.55** — a nonsense number that would look like a new bug. LESSON: when a
  metric has multiple divergent inputs, verify the fix with ALL of them swapped together on EVERY
  sample; a partial swap can score worse than the original and mislead you into reverting the right
  idea. File 1 (where recomputed ≈ stored finish) would have "passed" a one-input fix and hidden it.
- **The consistency tell:** `effective_total_float` (stored-preferring) was ALREADY the default for
  DCMA-06/07 — CPLI was the one float-based check still on raw recomputed float. Noticing that
  inconsistency is what pointed at the fix. When one metric disagrees with a tool the others match,
  ask what input the odd one out is reading differently — the answer is usually "it never adopted the
  convention the rest of the engine already uses."
- **Ground truth that contradicts itself is itself a finding.** Acumen's own exports disagree on Logic
  for File 1 (Ribbon-Analysis says 0; the DCMA-14 detail workbook says ribbon 8 / detail 5). When the
  reference tool isn't internally consistent, that metric is not a parity target you can chase to an
  exact number — flag it as needing the operator's Acumen settings, don't invent a rule to fit one
  of the conflicting exports.

### 2026-07-21 (cont. 3) — the fix I shipped an hour earlier was PARTLY WRONG, and richer ground truth caught it (ADR-0278 corrects 0277)
- Right after ADR-0277 merged (milestone-exclusion for the DCMA "work" checks {01,04,05,06,07}), the
  operator committed the **ground-truth workbooks** — Acumen's ACTUAL per-check flagged-task detail
  rows (not just counts, not just the ribbon). A **UID-level** re-diff overturned part of my fix:
  excluding milestones is UID-EXACT for Hard (05) and Negative Float (07), but **HARMFUL for High
  Float (06)** — Acumen's 814 detail *includes* 7 zero-duration milestones with genuinely high stored
  float, so excluding them = 7 false negatives (under-report, the wrong direction for testimony).
- **The root LESSON: a count match can be a coincidental proxy.** In the prior session I saw
  "exclude milestones ⇒ 41→35, matches Acumen's 35" and generalised "work checks omit milestones" to
  all five. But 41→35 matched *by count*; I hadn't confirmed the 6 dropped were the *only* difference
  AND that the same rule held on the OTHER checks' actual rows. On High Float the milestone count (60
  of 84 FP) looked like the story but the real driver was a **non-milestone** population Acumen
  excludes workspace-side. Milestone-ness was correlated, not causal. VERIFY THE RULE ON EACH CHECK'S
  ENTITY LIST, not one check's count — a proxy that fits sample A can be actively wrong on sample B.
- **What the richer data resolved that I'd left "unexplained":** the `.afw` (gzip → .NET
  BinaryFormatter) exposes a per-activity **`Excluded`** field + a **`FilterActivityTypeLevelOfEffort`**
  filter. So the ~24-task class Acumen omits from every check is an **Acumen workspace-side exclusion /
  LOE classification**, not derivable from the `.mpp` — our engine is CORRECT to flag them. Confirms
  the (cont. 2) instinct to STOP deriving and label it tool-state, now with positive evidence.
- **Meta-lesson on "verified":** I described the milestone fix as "verified, parity-safe" in the
  handoff and PR. It was verified against *counts and the ribbon*; it was not verified against
  Acumen's per-check detail rows (which I didn't have until the operator committed them). "Verified"
  must name the oracle. When better ground truth arrives, re-run — and be willing to correct a
  just-merged decision the same day. Default-off saved us: nothing live was wrong, only the opt-in.

### 2026-07-21 (cont. 2) — root-cause an external-tool parity gap by SET-DIFF against its own output, and distrust the first clean hypothesis
- Acumen-vs-our-DCMA parity investigation on a real 2,100-activity dataset. The single most valuable
  move: the operator's Acumen export contained the **actual flagged task-ID lists** per check, so
  instead of theorising about formulas I **set-differenced our offender UIDs against Acumen's**, then
  characterised the differing tasks. Every conclusion became "these specific tasks, this shared
  attribute," not "maybe it's X." LESSON: when matching an external tool, diff the *entities* it
  flagged, not just the counts — the shared attribute of the disagreement set IS the root cause.
- **My first "clean fix" was wrong, and only exact-count verification caught it.** I was confident
  Resources over-counted because our importer drops MS Project's `-65535` unassigned-work placeholder
  — the 24 over-flagged tasks all had it. But I hadn't checked the tasks Acumen *does* flag: they have
  the **identical** `-65535` assignment. The discriminator didn't exist. Had I implemented on the
  first hypothesis (it looked airtight), I'd have shipped a wrong fix that also touched P2/P5. LESSON
  (ADR-0240, verbatim): a mistaken fix is worse than the drift — verify a hypothesis against the
  *counter*-population (what the tool does NOT flag), not just the population that fits your story.
- **Distinguish "reproducible from the file" from "config in the tool."** After ruling out resource,
  calendar, type, WBS, work/cost, and create-date, ~24 tasks Acumen omits remained structurally
  identical in the `.mpp`. That exclusion isn't *in the schedule* — it's tool/workspace state. Knowing
  when to STOP deriving from the data and ask the operator (vs. inventing a rule that happens to fit)
  is itself the discipline. Shipped only the milestone finding, which was exact and parity-safe;
  documented the rest honestly rather than forcing a fit.
- **Default-off is how you add an Acumen-matching behavior without breaking validated parity.** The
  milestone scope reverses a prior P2/P5-matching choice, so it ships as an opt-in flag whose default
  is byte-identical to before (and isn't in the cache-key shape unless enabled). "Configurable,
  default-preserves-goldens" let both truths coexist — Acumen's population and our validated parity.

### 2026-07-21 (cont.) — not every legend swatch is a togglable series; and fit the mechanism to the chart
- Legend phase 3b (margin_dashboard.js). The burn-down legend has seven swatches, but one — "Below
  requirement" — is **not a series**: the margin bars are drawn green above / red below the NASA
  requirement, and that swatch explains the *recoloring*. Toggling it ("hide the red months, keep the
  green") is meaningless; it is one series with a per-month threshold color. The honest model is a
  `static:true` legend entry that renders as a plain color KEY (no toggle), while the real series
  (including the conditional-color margin bars, tagged with a **single** key so both colors hide
  together) stay togglable. LESSON: before wiring a toggle to every legend row, ask of each "is this a
  separable series, a threshold *state* of another series, or a scale key?" — only the first should
  toggle. Forcing toggles onto states/keys produces incoherent filters.
- **Fit the mechanism to the chart's actual behavior — don't cargo-cult.** performance/cei needed the
  `data-series-scope` host marker because their svg is rebuilt every animation frame. margin renders
  **once** (no stepper), so its svg scope is already stable and the marker would be pure ceremony —
  omitted, and documented why. Same feature, different mechanism, decided by whether the chart
  re-renders. Reflexively stamping the marker everywhere would add noise and imply an animation that
  isn't there.
- **The generic module kept paying off:** a static entry simply carries no toggle attribute, so
  `SFLegend` ignores it and all/none skips it — zero module change for a genuinely new legend *shape*.
  Verified the shape (conditional-color hides together, static is inert, all/none skips it) against the
  REAL module in a node harness before shipping — the same reproduce-then-build discipline, one more time.

### 2026-07-21 — an abstraction proven on ONE structural shape can silently fail on another
- Legend phase 3 (performance.js + cei.js). The phase-1 `SFLegend` module was verified on trend.js,
  where the legend sits OUTSIDE the redrawn svg, so `scopeFor`'s "smallest ancestor containing the
  series" lands on the stable `.chart` wrap. performance.js / cei.js draw the legend **inside** the
  svg — and `frame()` / `render()` replace that whole svg every animation frame. So the exact same
  `scopeFor` now resolves to the **transient svg**, the hidden set (and its MutationObserver) die on
  the next step, and the toggle silently reverts on Play. The module "just worked" in phase 2 (bars
  are also outside-legend), which lulled me — but a different **structural shape** broke the invariant.
  LESSON: when a generic mechanism meets a new adopter, re-verify the *structural assumption* it
  depends on (here: "the scope element survives a redraw"), don't assume prior success transfers.
- **Prototype-verify caught it before a single line of the fix.** I ran the REAL module in a scratch
  harness that models host>svg(transient)>legend, clicked a toggle, simulated an svg-replacing redraw,
  and watched the series reappear — reproducing the bug against trusted code first, then confirming the
  `data-series-scope` stable-host marker flips it green (and that trend.js's fallback is untouched).
  Same discipline as the engine work: reproduce against the real thing, then build.
- **Not every legend is a set of separable series — recognize the ones that shouldn't toggle.** Of the
  six "phase-3" charts, only performance + cei are clean adoptions. margin_dashboard mixes true series
  (contingency, requirement line) with per-month conditional **color-states** (the same margin bar is
  green or red) and marker glyphs (corrective carets, guideline band) — a mechanical toggle would be
  incoherent. dashboard's legend lives inside an `<a>` card (a toggle needs `preventDefault` or it
  follows the link) and one card scope spans two mini-charts. sra_grid (tint-scale heatmap key) and
  path_evolution (descriptive legend) have **no series to toggle** at all. LESSON: "add toggles to all
  charts" is not uniform work — classify each legend (separable series? conditional state? scale key?)
  and defer/skip the ones a toggle would misrepresent, rather than forcing the convention everywhere.
- **Don't launch the authoritative full-gate run mid-edit — it reads a half-updated tree and reports
  phantom failures.** Twice today a background `pytest` I kicked off "to run while I prep the rest"
  came back RED for something already fixed by the time it finished: once the installer lockstep test
  (I'd changed JS but not yet regenerated the wheel), once the state-doc version-pin test (pyproject
  was bumped to 1.0.85 but HANDOFF still read 1.0.84 because the run started before I rotated it). Both
  were stale-read timing artifacts — the *committed* tree was green (each re-verified in isolation).
  LESSON: sequence the release ceremony so the ONE authoritative full run starts only AFTER every
  artifact is regenerated and every state doc is rotated; a run started earlier is a progress check at
  best, a false alarm at worst. Always re-verify such a failure against the current tree before
  treating it as real — it usually points at your own mid-flight edit, not a bug.

### 2026-07-19 (cont. 7) — a good abstraction makes phase 2 nearly free; and check for what already exists
- Phase 2 of the interactive-legend rollout (trend.js stacked + grouped bars) needed **zero** change
  to the SFLegend module — just `data-series` on the bar rects + an opt-in flag on the legend call.
  The convention-based module (phase 1) paid off immediately: each new chart is a ~4-line adoption.
- **Look before you build:** `curves.js` already had a hand-rolled interactive legend (show/hide +
  Show-all/Hide-all). Had I not read it, I'd have "added" a feature it already has. LESSON for the
  remaining rollout: grep each target for an existing toggle before adopting SFLegend — some charts
  are already done, and duplicating would regress (two competing handlers).
- **Honest degradation beats hidden cleverness:** hiding a STACKED segment leaves its gap rather than
  silently re-stacking. Re-stacking would misrepresent the bar's composition; the gap plainly says
  "this segment is hidden." A forensic tool should prefer the visibly-honest behavior.

### 2026-07-19 (cont. 6) — a good abstraction turns an "18-file" ask into a module + one adopter
- The operator wanted interactive legends "on ALL charts, all pages." The naive read is an 18-file
  edit (no shared legend helper exists). The better read: build ONE generic, opt-in module
  (`SFLegend`) keyed by data-attributes, wire the FIRST chart (the one screenshotted), and let the
  rest adopt the convention in phased PRs — delivering the capability now without a big-bang.
- **The non-obvious hard part was animation, not the click.** trend/curves/margin steppers rebuild
  their series SVG every frame, so a "hide this element" toggle is dropped on the next redraw. A lazy
  per-scope MutationObserver that re-applies the hidden set on childList changes (and disconnects
  when nothing is hidden) solves it generically — and watching childList only means apply()'s own
  style writes can't retrigger it (no loop). LESSON: when adding interactivity to a chart, ask "does
  this chart re-render?" first; if yes, the state must live outside the redrawn DOM and re-apply.
- **Honest-N still applies to a view filter.** Hiding a series is display:none on the SVG only — the
  data-table and Excel export are untouched, so a "hidden" series is a view choice, not a dropped
  number (Law 2). Worth stating explicitly so a future reader doesn't mistake it for data suppression.
- **Match the repo's test idiom.** The repo executes vendored JS via node .mjs harnesses (theme.js,
  sra_derive), not Playwright. A faithful DOM-stub harness that drives the real module + asserts the
  redraw-persistence is the consistent, cheap verification — no new browser-test dependency introduced.

### 2026-07-19 (cont. 5) — a concurrent tree-mutating agent corrupted a commit; and audit-before-ship pays
- **The costly one:** while a commit was in flight, a background audit-workflow agent ran
  `git checkout origin/main -- sra.py` in the same working tree, so the commit captured a class-less
  engine file → CI mypy failed on the just-opened PR. LESSON: never run agents that can mutate the
  working tree concurrently with a `git add`/`commit`; commit (or use an isolated worktree) BEFORE
  launching any audit fan-out. The re-run audit was made **strictly read-only** (agents forbidden any
  write/git-mutation) and behaved.
- **Measure the tool's own exit, not a pipe's:** the gate had `bandit … | tail; echo $?` — reporting
  tail's exit (0), not bandit's. Real bandit findings (bare asserts, a B608 false positive) sat hidden
  until a clean rebuild surfaced them. Use `${PIPESTATUS[0]}` / run the checker unpiped.
- **Audit-before-ship earns its keep:** the read-only Ultracode audit of the *merged* #417 found a
  real Law-2 defect (M1: a summary/inactive monitor crashed the SSI run or silently reported the wrong
  plan mix) that 2 reviewers + a lead repro confirmed — caught only because the audit probed the
  non-scheduled-task edge the tests didn't. Adversarial verify (default-refuted) kept the noise out.
- **Fix bugs where the operator sees them, not just where they're reported:** the "hit stop, kept
  playing" bug lived in the master-vs-per-chart timer coupling, not the enlarge code the report named.
  Reading the screenshot carefully (chart button said "▶ Play" yet it animated ⇒ the *master* drove
  it) pinned the true cause; `event.isTrusted` cleanly separates the master's programmatic
  `.click()` from a real user click, so the fix is one shared coordinator, not per-chart edits.
- **Know when a feature is a phase, not a commit:** "interactive legends on ALL charts" meets ~18
  hand-rolled legends with no shared helper. The right answer is a reusable module + a phased,
  chart-by-chart rollout (DESIGN-SYSTEM: never big-bang) — ship the verified bug fixes now, scope the
  feature honestly, rather than half-do a cross-cutting change.

### 2026-07-19 (cont. 5) — an adversarial-audit WORKFLOW corrupted my working tree mid-commit; and a piped `$?` hid a real bandit failure
- **The incident.** After the local gate passed on #9 (v1.0.81) I launched a background multi-agent
  **audit workflow** over the *uncommitted* diff, then committed + pushed. CI failed at **mypy** with
  8 `has no attribute` errors — the committed `sra.py` was the **class-less baseline**, missing every
  line of the conditional-branching code, even though app.py/tests/JS/docs committed correctly. Root
  cause: a workflow review agent (byte-freeze dimension) ran `git checkout origin/main -- sra.py` to
  diff the baseline and never restored it; that landed in the window before my `git add -A`, so the
  commit captured the reverted file. Worse, when I first looked I **misread** the working-tree diff
  (the classes shown as `+` because HEAD lacked them) as a corruption and `git checkout`-reverted the
  *correct* working copy — then a still-running agent re-added it — a moving target until I stopped the
  workflow with its **task id** (not the run id) and hard-reset `sra.py` to the pinned `origin/main`
  blob, re-applying every edit deterministically.
- **Lessons (generalizable, high value):**
  1. **Never run a workflow whose agents can touch the working tree while you have uncommitted work
     you intend to commit.** Audit/review agents must be *read-only* — or run with `isolation:
     "worktree"` so they operate on a throwaway copy. A concurrent `git checkout`/edit from an agent
     is indistinguishable from your own change and will be captured by `git add -A`.
  2. **Commit BEFORE launching a background audit**, not after. Review the committed SHA; push fixes
     as follow-ups. (The draft-PR + Codex-review loop already provides the adversarial pass safely.)
  3. **When git state looks impossible, establish ground truth before acting** — `git show HEAD:file`,
     `md5sum` vs `origin/main`, `git status` — don't `git checkout` on a hunch. My revert destroyed the
     one correct copy.
  4. **`cmd | tail; echo $?` reports the tail's exit, not cmd's.** My "bandit exit: 0" was `tail`'s 0
     the whole time — bandit had been failing on two bare `assert`s (B101) since the first gate run,
     and would have failed CI's bandit step too (CI just never reached it, dying at mypy first). For a
     pass/fail gate, capture the tool's OWN exit: `cmd; echo $?` or `set -o pipefail`.
- **Two real code fixes surfaced by rebuilding clean:** (a) replaced the two bare `assert`s with
  explicit `raise ... # pragma: no cover` (the src convention is **zero** bare asserts — they vanish
  under `python -O`, and bandit B101-flags them); (b) an HTML `<select>` element plus the tooltip
  words "offset **from** project start" tripped bandit's **B608** `select…from` SQL heuristic — reworded
  to "offset into the project" (no `# nosec` needed). Both were latent in the original build; the
  forced clean-rebuild caught them.

### 2026-07-19 (cont. 4) — a shadowed loop variable silently corrupted a sampler arg; the new tests caught it
- Building Hulett #9 conditional branching (ADR-0274), the per-iteration switch did
  `plan = cond.plan_b if trips else cond.plan_a`. That **shadowed** the outer `plan` — the Latin
  Hypercube plan passed to `_iteration_duration_overrides(..., plan=plan)` at the top of the *next*
  iteration. Iteration 0 ran fine; iteration 1 handed a `BranchPlan` to the LHS sampler →
  `AttributeError: 'BranchPlan' object has no attribute 'columns'`. Fix: rename to `chosen_plan`.
- **Why it was caught instantly:** the 11 new engine tests (written before wiring the web) failed on
  the very first non-frozen run. A 2-second signal, not a field bug. Reinforces the standing habit:
  write the pins first, run them the moment the mechanism exists.
- **Generalizable lesson:** in a long function that already threads a variable named for a domain
  noun (`plan` = the LHS plan), never reuse that name for a loop-local of a *different* type. mypy
  did **not** catch it (both are objects passed positionally through an `Any`-ish boundary), and ruff
  doesn't flag same-name rebind. Only an executable test did. Prefer distinct, specific local names
  (`chosen_plan`, `plan_arm`) over the tempting short one.
- **Also reaffirmed:** mirroring an existing feature's *entire* surface pays off. #9 touched the
  exact same file set as #8 (`sra.py`, `app.py`, `sra_ssi.js`, the two test files, one ADR, the
  state docs) — grepping #8's wiring points (`sra_branch_seq`, `_schedule_branches`, the 4
  `compute_sra_ssi` call sites, save/load, export tables, DOCX) gave a complete checklist so nothing
  was missed (e.g. the dense-id Save/Load guard from #8's Codex P1 was carried over pre-emptively).
- **Prototype-first, again:** `scratchpad/cond_branch_verify.py` proved the load-bearing
  *monitor-finish invariance* (a downstream branch can't move its upstream monitor's finish, so the
  finish-metric condition reads cleanly from one probe solve) **before** any engine code — so the
  probe-solve design was known-correct, not hoped-correct.

### 2026-07-19 (cont. 3) — an automated reviewer caught three real edge cases my own tests missed
- **Context:** right after probabilistic branching (#415) merged, a **Codex bot review** posted three
  findings on the exact feature. I verified each against the code (not blindly applying — external
  review is a *claim*, same discipline as an audit) and all three were **real**:
  - **Save/Load id collision:** the restore set the id counter to the loaded *count*, not the highest
    suffix; a gapped id set (only "B3" survives) could later recreate "B3", and since the fragnet map
    is keyed by id, one branch would overwrite another's tie. My own round-trip test used dense ids,
    so it never exercised the gap.
  - **Two branches on the same tie:** the first consumed the FS tie, the second silently went inert
    (order-dependent). My tests only ever put one branch per tie.
  - **Exports didn't disclose branches:** the export path *did* pass `branches=` (so the numbers
    shifted), but the XLSX/DOCX tables listed only the risk register — a self-describing-report gap I
    simply didn't think to test, because the on-screen table was right.
- **Lesson (generalizes → Part V):** my test suite proved the feature's *happy paths and core
  invariants* well, but missed **cross-feature seams** — Save/Load × id generation, multiplicity on a
  shared resource, and *every output surface* (screen vs. export) of a new modeled input. When adding
  a modeled input that shifts results, enumerate: does it round-trip through Save/Load with adversarial
  ids? what happens with two of them on the same target? and is it disclosed on **every** export, not
  just the screen? An independent reviewer (human or bot) is cheap insurance for exactly the seams the
  author's mental model glosses over — treat its findings as leads to verify, and fold the confirmed
  ones back as tests (I added four).
- **Process note:** the PR merged before the review landed, so these became follow-up fixes on a new
  branch rather than pre-merge edits. Not wrong (draft-PR review + fast follow-up works), but a beat
  more patience before merging a large new feature would have folded them into the original PR.

### 2026-07-19 (cont. 2) — prototype-verify a NEW mechanism against the trusted solver before the big build
- **Context:** probabilistic branching (Hulett #8, ADR-0273) — the first SRA feature that changes
  network *topology* per iteration (inserting a rework fragnet), not just activity durations. The
  natural fear was a large, architecturally-significant build (per-iteration schedule rebuilds, new
  spec types, merge-bias correctness).
- **What worked:** before writing a line of feature code, a ~60-line scratchpad script drove the
  **real `compute_cpm`** on a hand-built base + augmented schedule and proved the load-bearing
  claim: a fragnet inserted as `pred --FS0--> F --FS(lag)--> before` with `F` at duration 0 is
  **byte-identical** to the base (calendars included), firing shifts the finish exactly when `F`
  drives, an off-path fire that doesn't overtake leaves the finish unchanged (merge bias), and a
  synthetic high uid doesn't perturb base timings. That single verification collapsed the design to
  its elegant form: **one** augmented schedule built up front, `F`'s duration toggled 0/sampled via
  the existing `duration_overrides` hook — no per-iteration rebuild, the trusted solver stays the
  sole source of every number, and the freeze is automatic (no branch → no augmentation).
- **Lesson (generalizes → Part III / Part VI):** when a feature introduces a genuinely NEW
  mechanism (not just a new number), spend the cheap prototype first — drive the *real* engine on a
  tiny fixture and assert the invariant you're about to depend on. It's the difference between
  discovering "0-duration FS chains are exact passthroughs" in 5 minutes vs. debugging a subtle
  calendar mismatch after building the whole feature on a wrong assumption. The prototype also
  becomes the ADR's verification pointer and the shape of the engine tests.
- **Process note:** the build was large and architecturally significant, so I tried to checkpoint
  scope with the operator (AskUserQuestion + a recommendation). The tool aborted and the operator
  was away; with the standing "do all you can without files" mandate and the draft-PR review as the
  scope safety net, I proceeded with the recommended MVP rather than stall. Reasonable call, but the
  reminder stands: for a big speculative build, a cheap prototype + a draft PR the operator can
  redirect beats either stalling or over-building on a guess.

### 2026-07-19 (cont.) — verify-everything caught a false premise in our OWN handoff
- **Context:** implementing the risk-critical Gantt tint (Hulett #12, ADR-0272). The prior session's
  handoff — which *we* wrote — scoped it as a "pure UI feature: tint the SSI grid by criticality
  index from the last MC run," on the belief that `SSIResult` already carried a per-activity
  Criticality Index.
- **The catch:** a read-only recon agent, then a first-hand code read, proved it did **not**.
  `compute_sra_ssi` tallies `critical_counts` every iteration and then **discards** it —
  `_build_ssi_result` never received it and `SSIResult` had no CI field. CI only ever lived on the
  **legacy** `compute_sra`/`SRAResult.activities` path (a *different* simulation, exposed at
  `/api/sra`, top-20-truncated). Grepping `criticality` matched BOTH paths; the earlier session had
  conflated them.
- **Why it mattered:** had we trusted the handoff, we'd have wired the tint to the wrong (legacy,
  truncated) data source or invented a web-side re-computation (duplicating engine logic, breaking
  Law 2's single source of truth). Instead the correct fix was a *minimal additive* engine change:
  stop discarding the already-computed value (`SSIResult.criticality`, appended last, inert to the
  finish-cdf + ssi==jcl pins). No new math.
- **Lesson (generalizes → Part V / Part VI):** a handoff or ADR is a **claim, not a fact** — even
  one we authored. "READ EVERYTHING, ASSUME NOTHING, VERIFY EVERYTHING" applies to our own prior
  notes as hard as to an external audit. A single grep that matches two code paths is a classic way
  a false premise survives into the next session; disambiguate which path owns the value before
  building on it. The recon-agent-then-lead-reverify pattern paid for itself here in one catch.
- **Also:** the strict CSP (`script-src 'self'`, no `unsafe-eval`) blocks Playwright's
  `wait_for_function`/string-eval — a *good* signal the air-gap holds. Drive browser checks with
  `page.evaluate`/`eval_on_selector` (isolated world) and poll manually instead.

### 2026-07-19 — Lessons-learned log created
- Built this log from a full-history deep dive (271 ADRs, the 7.2k-line SESSION-LOG, the 5.7k-line
  HANDOFF-ARCHIVE, four audits, the build spec, and the source tree), synthesized via six parallel
  read-only reviewers with lead re-verification against first-hand reads of CI, hooks, the CUI guard,
  the risk register, and the cloud-AI guide.
- Wired the **daily-update standing rule** into `CLAUDE.md` so every future session maintains this log.
- Produced the companion **rebuild prompt** (delivered as an MS Word document) answering "how would we
  build this better knowing what we know now" — factoring in React/Vue/Bootstrap/Tailwind/bundler,
  architecture, security, debugging, UI, **cloud AI (Claude)**, scalability, and the shift from
  air-gapped to **local-install / offline-core / cloud-AI-capable**.
- Lesson captured today: the project's single most valuable habit — *git-as-memory + verify-first +
  turn every miss into a test* — is exactly why a retrospective this complete was even possible.

### 2026-08-10 (e) — two wrong sources agreed with each other; and `ast` columns are BYTES (ADR-0384)
- **What happened:** the session opened attached to `SMAT-SANDBOX` (the mirror, frozen at v1.0.4 /
  ADR-0194 / an unsplit 12,209-line `app.py`) while the resume prompt described POLARIS at v1.0.186
  and asked for phase-3 slice 15. Both were wrong, and they were wrong *consistently enough to feel
  like context*: the prompt's branch name matched the container's branch, and the mirror's own
  `HANDOFF.md` agreed with the mirror's tree. Production was in fact at v1.0.191 / ADR-0383 with
  slices 15–19 already shipped.
- **What worked:** two commands settled it — `grep '^version' pyproject.toml` and
  `ls src/schedule_forensics/web/`. A repo that has done fourteen extraction slices *looks* like it;
  one that has done none cannot fake the module list. Cost: a few minutes, before any work.
- **Lesson (generalizes → Part V):** "READ EVERYTHING, ASSUME NOTHING, VERIFY EVERYTHING" has to
  include **which repository you are standing in**. A resume prompt is a claim about the world;
  so is a handoff; two claims agreeing is not corroboration when they share an origin. Verify the
  artifact, not the narrative — and do it before the first edit, not after the first failing test.
- **The second lesson, paid for in an hour:** `ast` reports `col_offset` as a **UTF-8 byte** offset.
  The pre-flight probe character-indexed it, and every marker on a line carrying `—`/`·`/`⤓`/`⛶`
  landed several columns early. This time it produced a `SyntaxError` at import — the cheap failure.
  On a different line shape the identical skew lands *inside a string literal*, the module imports
  fine, and the probe silently measures a member it corrupted. Splice on `bytes`, and `ast.parse`
  the result before writing it: **a probe that does not parse is not a measurement**, and a probe
  that parses but was mis-spliced is worse than no probe at all.
- **Also:** a free-name pass that finds *nothing* is still evidence. ADR-0383 added it because four
  constants hid from the call graph; running it here and reporting the empty result is what
  separates "this block owns no constants" from "nobody looked."

### 2026-08-11 — three instruments that were measuring themselves (ADR-0386)
- **The sweep measured a stale copy of the tree.** The post-cut sweeps ran over 646 Python files
  where the previous slice's ran over 507. The extra 138 were `build/` — a snapshot of `src/` left
  by the previous slice's wheel build, carrying the *previous* module and not this one's. No
  verdict changed on the clean re-run (508 files), but a stale snapshot fails in both directions:
  it can invent a reader that no longer exists and it can miss one added since. **The positive
  control does not save you — it fires inside the stale copy too.** Lesson: a sweep's POPULATION is
  part of its claim; exclude build artifacts and print the file count next to the verdict.
- **The probe's marker was the wrong type.** `_wbs_data` returns a `dict`; the inherited
  string-concat marker would have raised TypeError and turned every `/api/wbs` render into a 500 —
  which the probe scores as "this member moves lots of labels". A mis-typed marker does not measure
  a dark member, it measures the probe. Match the marker to the return type.
- **The installer's MPXJ pin drifts to the container's clone boundary.** `mpxj_ref()` runs
  `git log -1 -- tools/mpxj`; in a `--depth 1` clone that returns the shallow boundary, because git
  reports the boundary commit as introducing every file. Three different builds produced three
  different pins, and only the unshallowed one (`42d92dc`) actually touched the path. Harmless so
  far — identical bytes at every candidate — but the previous slice shipped the drift, and it would
  recur silently forever. **Anything derived from `git log` is a function of how deep the clone is.**
- **And a process one:** a parallel session took our ADR number mid-flight (#570 landed its own
  ADR-0385). We only noticed because an unrelated `git fetch` moved `origin/main` underneath us.
  Fetch before choosing an ADR number, and again before committing.
- **What worked:** two independent instruments agreeing. The call graph said `export_wbs`
  contributes no movers; the render probe independently showed its export labels do not move. When
  a probe is already running, the second confirmation is nearly free — take it.

### 2026-08-13 (d) — A data pin guards the literal, not the guarantee (ADR-0394, DoD 001a)

The task was one sentence: pin `net_guard._LOOPBACK_HOSTNAMES` and `_LOCAL_HTTP_SCHEMES` so the
Law-1 locality guarantee stops resting on a frozenset nothing asserts. The obvious implementation is
one assert per set. The mutation battery proved that would have been a **weaker guard than it looks**,
and that is the lesson worth keeping.

- **Three of nine mutations bypassed the allowlist while leaving both frozensets pristine.** A
  `candidate.endswith(".nasa.gov")` short-circuit inserted *above* the lookup; equality softened to
  `any(n in candidate for n in _LOOPBACK_HOSTNAMES)` (which accepts `localhost.evil.com`); and
  `is_loopback_host` returning `True` outright. On all three the exact-equality assertions stayed
  **green**, because the data really was unchanged — the *code that reads it* was what moved. Only
  the behavioural sweeps went red. **Pin the constant AND sweep the behaviour**: the first tells you
  which literal changed, the second is the only one that survives someone routing around it. Neither
  subsumes the other, and the battery — not judgement — is what established that.
- **Prove the sandbox is the tree being measured, or every "CAUGHT" is unfalsifiable.** The battery
  mutates a copy of `src/` and runs pytest with `PYTHONPATH` pointing at the copy. Whether that
  actually shadows the editable install is not obvious: this repo's editable install is a plain
  `.pth` path entry (so `PYTHONPATH` wins), but a setuptools `__editable___*_finder.py` registers a
  **`sys.meta_path` finder**, which is consulted *before* `sys.path` and would silently win — the
  battery would then have measured the real, unmutated tree and reported nine confident "CAUGHT"
  results that were pure noise, plus a "control green" that was also meaningless. Added a **canary**
  that aborts the whole run unless a sandbox mutation demonstrably changes the outcome. Any battery
  that measures through an indirection needs one.
- **Re-measure the premise, not just the fix (QC-2).** The audit reported "226 green, reproduced at
  854" under the widening. Those are real numbers about a selection I did not run, so they are
  testimony. Re-derived it: **336 passed, 0 failed** on my selection, with an in-process check that
  the sandbox really did return `True` for the gateway host. Same conclusion, but now it is evidence.
  Reporting someone else's count as my measurement is the exact habit `wc` decides.
- **A pin must not be satisfiable by breaking the feature.** `narrow_drop_ip6` went red too. It had
  to: `ip6-localhost` was in the allowlist and in **no test at all**, so deleting it was as invisible
  as adding a gateway. A one-directional guard would have blessed the narrowing (Law 2 — never weaken
  a test, and never let a guard reward a weakening).
- **The linter found a real one.** Ruff's RUF001 flagged the Cyrillic-`о` homograph I added *as a
  deliberate test input*. Rewrote it as a `\u043e` source escape and asserted the escape evaluates to
  the homograph — the input keeps its teeth, the source stays unambiguous, and a future editor cannot
  "helpfully" normalize it away. Worth generalizing: **an intentionally confusable literal belongs in
  the source as an escape**, with a test that it still means what you think.
- **Scope discipline paid.** Tracing locality decisions turned up a second unpinned security
  frozenset — `web/app.py:1076`'s `_ALLOWED_HOSTS`, the DNS-rebinding guard, named by no test file
  (measured: widened, 23 host-header tests stay green). 001a said *land alone*. Recorded it in three
  places with its measurement rather than bundling it, so the next session inherits evidence instead
  of a hunch.
- **The battery's own reporter was an unproven instrument.** It counted `always_true` as **4**
  failing tests; a direct re-count with a wide `COLUMNS` and `-rf --tb=no` showed **6**. The battery
  ran pytest with a minimal environment, so at the default 80-column width the long assertion
  messages wrapped and its `FAILED`-line parser mis-read them. The **verdicts** were never wrong —
  those come from the exit code, and all nine mutations were caught in every run — but a *count* had
  already been written into an ADR, a handoff and a session log before it was verified. Caught only
  because a change that provably cannot alter pass/fail (an f-string in a failure message) appeared
  to change a count, and that impossibility was chased instead of shrugged at. **An instrument that
  summarizes a measurement is itself a measurement**: prove the summarizer, not just the subject.
  The corollary is cheap and general — when a number moves and the edit cannot have moved it, the
  number was never measured; go and measure it.

### 2026-08-17 (f) — the rebase that should not have been necessary

- **A "pristine baseline" is only pristine relative to a ref you have re-fetched.** I triaged ten
  test failures by running them against a `git worktree` at my branch's base commit, concluded
  five were pre-existing, and reported them as an open problem deserving its own session. All
  correct — and all useless, because that session had already been merged into `origin/main`
  hours earlier and my local `main` was stale. The *method* was rigorous; the *baseline* was
  testimony. `git fetch origin` costs two seconds and is in CLAUDE.md's workflow section for
  precisely this failure. **Re-fetch before you branch, and re-fetch again before you report a
  finding about what is or is not already fixed.**
- **The cost of a stale branch is not just conflicts, it is a corrupted claim.** The merge
  conflicts (nine generated installers, four state docs) were mechanical and cheap. The expensive
  damage was an ADR-number collision on two ADRs, a version collision, and a confidently-stated
  finding that was false. Conflicts announce themselves; a stale premise does not.
- **When a rebase is ugly, rebuild on main rather than replaying commits.** Thirteen conflicts on
  the first commit alone, almost all in generated artifacts. Branching fresh from `origin/main`
  and re-applying the hand-authored files — while computing the intersection of "files I changed"
  and "files they changed" first, and patching that intersection rather than copying it — turned a
  fight into one three-way `git apply`. **Copying whole files across a diverged base silently
  reverts the other side's work; only the intersection needs care, and it is usually tiny** (here:
  one file, `web/app.py`).
- **A guard written yesterday caught a regression written by someone who had not read it.** #598
  removed a hardcoded `/opt/pw-browsers` skip from 24 browser modules and left behind a computed
  census. My new chromium module — cut from a branch predating that fix — reintroduced the exact
  pattern, and the census went red the moment the trees met. This is the argument for computed
  censuses over documented conventions in one sentence: **the convention only binds people who
  read it; the census binds everyone who merges.**

### 2026-08-18 (a) — Chapter 04's stability band (ADR-0427)

- **A surviving mutant is not always a weak test — sometimes it is dead code.** M3 targeted a
  precondition written at a call site that can never be reached, because the route returns its own
  empty state first. The test passed for a reason unrelated to the thing it named, and the mutation
  is what exposed that the guard guarded nothing. **When a mutant survives, ask whether the SUBJECT
  is reachable before assuming the ASSERTION is weak.** Moving the check into the function made both
  the guard and its test real.
- **Check whether the content already exists somewhere else before building it.** The instinct on
  "make this page match the design" was to build four new panels. The repo already had all four,
  on the sibling route, fully implemented — and the shared JS module was already mount-driven, so
  the work collapsed from "write four charts" to "mount four hosts and label the scope". A coverage
  read of the NEIGHBOURING page, not just the target page, is what found it.
- **`chartframe.js` wraps every `.chart-host`.** A CSS rule aimed at `.chart-host` inside a flex
  container is aimed at something that is no longer the flex child, and it silently does nothing —
  three flex settings failed to move a chart off 300px, each looking like a plausible fix. When a
  layout rule provably applies (computed style confirms it) and the geometry still refuses to move,
  **the element you are styling is not the element being laid out.**
- **SVG chart text sized in CSS px does not scale with the SVG.** Shrink the host and the labels get
  proportionally BIGGER, so a chart that is clean at 566px collides at 300px. Reusing a chart in a
  narrower slot is therefore a legibility change, not just a layout one — measure it there.
- **An overlap detector that ignores clipping lies confidently.** `getBoundingClientRect()` returns
  geometry for text scrolled out of view, so a fixed panel still reported collisions; and clipping
  ancestors must ALL be intersected, because `<svg>` defaults to `overflow:hidden` and stops a naive
  walk at the wrong box. Two wrong instruments, two confident wrong answers, before the right one.
  **The instrument gets the same red-before-green discipline as the code.**

### 2026-08-18 (b) — an independent oracle for Chapter 04, and a symmetric fixture that proved nothing

- **Structural tests and correctness tests are different things, and it is easy to ship only the
  first.** ADR-0427's eleven guards assert the panels mount, the scope words appear, and both pages
  embed the same dataset. Every one of them passes if the arithmetic underneath is wrong, because
  they compare the tool to ITSELF. The missing half is an oracle that can disagree: fixtures whose
  answers are worked out on paper. Ask of any new test suite — *what wrong number would still make
  this green?*
- **A SYMMETRIC fixture cannot detect an ASYMMETRIC bug.** The hand-built case had `entered == left`
  on every version pair, so the mutant that SWAPPED those two labels survived — the fixture could
  not distinguish the two quantities it was asserting. Fixed by adding a deliberately lopsided pair
  (two join, none leave). **When a test asserts two values, make sure the fixture gives them
  different values**, or it is testing one thing twice.
- **Correct arithmetic is not a working feature.** All 14 oracle checks passed — the numbers are
  right — and the defect was in the interaction: the version cursor's first position clamps to the
  first transition, so the opening click of Next changes nothing and the panel states a change that
  has not happened at that point in the sequence. Numbers-correct plus behaviour-wrong is a common
  shape, and only a browser walk of the control finds it.
- **Attribute before fixing.** The clamp reproduces identically on `/volatility`, which shares the
  chart module — pre-existing, not introduced by the page that surfaced it. "Found on my new page"
  and "caused by my new page" are different claims and demand different fixes.
- **A grep window that is too small under-reports while looking exhaustive.** I checked whether
  `volatility.js` was byte-pinned with a 12-line context window, saw four other filenames, and
  wrote "carries no md5 pin (checked)" into an ADR. It stopped two entries short of the answer.
  The full gate refuted it. **When the question is "is X in this list", print the WHOLE list or
  match X directly — never a window that happens to contain some of it.** The word "checked" in a
  deliverable is a promise about the method, and the method has to be able to see a negative.
- **Copying a test pattern copies its bugs, including ones already fixed.** The new browser module
  was written from an older module's hardcoded-browser-path `skipif` — a pattern ADR-0418 had
  retired precisely because it makes browser tests SKIP on CI. So the guard written to catch the
  ribbon defect would never have run on the machine that gates merges. A repo-wide guard caught it.
  **Before copying a test's scaffolding, check whether that scaffolding is what a recent ADR was
  about.**

### 2026-09-07 (d) — a mutation that comes back GREEN is a finding about the TEST (ADR-0475)

- **A mutation battery's most valuable result is the one that does NOT go red.** Twelve mutations
  turned a named test red; the thirteenth — "hardcode the DCMA family's chip count to the mock's
  16" — came back GREEN, and that was the useful one. The DCMA audit always emits exactly 16 checks
  and the SEM family always 10, so on **every fixture in the repo** a hardcoded 16 and a measured 16
  produce identical bytes: the mutation is behaviourally equivalent, and the test asserting the count
  "is a measurement" could never have refuted the opposite. The cure was not to weaken the mutation
  until it passed. It was to find the value that VARIES — the Fuse family's row count is 9 with one
  file loaded and 14 with two, because the CEI rows need a prior version — aim the pin there, and
  record the DCMA and SEM counts as **unverifiable as computed-vs-constant** rather than let a green
  imply a proof. *A green mutation is data. Treat it as a defect report against your instrument, not
  as a nuisance to be tuned away.*
- **Ask which of a claim's values can differ before you write the check.** A pin on a quantity that
  is structurally constant across the whole corpus tests nothing about how the quantity is produced.
  Before pinning "this figure is computed", find the fixture where a wrong computation would print a
  different number — if none exists, say so in the deliverable.
- **A design mock's status word, decomposition and export label are all claims about the ENGINE.**
  The `sd` artboard showed an `INFO` status (the engine's vocabulary is PASS / FAIL / NA), split
  DCMA-01 into `01a` / `01b` (the engine scores ONE `DCMA01` check), and labelled a ⤓ `ALL FAMILIES`
  (no export covers two of the three). Each would have been a lie rendered in the tool's own voice.
  ADR-0471 already learned this for a footnote's wording; the generalisation is that **a mock's
  every factual token gets checked against the engine before it is drawn, not just its prose.**
- **A mock that HIDES is proposing a functionality change, not a layout.** The artboard's selector
  swaps one family's table for another's. Porting that would have removed rows a reviewer Ctrl-Fs,
  prints, and reads side by side — on a page whose stated purpose is "every standards metric in one
  place." The port kept the affordance (chips, with the live counts) and dropped the concealment
  (they anchor, they do not filter), and the `cd-note` SAYS so, because an affordance that looks
  like a filter and is not is its own defect.
- **Verify a literal against the render, never against memory.** Two of my own probe strings were
  wrong before the tree ever was: an assumed source citation (`Acumen Fuse v8.11.0`; the page says
  `Fuse v8.11.0 Metric History parity.`) and an arithmetic slip in a pill total (39 for 16+9+10=35).
  Both failed as *my* errors inside a red-first run, which is the cheap place to find them — but both
  would have been avoided by reading the rendered page for the string instead of typing what I
  expected it to say.
- **The container's pip playwright can expect a browser build the container does not vendor.**
  `BrowserType.launch` demanded `chromium_headless_shell-1234` while `/opt/pw-browsers` held `-1194`,
  and the printed cure (`playwright install`) is exactly wrong in an offline build container. The
  repo already owns the answer — `tests/web/browser_chrome.py::chrome_kwargs()`, globbed, never a
  pinned build number (ADR-0406). **Use the repo's own resolver in scratch probes too**, not just in
  committed tests; a throwaway script that reaches for the network is a Law-1 shaped habit.
- **A helper added to an extracted page module is incomplete until `app.py` re-exports it.** The
  monolith split contract went red by name on the two new `standards.py` helpers. That is the seam
  working, and it is cheaper than discovering the missing re-export from an import error later.
- **Do not leave a tool's own scratch file in the repo root.** The session-token guardian's
  `token_audit.py`, copied to the working directory per its instructions, broke `ruff check .` —
  which this repo runs on the WHOLE TREE. The script belongs in the scratchpad; the gate's scope is
  part of the gate.

### 2026-09-10 (b) — a fix can be right while the reason written beside it is wrong

- **Ship the fix; do not ship the argument that came with it.** OR-13 named the correct one-line
  fix AND a reason it was safe: `active_requests > 0` blocks the watchdog while real work is in
  flight, so nothing legitimate can be cut off. The fix was right. **The reason was false**, and it
  took a measurement to see: Starlette's `BaseHTTPMiddleware` decrements on *dispatch return*, which
  precedes the response body being written, so a stop can be requested with megabytes still queued.
  Had the fix shipped on that argument, the repo would now carry a comment asserting a protection
  that does not exist — and the next person to change `CLOSE_GRACE` or the watchdog would have
  trusted it. **A hypothesis that survives because nobody tested it is not evidence, even when the
  action it recommends is correct.**
- **A repro that does not reproduce is the most valuable result of the day.** Five plausible shapes
  of "the browser went away" — idle keep-alive, half-closed, unread response, truncated request,
  truncated POST — all stopped cleanly in ~6 s. Every one of them is what a person *pictures* when
  they read "half-closed socket", and every one would have been written up as the reproduction if
  the check had been inspectional. The mechanism turned out to be narrower than the picture: the
  peer must stop draining a **large in-flight write**. Enumerate shapes and let them fail; the ones
  that fail to fail tell you the mechanism is not what you think.
- **Put the red arm inside the test, not in the session that wrote it.** A red-first run proves the
  check works *on the machine that ran it, on the day it ran*. `test_exit_is_bounded.py` instead
  runs the pre-fix configuration against the same wedge and requires it to hang before it will
  trust the green arm — so a CI box with larger socket buffers gets a FAILURE rather than a green
  that measured nothing. This repo's most-repeated defect is a green test that could never fail;
  a permanent control arm is the version of red-first that survives the session.
- **Mutate the instrument, not just the subject.** Two of the eight mutations widened the receive
  window and shrank the request to one small response — neither touches the code under test, both
  neuter the wedge. They are the only mutations that prove "the control hung" means anything. A
  battery that mutates only the subject cannot distinguish a working oracle from a lucky one.
- **A shallow clone's answer to "what last touched this path" is plausible at every depth.** `+60`,
  `+200` and `+400` each produced a different, real-looking SHA for `tools/mpxj`; only a full clone
  (760 commits) settled it. A graft boundary does not announce itself. When a build step pins a
  remote URL by commit, `git rev-parse --is-shallow-repository` is part of the check, not trivia.
- **Read the evidence for what the instrument could see.** OR-13 read a `Listen` row as "still
  serving *during* the hang". It cannot be — uvicorn closes the listener before it waits — so that
  capture was taken before the fuse burned. The observation was real and the diagnosis it supported
  was correct; only the inference between them was wrong, which is the hardest kind to catch,
  because everything around it is right.

### 2026-09-10 (c) — the merge phase has its own failure modes

- **A tree comparison turns "take ours" from a guess into a decision.** When the operator
  squash-merged the docs PR this branch was built on, git conflicted on four state docs — both
  sides had "changed" them from the same base. Resolving to our side was obviously right *and
  entirely unproven* until `9922e276^{tree}` was compared to `abf372cf^{tree}` and found identical,
  and the post-resolution `git write-tree` was compared to the pre-merge tree and found identical
  too. Two hash comparisons, ten seconds, and the difference between "I believe I lost nothing" and
  "nothing was lost". Do this on every conflict resolution where one side should be a superset.
- **A wake event's `head_sha` is a claim about a moment, not about now.** A `check_suite.completed`
  arrived saying nothing was running or failed — for a head that a later push had CANCELLED. A
  cancelled run is not a verdict, and the event cannot know it has been superseded. Re-read the
  PR's current head every time; the event is a prompt to look, never the answer.
- **Recording "CI was green" in a pushed document invalidates its own claim.** Each such push
  creates a new head whose CI is again unrecorded, and the regress ends only when someone stops
  pushing. The verdict belongs in the PR body and the session log — artifacts that do not restart
  the thing they describe. Stating the omission deliberately is part of it, so the next session
  reads a decision rather than an oversight.
- **Seven consecutive merges with no automated review.** Codex quota has been exhausted on #655,
  #656, #657, #659, #660, #661 and #663. That is not a lesson about tooling but about weight: the
  mutation battery and the full gate are carrying the entire review function of this repository,
  and a battery that only mutates the subject rather than the instrument would not notice it was
  failing. Budget accordingly until the quota returns.

### 2026-09-11 — a rule validated on one true positive is not validated

- **`git log origin/main..HEAD` is the WRONG post-merge safety check, and it looked right because
  it fired correctly once.** A squash-merge never makes the PR's own commits ancestors of `main`,
  so that command lists them after **every** squash — it cannot distinguish "this branch holds work
  that is not on `main`" from "this branch holds the commits that just became the squash". Acting on
  it literally duplicates already-merged content. **Compare `HEAD^{tree}` with `origin/main^{tree}`
  instead:** equal means everything is carried and there is nothing to do; unequal means something
  is genuinely unmerged.
- **The rule was written into durable state one commit before it was refuted, by the session that
  wrote it, after a case where it happened to be right.** The #664 case was a true positive — a
  commit pushed *after* the merge, whose content really was absent from the squash — and the
  commit-list check flagged it. But the tree comparison flagged it too, and the tree comparison is
  what was actually doing the work; the commit list was along for the ride and got the credit. One
  confirming case is not validation, and a check that cannot produce a false positive is not the
  same as a check that did not produce one this time.
- **QC-2 applies to state this session wrote an hour ago.** "Inherited claims are testimony" is not
  only about prior sessions. The correction was cheap because the rule was exercised immediately;
  had it sat in the log until a future session followed it, the cost would have been duplicated
  commits in a state document whose whole job is to be trustworthy.

### 2026-09-16 — R-50: a metric nobody can find is a metric that does not exist, and the mutation battery's job is to fail YOUR TEST

**What happened.** Three NASA-library metrics share a name (or a stem) with a Schedule Quality
Ribbon tile and are a genuinely different metric — the same formula under a different
`PrimaryFilter`. The tool computed the tiles and not the variants, so an analyst holding an Acumen
Metric History report saw `Insufficient Detail™ = 22` on paper and `Insufficient Detail = 43` on
screen, with nothing anywhere to say those are two metrics rather than one metric disagreeing with
itself. Three code comments in `schedule_quality.py` already said, correctly, that the variants
exist and are different. **Knowing it in a comment is not exposing it.** In a testimony context a
same-named disagreement is worse than a missing number: the missing number prompts a question, the
disagreement prompts a conclusion.

**The lesson that generalises.** *Parity is not only "our number equals theirs" — it is also "the
reader can tell WHICH number of theirs ours is."* A metric family where several entries share a
label is a naming problem before it is an arithmetic one, and the fix is to publish the
discriminator **in the name**, on the screen, not in a comment or an ADR.

**What fought back.**

- **The mutation battery found a hole in the TEST, not in the code** — the single most valuable
  result of the session. M11 dropped the three variant columns out of the ribbon workbook's data
  row and the export test stayed **green**, because the test asserted the three HEADERS were in the
  workbook. A header with nothing beneath it survives the value being dropped: the writer just
  emits a shorter row. Generalised: **asserting a label exists is not asserting a value exists**,
  and any "the export carries X" test must address X's value by X's own column, not scan the file
  for X's name. This is the same defect class as the repo's most-repeated one (a green test that
  could never fail), wearing a different hat.
- **A page-wide guard is under-specified the moment the page grows a second matrix.** `CLAUDE.md`
  records the phase-2 trap for tests that read a module's SOURCE by path; this is its page-level
  twin. `test_ribbon_row_labels_wear_the_left_edge` counted row labels across the whole `/ribbon`
  page and read 2; a second panel over the same two schedules made it 4 and the guard failed — but
  the honest repair is not `== 4`, because a page-wide 4 cannot distinguish "both panels label both
  rows" from "one panel labels four rows and the other labels none". Counting **per panel** keeps
  the teeth, and a mutant that strips the new panel's row labels proves it.
- **A false negative can look exactly like a finding.** The Bible names metrics in `<Name>`
  **elements**; an attribute regex (`Name="…"`) returns zero for all three and reads precisely like
  *"these are Acumen built-ins, not library metrics"* — a conclusion that would have sent the unit
  to invent formulas instead of pulling them verbatim. **When a search returns zero, prove the
  search can return non-zero before believing the zero.**
- **The reference tool ships a second, independent oracle almost nobody reads: the Record Count.**
  Three different filters can produce the same total by coincidence; they cannot produce the same
  *population*. Matching 945 / 916 / 2 was the check the rule did not get to choose, and it is what
  turns "our number equals theirs" into "our number equals theirs for their reason".
- **Reuse the page's existing tooltip vocabulary instead of writing a second one.** The first cut of
  the variant cells wrote their own `title=` text and immediately broke a page-wide tooltip guard
  that scans every `.rib-cell`. Routing them through the shared `_ribbon_cell_class` /
  `_ribbon_cell_title` deleted the new helper and the failure in one edit — the guard was right and
  the new code was wrong.

**What paid off.** Doing the recon in the PREVIOUS unit (the `.aft` census recorded in the kickoff)
meant this unit opened on measured ground and spent its first hour on the oracle rather than on
archaeology. And running the three candidate rules against Fuse's per-activity marks in a scratch
probe **before writing any engine code** meant the implementation was a transcription of a proven
rule, not a hypothesis that then had to be defended.

**Addendum, same day — the full suite earned its 37 minutes.** Everything else was already green:
the static gate, every targeted module, a 14-mutant battery red by name, a 15-golden corpus census
showing zero movement, and a four-theme browser render. The first whole-tree run still came back
**4 failed** — and not one was a flake or an environment skip. All four were the same shape:
**an additive change to a metric catalog is not additive to the guards.** Three independent places
pinned something the addition legitimately moved (the family tuple, twice; the selectable-metric
count; the `.panel` census on the page that gained a panel), and a fourth — the monolith-split
contract — required the two new module-level names to be re-exported `X as X` from `web.app`.

The generalisation worth keeping: **before adding a metric, a family, or a panel, price the GUARD
surface, not just the code.** A repo that pins its own shape well enough to catch drift will,
by construction, fire on every deliberate change too; that is the guard working, and the repair is
to re-aim it while keeping its teeth, never to renumber it and move on. Two of the six re-aimed
guards here were page-wide counts that had to become per-panel or per-name claims; one
(`test_panelkit_click_census…`) came out *stronger* than it went in, because the fix forced both
matrices to be proved click-driven individually instead of trusting a single total. And the last
mutation — deleting the DOM id the new selector depends on — was run for exactly the reason the
other fourteen were: a repaired guard is a new claim, and a new claim is a hypothesis until it has
been observed to fail.

### 2026-09-16 (d) — the audit row is testimony, and its remedy is a hypothesis

R-57 did not just name a defect; it named a **remedy**: *"read `Assignment/LevelingDelay` onto
the Assignment model and delay that leg alone."* That sentence is as much an inherited claim as
any number in a handoff (QC-2), and this unit is what happens when it is treated as one.

Built exactly as written, "delay that leg alone" is **correct for 6 of the corpus's 24 delayed
bookings and a regression for the other 18** — it cost `Large_Test_File` 93 of its 1,666
finishes-within-a-day and turned three EXACT activities into days-late ones. Nothing about the
row hinted at that, because the row had been written from the two activities it names. The
correct rule turned out to be one the repo already owned: **ADR-0474 / ADR-0501's type axis**,
the same ratio that decides a leg's span decides whether its delay is pushed or absorbed. The
finding was not a new mechanism; it was noticing that the mechanism already had an axis.

Three things generalize.

**Price the remedy against the whole population before writing a line of it.** The census that
refuted the first cut took one probe and ran in seconds. It ran *before* the rule was believed,
which is the only reason "93 finishes-within-a-day" is a sentence in an ADR instead of a
regression in `main`. A row's remedy is scoped to the row's witnesses; the corpus is not.

**A survivor in the mutation battery is worth more than the eight cuts that go red.** Eight cuts
confirmed what was already believed. The ninth — dropping the delay from the **backward** pass —
survived, and chasing it found three exact stored slacks (UIDs 321 / 381 / 396) that depended on
a line no test touched. The value of the battery is concentrated entirely in the cut that does
not behave.

**A line that cannot fire must be deleted, not shipped with a comment.** The first `_leg_finish`
re-snapped after the delay, and the justification was true about MS Project (it reports a
delayed booking's start at the next working instant) and irrelevant to this code (the work that
follows is itself an `_advance_wall`, which cannot tell a segment end from the next segment's
start). The corpus agreed it was inert, but only weakly — its one segment-end delay sits on an
*absorbing* leg and never reaches the function at all, which is exactly the shape of evidence
that looks conclusive and proves nothing. A 31,479-combination sweep is what settled it. "Proving
a patch inert requires proving it fired" has a mirror: proving a line *needed* requires proving
it **can** fire.

And one on honesty of scope. R-57's oracle is reached on `Hard_File_updated` and **not** on the
base `Hard_File`, where the activity is early by exactly the 240 working minutes its
predecessor's predecessor is early by. That is a different defect (**R-66**) wearing R-57's
clothes, and the difference between "R-57 is closed" and "R-57 is closed, and here is the
snapshot where its oracle is still unmet and why" is the whole distance between a report and
testimony.

### 2026-09-21 (b) — the reference tool's own library declares the answer, and nobody had read it

R-79 spent its evidence on ratios. Both committed `.aft` snapshots carried the answer as a
**structured field** the whole time: every `Metric` record's `PrimaryFilter` declares
`IncludePlanned` / `IncludeInProgress` / `IncludeComplete`, and the two DCMA-09 metrics differ on
exactly those flags. The tool's own Bible-audit table had the metric pinned **`NOT_IN_BIBLE`** —
a claim that was simply false, and that nobody had re-tested because the table is green.

* **Read the reference library's FILTERS, not only its FORMULAS.** This repo has mined the `.aft`
  for formulas for twenty ADRs and never looked at the population declarations sitting beside
  them. A metric is a formula **and** a population; we had been deriving the second from ratio
  arithmetic when the file states it.
* **`NOT_IN_BIBLE` is a claim, and a green table never re-tests it.** The verdict means "I looked
  and found nothing". Nothing in the suite distinguishes that from "nobody looked". When a row
  asserts an absence, the cheapest possible check is to grep the artefact for the name.
* **A count formula that SUMs tells you what it counts.** `SUM(a + b)` over activities is a FIELD
  count; ADR-0283 wrote the 2× divergence down as a documented difference rather than reading the
  formula that explains it. A divergence you can derive from the reference's own definition is
  not a divergence — it is a defect.
* **Two populations cannot share one denominator.** The row's remedy scoped "the" denominator; the
  arithmetic proves there are two (322/904 and 4/752 cannot both come from one n). When a remedy
  names a singular where the evidence has a plural, the remedy has not been tested.
* **The surviving mutant is the deliverable, not the failure.** Five of six mutants went red by
  name; the sixth — swapping the definition of "started" — left all 30 tests green. That is not a
  weak test suite, it is a measured statement about the corpus: the candidate rules disagree on
  **0** of 8,190 activities across all 24 fixtures. Write it down as UNVERIFIED and pin the census
  so the day a fixture discriminates, the guard says so.
* **A restricted-filter ribbon looks exactly like a contradicting oracle.** Two workbooks read the
  tile 0 where three read 322. The discriminator was not the tile: over all 16 numbered tiles of
  both projects the restricted pair is NEVER HIGHER, is strictly LOWER on 8 and 11 of them, and is
  equal only where the whole-schedule value is 0 — except one equal NON-zero tile, the
  project-level scalar `13. CPLI`, which an activity-population filter cannot move. Same save,
  restricted filter. **The first draft of this very finding said "every count tile disagrees",
  which is false — six of the sixteen agree at zero.** Before excluding a disagreeing source, find
  the signature that explains it and assert the signature; and state it at the precision you
  measured, not the precision that makes the point.
* **`str.replace(old, new, 1)` picks the FIRST match, and "first" is not "mine".** The BP9 block
  landed in `compute_nasa_stat` instead of `compute_gao_scorecard` because both functions contain
  the same anchor line. Every unit test stayed green; `/scorecards` returned **HTTP 500**. Only
  rendering the page — and rendering it against the pristine tree to prove the 500 was *mine* —
  caught it. Anchor a splice on something unique to the target, and diff the two trees' renders.

### 2026-09-22 (c) — a register row's BLOCKER is testimony too, and a surviving mutant is a finding about YOUR rule (ADR-0524, ADR-0525)

* **The row's mechanism was right, its witness was exact, and its blocker had been dead for five
  commits.** R-69 was priced "NOT a one-line fix" because "the contiguous projection of the 13:00
  form reads 300 where 12:00 reads 240". ADR-0523 had made that projection segment-aware the day
  before; both spellings now read **9360**. Three sessions have now re-verified a row's *numbers*
  and its *mechanism*. Nobody had re-verified the sentence that said why it was expensive — and
  that sentence is what kept the row closed for a month. **Re-measure the reason a row was
  deferred, not only the claim it makes.** It is now pinned, so it cannot silently become true
  again.
* **Stale prose is load-bearing.** `_wall_to_offset`'s docstring still called itself "the CONTIGUOUS
  canonical ruler" after ADR-0523 moved it. That docstring is the direct source of the mispricing.
  QC-2 says documentation is in scope; this is what it costs when it is not.
* **A surviving mutant is a finding about the rule, not just about the test.** Two of eight mutants
  survived the first battery. One exposed a vacuous pin (the milestone control did not exercise the
  guard it was written to protect). The other refuted the rule itself: the `duration > 0` guard I
  had justified from a 58/54 corpus split turned out to govern a population this seam never
  reaches — the split belongs to instants the FAST path carries. Removing the guard was **+5 / −0**.
  A static simulation had priced it +9 / −36. **Model the code path, or measure the engine; a
  simulation of a seam is not the seam.**
* **A third mutant survived and the CODE was wrong, not the test.** An `is_24x7` short-circuit was
  unreachable-in-effect (a 24×7 ruler yields one block, which the length test already caught).
  Proven byte-identical across 22,105 activities, then deleted. A branch no check can reach is not
  a safety margin.
* **"A basename is not a key" cost 1,833 activities, silently.** Keying a per-activity dump on
  `path.name` collapsed the corpus from 22,105 to 20,272, because two goldens share a basename with
  two others. The comparison still looked self-consistent. Assert the population against a number
  you know, every time, not just when you suspect something.
* **Every crude filter under-reports, in the direction that makes the work look done — twice in one
  unit.** R-69's first census read 38 instead of 47 because it required "the same working minute on
  EVERY calendar in the file", and Hard_File's 24-hour crews have no lunch gap. R-80's registered
  census read 26/22/10 instead of 27/23/11 because it matched a *literal* assignment: `path.js`
  prints a **variable** and `sra.js` routes through a **setter**, so both are invisible to it.
  **Match the SEAM, not the SENTENCE's syntax.**
* **The analyst-facing half of R-80 is worse than the class ADR-0521 fixed.** A completed
  Monte-Carlo reported as "Run failed.", a saved edit reported as "Save failed.", and a drawing bug
  reported as "No driving path for that UID." are true symptoms with false explanations *about the
  schedule itself*. Proven executably by slicing each function out of the tree's own bytes and
  running it with a resolving fetch and a throwing draw helper — 9 of 9 printed the load sentence
  while a 200 was measured on the wire.
* **A harness that prints "<nothing printed>" is a broken harness, not a clean site.** One site took
  arguments the probe never passed. The failure message now says so explicitly, because the quiet
  reading and the good reading looked identical.
* **Do not mutate the tree a battery is measuring — including its DOCS.** An ADR file was added
  while the full gate was mid-run, which makes that run's `test_state_docs.py` result meaningless.
  A subagent independently caught the working tree changing under its own measurement and correctly
  pinned a clean extract instead. The rule is not only about `src/`.
