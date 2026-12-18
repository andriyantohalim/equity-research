---
name: investment-thesis-analysis
description: Synthesize evidence into a balanced research thesis, counter-thesis and conditional scenarios without investment recommendations.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# investment thesis analysis

Balanced thesis and scenarios require the advanced profile and actual scope-bound acknowledgement per references/research-configuration.md. If unavailable, provide standard factual findings without a thesis.

Read ../../references/research-contract.md and ../../references/investment-rating.md. Use one verified security, date and currency.
1. Require validated fundamental, business, technical, valuation, news, sentiment and risk findings; macro may be unavailable with explanation. Distinguish fact, assumption, estimate and opinion.
2. Generate separate bullish and bearish considerations, each with originating skill, source IDs and rationale. Present strongest counter-thesis, catalysts and observable invalidation conditions. Do not count arguments as votes or double count news and sentiment.
3. Use equity-valuation to produce explicit bear/base/bull forecasts and values with traceable drivers. Do not invent targets or probabilities. If the valuation method is unsuitable, return qualitative thesis and NO_RATING.
4. Populate investment_thesis per ../../schemas/investment-thesis.schema.json. Default 12-month fundamental research; valuation gap is not a predicted holding-period return. Run from package root:
    python3 scripts/thesis.py --input research.json --out thesis.json
5. Run evidence review and rerun thesis.py for conditional scenario diagnostics only. The official runtime cannot generate a candidate or final investment rating; retain NO_RATING even with a matching signed ledger.
6. Hand off the balanced thesis, counter-thesis, assumptions and conditional valuation gaps to the canonical report. Include evidence limitations and no action conclusion. No personalized advice, position sizing or trade execution.

## Distribution restriction
The official plugin is research-only: NO_RATING is the only permitted rating field. No provisional or final investment rating, implicit recommendation, personalized advice or trading instruction is permitted. Apply equity-regulatory-guardrails before every response, including targeted work and follow-ups. Independent review checks evidence and balance, not regulatory approval. If unavailable, provide only supported factual or conditional analysis.

## Dividend assessment
Include sourced dividend analysis or explicitly unavailable coverage in comprehensive research. For dividend payloads record equity-dividend-analysis coverage and material bullish/bearish evidence; include sustainable income, cut risk and reinvestment as applicable. Do not penalize verified non-payers or double-count capital distributions. The existing DCF price gap and rating gates remain unchanged; DDM and yield are supplemental estimates, not predicted total returns.

Use source-linked competitive coverage and evidence in thesis/counter-thesis and scenario drivers. Never mechanically convert relative ranks, SWOT or moat labels to ratings.

For comprehensive research include financial health and earnings-quality coverage and source-linked material considerations. Do not turn Altman, Piotroski or Beneish scores into an investment rating or double-count overlapping fundamentals. Unsupported sectors and missing fields are disclosed; material concerns require independent resolution under existing policy.

For comprehensive ratings require sourced equity-industry-analysis coverage, a separate industry section and observed industry workflow stage. Carry material industry drivers and contrary evidence into thesis, counter-thesis, scenario assumptions and invalidation triggers. Missing material evidence prevents a supported rating; do not substitute macro commentary or peer rankings. Macro coverage remains materiality-driven and may be unavailable with documented limitations under existing policy.

For supplied advanced_analysis features include exact skill coverage with sourced summary and material considerations. Do not convert economic profit, historical percentiles, factors, sector diagnostics or conditional simulation into a rating. Preserve industry coverage, evidence receipts, observed workflow, signed review and DCF policy.

## Required runtime and scope gate (M87–M96)
Before direct or delegated analytical work execute the installed scripts/runtime_bootstrap.py; do not stop on default Python 3.9. Reuse persistent user-local runtime state; obtain explicit approval before provisioning. If blocked, do not generate a thesis, counter-thesis, conditional valuation, scenarios or Monte Carlo even after acknowledgement. Return only verified structured factual Markdown or equivalent neutral chat. For configured advanced output preserve actual exact subsequent acknowledgement and use the qualified host-facing report path. Legacy diagnostic scripts are not permission to bypass this scope or to claim host acceptance. No independent source review or authenticated consent is implied by local receipts.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command valuation` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Conditional scenario values may be charted as estimates; never chart ratings, buy/sell signals or target prices. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
