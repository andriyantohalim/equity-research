---
name: equity-valuation
description: Estimate equity value using auditable DCF, reverse DCF, comparable multiples, bull/base/bear scenarios and sensitivity analysis; use for valuation, not trade execution.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity valuation

## Inputs and gating
Require verified security, validated financial and market inputs, valuation date, currency, diluted shares and explicit assumptions. Read ../../references/research-contract.md. Avoid FCFF DCF for banks/insurers without a justified alternative; do not force a valuation on negative/unstable cash flows. No stale or incompatible peer metrics.

## Method
1. Select valuation methods based on economics and data. Explain applicability; use relevant peer multiples or asset/dividend methods as appropriate rather than averaging incompatible methods.
2. For FCFF DCF forecast explicit annual free cash flow to firm: EBIT*(1-tax)+D&A-capex-change in noncash working capital. Do not substitute CFO-capex without reconciliation. Use end-year discounting; derive WACC from market-value capital weights, sourced risk-free rate/beta/equity premium and after-tax debt cost or state a justified WACC assumption.
3. Model terminal value using perpetual growth only when WACC > growth; use a defensible mature growth rate. Bridge EV to equity with cash, debt and explicitly disclose other claims/non-operating assets; use compatible diluted shares. State whether cash/debt includes leases or restricted cash. Do not pretend the simplified bridge covers minority interests or preferred equity.
4. Construct bull/base/bear independent assumptions and drivers; do not use arbitrary multipliers as forecasts. Show WACC/growth sensitivity, clearly distinguish invalid combinations. Reverse DCF solves the implied perpetual growth conditional on the stated explicit forecasts; label it as implied terminal growth, not forecast growth. Do not present an infeasible root as a result.
5. For peers use synchronized price date, compatible earnings basis and periods, and exclude nonmeaningful negative denominators; disclose selection bias and range. A P/E estimate applies to EPS; EV/EBITDA requires an enterprise-to-equity bridge.
6. Populate valuation scenarios in research.json (contract). Run:
    python scripts/research.py valuation --input research.json --out valuation.json
   Use output values; never invent computed metrics or claim execution without results. If missing inputs or inappropriate method, report not determinable and explain.
7. Discuss upside/downside versus a verified reference price only when date and currency match. Estimates are not predictions; do not give personalized recommendations.

## Output
Assumption table with provenance, scenario values, sensitivity grid, reverse DCF if feasible, comparable valuation if available, limitations and risks. Separate facts, assumptions and estimates; no trade execution.

## Mandatory valuation evidence for full research
Read ../../references/valuation-evidence.md. Provide dated observed market capitalization and market EV separately from DCF-implied enterprise value. Compute P/E, EV/EBITDA, EV/revenue, P/B, P/S, P/FCF with stated FY/TTM basis when meaningful. Use explicit market_valuation inputs and sourced relative_valuation benchmark assumptions; never infer current shares from weighted-average historical shares. Report missing metrics as unavailable and explain. Run python3 scripts/research.py valuation-metrics --input research.json --out valuation-metrics.json. Include FCFF forecasts, discount factors, PV of explicit flows, undiscounted and discounted terminal value, WACC, terminal growth, EV-to-equity bridge, per-share fair value, implied terminal growth (reverse DCF), sensitivity and peer-multiple estimates with sources. No unsupported alternative valuation or implicit benchmark average. Preserve the existing reviewed DCF rating policy.

For a final rating use the sector and plausibility gates in ../../references/guardrail-valuation.md. Provide issuer classification, sourced WACC/growth/forecast and equity-bridge assumptions, comparable scenarios and sensitivity rationale. Policy limits are conservative heuristics; unsuitable sectors or inputs yield NO_RATING.

For driver-based FCFF and WACC, use scripts/forecasting.py with sourced assumptions as described in ../../references/forecasting.md. The outputs are exploratory and must be incorporated into a new reviewed snapshot before publication.

