---
name: equity-data-validation
description: Validate equity research data, source provenance, point-in-time availability, financial periods, OHLCV and accounting consistency before calculations or publication.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity data validation

## Inputs
Read ../../references/research-contract.md and ../../schemas/research.schema.json. Use the research.json from acquisition, or request missing input. Run from package root:
    python scripts/research.py validate --input research.json --out validation.json

## Gate
- Confirm issuer, security, exchange, currency and analysis date. Resolve conflicts before proceeding.
- Verify citations against primary evidence; automated URL syntax checks do not prove a source supports a claim.
- Check unique source IDs, retrieval dates, financial period ends and filing availability; reject data from after the analysis date. Preserve restatements and historical availability.
- Validate numeric finiteness, units, currency, accounting basis, duplicate periods and OHLCV inequalities; confirm chronological order and consistent adjustment basis. Missing values remain null.
- Reconcile assets = liabilities + equity when all are present, using the stated tolerance and investigating discrepancies. Verify capex sign, share-count basis and cash-flow conventions. Do not equate EBITDA with operating cash flow.
- Identify stale prices versus trading calendar, insufficient history, missing comparables, non-comparable periods and unsupported metrics. Review FX conversion or segregate different currencies. Do not assume weekend/holiday gaps are missing sessions.
- Report errors and warnings separately. A structural error blocks calculations and publication until corrected. Warnings limit affected outputs; do not silently replace missing values. A pass certifies structural checks only, not source authenticity.
- If runtime unavailable, explicitly record manual checks and execution limitation; never invent a validation file or report automated pass.

## Output
Return status (pass / partial / blocked), error and warning lists, coverage, source review notes and permissible next steps. Re-run after changes to inputs. No financial advice or trade execution.

For full publication, enforce the stronger data and exchange-session checks via equity-research-guardrails. Record verified comparable US GAAP periods, 252 consecutive completed sessions and corporate actions; do not fabricate interim data or fill missing sessions. Unsupported split history remains partial until a separate adjusted series is supported.

## Dividend validation
Validate optional dividend_analysis with the research CLI (see ../../references/dividend-methodology.md). Check known source IDs, point-in-time availability, currency/share class, split basis, complete history windows, nonduplicate regular/special ex-dates, comparable period cash flows and current common shares. Reject invalid DDM and unsupported sector stress. Structural validation does not certify history completeness, source accuracy or dividend safety.

When competitive_analysis is present, validate peer identities/purposes, observations (source, as-of, exact comparable basis, currency, scope, finite values, no duplicate), and qualitative strategy. Treat unknown or incomparable data as unavailable, never zero; verify original evidence and normalization separately.

## Financial health validation
Validate optional financial_health inputs with the research CLI; check sector, currency, nonoverlapping comparable periods, as-of availability, known source IDs, balance-sheet reconciliation, overlapping canonical financial metrics, fiscal-end equity value date and equity offering boolean. See ../../references/financial-health-methodology.md. Unknown inputs and unsupported sectors do not produce a numerical score; source truth requires independent verification.

## Advanced diagnostics
Validate advanced_analysis via canonical CLI; reject unknown fields, inconsistent sectors, wrong currency, invalid dates or availability, duplicate or incomparable rows, canonical financial mismatches, invalid growth/AFFO bridges, sparse or stale factor rankings and invalid simulation ranges. Sparse evidence produces unavailable metrics rather than false rank. Reconcile source definitions independently; structural validation does not verify actual market observation or regulatory compliance.

## Macro and calendars
Validate macro and event sidecars using scripts/macro_data.py and scripts/economic_calendar.py; confirm the same cutoff as the research snapshot, original vintage, release and consensus availability, comparable units, actual source and authorized market-session data. Use the correlation/event/regime CLIs only with validated sourced inputs. Sidecar validation does not certify source truth; no unsupported conclusions. Keep source IDs and material findings in the canonical snapshot before review. No publication-gate changes.

For a material-input quality receipt, run `python scripts/data_quality.py --input research.json --out quality.json`. Resolve structural failures before analysis. The receipt binds values to known source metadata and records row-level provenance, not independent evidence verification or a publication pass. Verify currency units, corporate actions, source accuracy and period comparability separately.

Apply acquisition_qualification.reconcile to explicit fiscal intervals and source rounding units; never sum cumulative quarters or manufacture period dates. Apply acquisition_qualification.market against sourced exchange-session expectations and provider price/volume basis. A candidate is not independent verification; missing metadata restricts technical analysis. Use 252+252 warm-up sessions for full technical scope, 252 only for a 252-session acquisition-only request.
