---
name: equity-screener
description: Translate natural-language equity screening criteria into deterministic filters over an explicitly supplied and validated universe.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Equity screening
Define universe and as-of date; acquire compatible sourced snapshots. Translate constraints into a JSON array of metric, op (lt,lte,gt,gte,eq), value. Supported metrics: revenue_growth, operating_margin, roic, fcf_margin, pe, ev_ebitda, piotroski. Fractions for growth and margins; ratios as multiples. Run scripts/equity_screener.py --universe a.json b.json --filters filters.json --sort-by roic --out screen.json (use --ascending when needed). Explain universe, filter rules, exclusions and missing coverage. Do not describe a supplied sample as a complete market scan. Separate sector comparability and research conclusions; no trades or ratings.

Require user-defined objective filters and sort metrics. Do not invent a composite attractiveness rank or convert results into stock picks, recommendations or suitability judgments. Apply equity-regulatory-guardrails before output.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart a comparable metric across screened names from sourced observations only; describe differences, never rank as advice. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
