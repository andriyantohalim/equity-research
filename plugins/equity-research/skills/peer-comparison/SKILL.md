---
name: peer-comparison
description: Compare explicitly selected peers on compatible valuation and fundamental measures and descriptive percentile ranks.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Peer comparison
Use business-analysis to justify economic comparability first. Acquire and validate each snapshot with compatible as-of date, currency, accounting basis and financial period. Use scripts/comparables.py for valuation benchmarks and scripts/peer_comparison.py --subject research.json --peers peer1.json peer2.json peer3.json --out peer-ranks.json for descriptive ranks. Report sample size, exclusions and source links; three peers minimum per metric, not a representative industry distribution. Lower multiples do not automatically imply attractive valuation. Do not use rank to override rating policy.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command competitive` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Use the peer bar chart only for the same period and basis; do not mix bases in one axis. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
