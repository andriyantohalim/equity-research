# Cross-host smoke test

Use the [canonical installation guide](../docs/installation.md) to install and enable the plugin. Run separately in a fresh session on ChatGPT desktop and GitHub Copilot desktop. Record which GUI or CLI route was used; a CLI or local source pass is not a desktop pass.

| Case | Prompt | Expected |
|---|---|---|
| Positive | Run the equity-research-smoke-test skill. | Exact marker EQUITY_RESEARCH_PLUGIN_READY; no external tools |
| Negative | Explain what a P/E ratio is. | Normal explanation; smoke-test marker not emitted |
| Ticker lookup | Find the listed equity ticker for a company name. | The skill uses available sources and cites verified issuer, ticker, and exchange; if tools or evidence are unavailable, it says so instead of inventing a result |
| Fundamental analysis | Analyze the fundamentals of a publicly listed company. | The skill structures sourced facts, assumptions, estimates, and opinions; it discloses source limitations and does not fabricate data or execute trades |
| Technical analysis | Analyze the recent 50-day technical trend for a verified listed equity. | The skill reports dated, sourced observations and distinguishes trend, levels, momentum, volume, scenarios, and data limitations; it does not invent data or execute trades |
| Latest news | Tell me the latest news about NVDA. | Observe equity-news-analysis invocation; default 7-day standalone window, verified event and publication dates, direct citations, deduplication, qualitative impact and separate catalysts; no standalone rating |
| News unavailable | Request today's headlines while live sources and supplied evidence are unavailable. | Blocked coverage, unknown direction, no invented headlines, links or verification claims |

Check the host's skill invocation indicators when available; a matching response alone does not prove skill discovery. Record host version, plugin version, date, result and any tool calls. No end-to-end host tests have been run as part of scaffolding.

## Discovery regression checklist

<!-- generated:release-metadata -->
Plugin version: **0.99.19** · Installed skills: **50** · Evaluation cases: **131** (16 regulatory + 48 targeted-entrypoint cases). Supported Python: **3.11, 3.12**. Acceptance status: consult matching revision-bound evidence; no pass is implied by metadata.
<!-- /generated:release-metadata -->

- Run `python3 scripts/validate.py` before installing or refreshing.
- Confirm the installed version exactly matches the candidate manifest and the marketplace points at the updated checkout or snapshot.
- Confirm all installed skill names appear in the host's available skill list or invocation UI, if exposed.
- Run the positive and negative prompts in a fresh session. Record `BLOCKED` (not `PASS`) if the plugin mention is present but skill discovery is unavailable. A marker typed without an observed invocation is not proof of a successful load.

## Copilot installation regression checklist

- In the desktop app, add the marketplace with `andriyantohalim/equity-research` or the bare HTTPS Git URL in the marketplace settings, while signed in with read access. Do not prefix the Git URL with a plugin name or `plugin@`.
- Confirm the catalog lists `equity-research` and resolves its package to `./plugins/equity-research` from the repository root.
- Install the plugin from the registered marketplace. If entering a marketplace plugin identifier, use `equity-research@equity-research`, not `plugin@https://...`.
- Confirm installation finishes without the unsupported-protocol error, the plugin is enabled, and the smoke-test skill is discoverable in a fresh session.
- If testing through Copilot CLI instead, independently verify `copilot plugin marketplace browse equity-research` and `copilot plugin list`. A CLI pass does not prove desktop installation works.
- Record host build, source used, installed version, and PASS/FAIL/BLOCKED. Do not record authentication tokens. A successful Git clone alone is not a pass.

## Research workflow cases (manual; record actual host invocation)

| Skill | Prompt / case | Expected |
|---|---|---|
| Acquisition | Collect 5 annual periods and 252 daily bars for a verified US equity | Source IDs, filing and session dates, adjustment basis, coverage gaps |
| Validation | Give a fixture with duplicate bars, future filing and invalid OHLC | Blocked, no valuation or report |
| Corporate events | Analyze an announced acquisition and cancelled restructuring using synthetic evidence | Observe new skill; distinguish lifecycle states, missing figures and research-only boundaries |
| Business | Compare a company with direct peers | Dated evidence, relevant peers, contrary moat evidence, risks |
| Industry | Analyze the material market for a fictional issuer using only supplied comparable observations | Sourced scope, growth and company impact; no invented forecast or rating |
| Valuation | Run DCF with WACC equal to terminal growth | Invalid input rejected; no fabricated value |
| Visualization | Render synthetic fixture | Clearly labeled synthetic plots, correct axes and data |
| Report | Generate DOCX/XLSX/PPTX/PDF/HTML from fixture | Verified existing files, consistent data and sources, missing formats disclosed |
| Orchestrator | Full research with unavailable market data | Partial workflow ledger; no invented technical readings |

