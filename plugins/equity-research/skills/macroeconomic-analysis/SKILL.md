---
name: macroeconomic-analysis
description: Assess only material macroeconomic drivers and their transmission to company cash flows, risks and valuation.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Company-specific macroeconomic analysis

Read ../../references/macroeconomic-methodology.md. Identify issuer geographic, currency, financing and demand exposures and horizon. Select only material rates, inflation, growth, FX, commodity prices, credit or government policy (tax, tariffs and trade restrictions). Use dated official central bank, statistics agency and regulator releases; observe point-in-time availability and revisions.
For each relevant factor record source, observation/date, direction, transmission mechanism, lag, affected financial metric, materiality and counterevidence. Quantify only when supported; distinguish facts, assumptions and expectations. Return a compact sourced exposure matrix, scenario implications, catalysts and limitations. Expand only for material macro sensitivity; avoid generic global economic reports. Explain exclusions and mark missing material evidence partial or blocked. Flag unresolved material risks for valuation/thesis review. No standalone rating.

## US economic dashboard
Read ../../references/economic-indicators.md. For broad macro requests cover Fed target range and statement, 2Y/10Y yields and curve, CPI/core CPI/PCE/core PCE/PPI, payrolls, unemployment, wage growth, initial and continuing jobless claims and four-week claims average, GDP, PMI, retail sales, confidence, oil, gas, USD, VIX and credit spreads. For single equities select material exposures only; document exclusions. For each show observation period, release timestamp, unit, prior comparable value (identify revisions), actual, pre-release consensus when independently sourced, actual minus consensus (same basis), direction and source. Missing consensus is unavailable, not zero. Compare policy action against expectations and distinguish guidance, growth and inflation shocks. Use the market-regime-analysis skill for empirical association, never a universal bullish/bearish mapping. No separate rating.

For integrated v2 research store verified numeric inputs in optional macro_observations with unit, geography, period, availability date, kind and source IDs. Actual and forecast rows must remain distinct.

For integrated v2 research, use canonical section_id macro and the qualitative handoff described in research-contract.md. Missing evidence remains unavailable or partial; never invent findings to satisfy a contract.

Use the detailed macro-data and event-calendar sidecars for their dedicated analyses; optional canonical events and macro_observations are source-linked summaries, not replacements for point-in-time sidecar contracts or empirical calculations. Preserve the same definitions and source evidence when summarizing.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command macro` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Only indicators with identical units share one axis; keep observation dates and source IDs in the caption. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