For comparable analysis use scripts/comparables.py --subject research.json --peers peer1.json peer2.json peer3.json --method ev_ebitda --out peers.json. Require at least three meaningful, synchronized peers with matching currency and period; independently justify economic comparability. The module also exposes implied_growth for constant explicit-period FCFF growth given observed EV, fixed WACC and terminal growth; it is not a prediction. Results are exploratory until sourced and reviewed.

For supported exploratory alternative methods see ../../references/sector-valuation.md and scripts/sector_valuation.py. Provide applicability rationale and verified inputs; no automatic sector rating or blending. Keep existing FCFF publication guardrails intact.

## Supplemental dividend discount valuation
For evidenced regular dividend payers, coordinate equity-dividend-analysis and references/dividend-methodology.md. Use the dividends CLI for Gordon or explicit multi-stage DDM and sensitivity with cost of equity (not WACC), supported dividends and sustainable terminal growth. Report separately from DCF/EV; DDM does not determine a rating or substitute for mandatory DCF inputs. Never force DDM for non-payers or unstable policies.

## Industry-linked assumptions
For comprehensive research use evidence from equity-industry-analysis and macroeconomic-analysis as applicable. Link material demand, pricing, capacity, cycle and structural trends to source-linked bear/base/bull revenue, margin, capex and working capital assumptions. Explain departures from industry growth using issuer-specific evidence; never mechanically equate industry and company growth. Flag unavailable material inputs and avoid unsupported forecasts. Use existing DCF methodology, no separate rating or valuation engine.

Use equity-historical-valuation-analysis for dated comparable multiples, equity-economic-profit-analysis for sourced capital-cost spreads, optional equity-monte-carlo-valuation for bounded sensitivity to base FCFF assumptions. For banks/REITs use sector_valuation.py and dedicated skills; no ordinary FCFF rating. Historical ranks and simulated percentiles are not intrinsic value or actual return probabilities.

## Research-only scenarios
Invite user-defined or editable assumptions; distinguish user-specified, third-party and AI-estimated assumptions and sources. Label every fair-value figure as conditional model output, not a target price or expected return. Do not turn a valuation gap or scenario into advice or an action. Apply equity-regulatory-guardrails before output.

For each scenario explicitly identify whether assumptions are user-specified, attributed third-party inputs or researcher estimates. If provenance is unavailable, label it unknown and avoid representing the result as independently verified. Prefer sensitivity ranges over a single implied future price; do not predict a realized return.

Use corporate-event impacts only as explicit source-linked scenario assumptions after confirming transaction status, accounting and timing. Do not automatically change FCFF, shares or net debt. Cancelled or disputed events are not realized.

Use dated_evidence.valuation_requirements before abandoning valuation. Conditional DCF does not require a current market price, but does require explicit forecast, discount and dated equity-bridge evidence. Check issuer and regulator/exchange filing archives for newer annual/interim disclosures available at the historical cutoff; use dated_evidence.latest_filing on observed candidates. Never treat a future filing as pre-cutoff evidence or substitute diluted weighted-average shares for actual outstanding shares in market capitalization.

For three conditional FCFF scenarios use conditional_scenarios.build with sourced starting revenue, working capital, explicit annual growth/margin/tax/D&A/capex/working-capital assumptions, discount and terminal rates and dated equity bridge. Distinguish assumptions from facts. The output includes the new canonical DCF rows and deterministic forecasts/sensitivities; review the new snapshot again. A missing quote alone is not a DCF blocker. No rating or price-target recommendation.

## Required runtime and scope gate (M87–M96)
Before direct or delegated analytical work execute the installed scripts/runtime_bootstrap.py; do not stop on default Python 3.9. Reuse persistent user-local runtime state; obtain explicit approval before provisioning. If blocked, do not generate a thesis, counter-thesis, conditional valuation, scenarios or Monte Carlo even after acknowledgement. Return only verified structured factual Markdown or equivalent neutral chat. For configured advanced output preserve actual exact subsequent acknowledgement and use the qualified host-facing report path. Legacy diagnostic scripts are not permission to bypass this scope or to claim host acceptance. No independent source review or authenticated consent is implied by local receipts.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command valuation` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Scenario value per share and the base-case FCFF forecast are researcher estimates, not targets or expected returns. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