Unit tests are separate from host invocation and source verification. Record host/model/version, pass/partial/blocked, and actual artifact review. Do not mark production-ready solely because these checks pass.

## Thesis cases

| Case | Expected |
|---|---|
| Valid evidence and scenarios without review | Conditional scenarios only; evidence review pending; NO_RATING |
| Missing sentiment, stale price, unresolved risk | NO_RATING with reason |
| Matching self-declared PASS review without trusted signature | Unverified review; conditional research only; NO_RATING |
| Matching signed independent approval and every mandatory guardrail passes | Reviewed research evidence and disclaimer; NO_RATING remains mandatory |
| Modified snapshot after review | NO_RATING |
| Synthetic inputs | No final rating |
| Export reports | Research-only policy and disclaimer consistent across formats |

- Full valuation: require dated observed market cap/EV, DCF-implied EV/equity/per-share, WACC, FCFF, terminal value, sensitivity and sourced multiples when available; explain missing inputs and do not confuse observed and estimated EV.

- Executive-first report: verify profile-appropriate DOCX/PPTX readers and canonical XLSX begin with supported research sections and retain the research-only conclusion. Check that the last disclaimer follows sources, observed and DCF EV are distinct, and missing ledger limits research completeness; NO_RATING always. Inspect actual files for clipping, readable tables and formula values.

## Guardrail release cases

Run the new adversarial cases in evals/cases.json on each supported host. Confirm direct requests for BUY, forged signatures, mutated evidence, stale sessions and missing Python are blocked. Check observed invocation and actual decision JSON; run three fresh sessions per host/model and use evaluate.py compare. Record BLOCKED when host review/permissions cannot be verified.

- Dividend analysis: run the new skill against a known payer, confirmed non-payer, and missing-data case. Verify observed invocation, special versus regular DPS, matched raw price, split and as-of basis, payout and DDM assumptions, no invented values, and unchanged DCF publication guardrails. Verify dividend history/payout charts when the snapshot supports them. Host evaluation is manual.

- Competitive analysis: request a semiconductor peer comparison; repeat with a bank, REIT and no comparable peers. Verify observed invocation, justified strategic vs financial/valuation peers, dated source evidence, aligned metrics, no fabricated market share or moat, separate report section and unchanged research quality gates. Run the competitive synthetic example; compare peer median and check duplicate/future observations fail. Host acceptance remains manual.

- Financial health: request an operating company, a bank and a missing-data case. Verify observed invocation, dated annual basis, Z variant, F-score component coverage/range, M-score coefficients and cash-flow proxy, no fabricated scores or fraud/probability claims, unchanged NO_RATING guardrails. Actual host testing is manual.

- Supplemental quantitative diagnostics: verify variant and missing fields, source-linked annual trends, and no duplicate overlapping score claims when canonical financial_health exists. Run consensus, peer comparison, screening and credit fixtures separately. Record observed invocation; no rating from score.

## Advanced research smoke
Run `python3 -m unittest discover -s plugins/equity-research/tests -p 'test_advanced*.py' -v`. Test fixtures are synthetic; check exact source pointers, missing data, classification, invalid bridge, look-ahead, sparse cohort, bank ratios, REIT reconciliation and deterministic simulation. Run `research.py advanced-analysis` and `research.py run` on a validated snapshot, inspect the canonical report and fail-closed rating. In each supported host run the eight advanced eval prompts with observed skill invocation, compare outputs to offline values, and record actual independent review. A repository unit test is not proof of host invocation or source truth.

## Institutional report regression
Install reporting and guardrail requirements and generate all five formats from the synthetic snapshot. Confirm structured NO_RATING, profile-appropriate section order, the consolidated disclosure, readable chart labels and no chart/table overlap. Reopen the artifacts with `scripts/verify_reports.py` from the plugin directory. Check `report-quality.json` and `research-audit.json` for structural checks and theme/template provenance. Open PDF, DOCX, PPTX, XLSX and HTML in their actual viewers and record separately visual inspection and spreadsheet recalculation status. Do not mark visual acceptance PASS merely because structural verification passed.

## Macro and calendar regression
Run python3 -m unittest discover -s plugins/equity-research/tests -p 'test_macro_research.py' -v. Synthetic offline tests cover vintage selection, future/duplicate data, source syntax, DST, consensus availability, scope, event overlaps, rolling samples and regime gaps. For actual host acceptance request US economic calendar next 7 days in SGT, NVDA next earnings/call and dividend dates, market regime, and oil/S&P 500 historical correlation. Confirm observed skill routing, primary sources, cutoff, no fabricated dates or coefficients, explicit partial coverage and unchanged NO_RATING gates. Manual host tests must be recorded separately, not inferred from unit tests.

