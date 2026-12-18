---
name: financial-trend-analysis
description: Analyze annual revenue, earnings, margins, cash conversion, capital efficiency and multi-year growth trends.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Financial trends
Read ../../references/quantitative-methodology.md. Run python scripts/financial_trends.py --input research.json --out trends.json. Show five to ten years where available, comparable annual periods, revenue and earnings growth, margins, free cash flow, ROIC approximation and dilution. Separate structural versus cyclical changes and reconcile nonrecurring items. Do not calculate CAGR across missing years or negative endpoints; show changes in absolute amounts instead. Compare ROIC to WACC only with sourced, compatible dates and definitions; do not estimate an undocumented WACC. Explain trend changes and implications for forecast assumptions, risk and thesis.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command fundamentals` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Reported annual earnings, cash flow and margin trends come from the validated snapshot. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
