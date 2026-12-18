---
name: analyst-consensus-analysis
description: Assess sourced analyst estimate dispersion, revisions, target ranges and management guidance without standalone ratings.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Analyst consensus
Resolve security and validate sources. If individual licensed observations are available, write an array with observed_on, forecast_period_end, metric (eps, revenue, price_target), currency, basis, estimates (one per distinct analyst), source_ids from research.json. Run python scripts/analyst_consensus.py --input research.json --observations consensus.json --out consensus-result.json. Do not reconstruct individual estimates from aggregate summaries; if only aggregates exist, cite them as sourced facts and mark unavailable dispersion. Compare same target horizon and accounting basis, and distinguish changing analyst coverage from revisions. Compare management guidance, historical forecast errors where actually available, rating distribution and sample count. No independent recommendation or implied expected return.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command earnings` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Use --command earnings when the snapshot carries earnings_consensus; otherwise chart verified individual estimates only per the reference. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