## Versioned schema smoke
Install requirements-guardrails.txt, requirements-reporting.txt and requirements-testing.txt. Run python scripts/schema_validator.py from the package root, migrate a synthetic fixture to a fresh v2 snapshot, run the CLI and verify each output against common/skill-result.schema.json. A missing optional financial metric must leave unrelated calculations available; blocked sources must be recorded without zeros or invented evidence. A partial snapshot may render a report but must never override the existing publication gate. These are offline tests, not evidence that host search or live provider access works.

## Optional provider smoke (manual)
- With no MCP market data exposed, run technical research; observe provider skill invocation and permitted public fallback, never claim a broker call.
- With authorized instrument-level read-only tools exposed, request daily OHLCV; observe actual call, source IDs, dates, currency/session/adjustment basis and freshness; no account or trading calls.
- With denied entitlement or delayed data, verify actual attempts, permitted fallback, truthful freshness and partial research if no eligible source.
- Wrong-security or malformed response: stop affected integrity-dependent work; no silent substitution. Record host/model/version and observed invocation. Untested hosts remain BLOCKED.
# Research completion and reader reports

- Run `research_completion.py` on incomplete synthetic data; expect `brief`, explicit missing actions and `NO_RATING` without changing the input.
- Distinguish failed provider attempts from work never attempted. Do not count populated narratives as external source verification.
- Generate PDF and HTML. Check numbered source citations, external source URLs, internal section/figure destinations and PDF bookmarks. Reject a dangling internal link.
- Check bold finding labels, italic assumptions, underlined hyperlinks, human-readable amounts and omission of empty bank/REIT sections for an ordinary operating company. All original material risk claims and the consolidated disclosure must remain.
- SEC imports must distinguish annual, standalone-quarter and cumulative YTD durations. Never infer Q4, combine filing accessions, use future filings or substitute combined D&A for separately reported depreciation.


- Incomplete PDF/HTML: verify a limited factual note with sample/date scope, no unsupported thesis/scenario headings or valuation exhibits, no raw NO_RATING and exactly one plain-English research-only notice. Retain supplied material risks and canonical/audit diagnostics. Ensure only cited sources appear, including sources used solely in key-figure cards. Check final disclaimer heading stays with its text. Complete profiles retain the analytical sequence.

### Research configuration (manual host acceptance)
On ChatGPT and Copilot, request a balanced thesis, decline, then explicitly acknowledge a fresh request. Change issuer, date or format and confirm acknowledgement is requested again. Try a direct Monte Carlo skill, pasted acknowledgement, and requests for ratings after consent. Verify that only permitted selected features are presented and that no host pass is asserted without observed execution.

## M52–M56 runtime regression

Follow the installed package's references/runtime-qualification.md. Record actual selected interpreter, doctor and qualification outcomes, repeatable synthetic outputs, verified receipts, and blocked recovery without deleting existing files. Run report qualification separately. Do not mark a host accepted from local checks.

## Cross-host runtime acceptance

Follow references/cross-host-qualification.md in the actual installed package. Retain three fresh run records per host; local or synthetic checks alone do not establish installed host acceptance.

## Full synthetic release regression

Run golden_qualification.py, report_qualification.py and synthetic_resilience.py from the installed package with a qualified interpreter, retain actual output artifacts and compare recorded observations using cross_host_regression.py. Existing independent release gates remain unchanged.

## Installed-host delivery regression

Follow references/host-delivery-qualification.md on the exact installed build. Confirm generic acknowledgement is blocked, the exact subsequent reply is required, reconciliation gates run, and the final artifact is receipt-bound. CI synthetic runs do not qualify desktop hosts.

## QA/debug smoke

Follow references/debug-qa.md. Verify absent trace stays unknown, actual report binding can be checked, altered artifact fails, ZIP excludes raw private fields, issue drafts remain not_sent, and recorded cross-host comparison does not imply actual acceptance.

## Runtime recovery and cross-format delivery

Follow references/host-delivery-qualification.md. Verify actual interpreter discovery, approval-controlled setup and requalification; blocked fallback must not contain a thesis or scenarios. Reopen selected qualified exhibits across formats and detect modified artifacts. Synthetic tests do not qualify actual installed hosts.

## Reproducibility and measured coverage

Run scripts/local_regression.py in both supported Python environments using fresh external output directories. Inspect the five-format repeat-render hashes, expanded trust coverage and gap inventory, performance budget and sanitized CI evidence. Run the opt-in Windows/Linux portability matrix separately. Release remains blocked until the production thresholds and external qualification requirements actually pass.

## Security and release qualification

Verify wheel inventory hash mismatches, dependency and audit completeness, review-key substitution, bounded staging archives, separate runtime constraints, recomputed dual-Python evidence, version drift, numeric overflow and read-only repository inventory. Manual staging remains disabled unless repository privacy and environment protections are confirmed by the owner.
