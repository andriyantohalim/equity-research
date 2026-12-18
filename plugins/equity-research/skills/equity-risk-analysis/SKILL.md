---
name: equity-risk-analysis
description: Identify and prioritize financial, competitive, valuation, market, operational and regulatory equity risks.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity risk analysis

Use validated snapshot, filings and valuation scenarios. Inspect liquidity, debt maturities, refinancing, dilution, concentration, governance, competition, regulation, operations, FX, cyclicality and valuation compression.
For each material risk record stable ID, source IDs, mechanism, horizon, qualitative likelihood and impact, monitoring metric, mitigation and observable thesis invalidation condition. Unknown is preferable to invented probabilities. Distinguish documented facts from hypothetical scenarios. Stress valuation assumptions with equity-valuation; avoid double counting correlated risks.
Return prioritized risk register, strongest counterarguments, stress results and whether an unresolved material issue prevents a defensible rating. No standalone rating or trade execution.

For dividend payers incorporate sourced dividend coverage, financing/capex risks, payout pressure, liquidity and sector-specific capital adequacy from equity-dividend-analysis. Distinguish hypothetical stress from confirmed cuts, avoid fabricated probabilities, and flag unresolved material concerns before rating.

Review applicable Altman distress, Piotroski component weaknesses, Beneish elevated screens and cash-flow accruals from equity-financial-health-analysis in their historical calibration and issuer context. Investigate source filings, refinancing and accounting changes; an elevated screen does not establish fraud or bankruptcy. Material unresolved concerns require the existing fail-closed policy.

Use material industry and macro findings to identify company-specific downside mechanisms, leading indicators and invalidation triggers. Do not count overlapping risks twice; disclose material evidence gaps and send unresolved concerns to review.

Integrate material advanced-analysis risks (cash deployment, financing, capital-cost spread, growth quality, valuation and factors, bank capital/funding, REIT distribution/refinancing, conditional Monte Carlo). Distinguish assumptions from observations, avoid false confidence and duplicate evidence; flag unresolved material concerns.

For integrated v2 research, use canonical section_id risk and the qualitative handoff described in research-contract.md. Missing evidence remains unavailable or partial; never invent findings to satisfy a contract.

Incorporate material transaction leverage, integration, disposal, workforce and execution risks from equity-corporate-event-analysis; avoid duplication and flag unavailable inputs.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command risk` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Drawdown and 20-session annualized volatility are primary; use --command technical --chart volume when volume context matters. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
