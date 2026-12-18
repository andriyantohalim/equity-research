---
name: risk-reward-analysis
description: Surface source-linked quantitative warning flags and fundamental strengths without overriding risk or publication gates.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Risk and reward
Run python scripts/risk_reward.py --input research.json --out flags.json after validation. Read ../../references/quantitative-methodology.md. Show all material flags, their thresholds, sources, period and contradictory indicators, plus missing coverage. No flags does not mean safe. Review risk severity, likelihood, catalysts and monitoring using equity-risk-analysis; distinguish observed financial strengths from forecast upside. Generic thresholds are heuristics; do not treat them as industry norms. Feed findings into thesis and scenarios before independent review. No rating override.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart the flagged risk or reward indicators with their thresholds from the deterministic flag output; no entry/exit levels. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
