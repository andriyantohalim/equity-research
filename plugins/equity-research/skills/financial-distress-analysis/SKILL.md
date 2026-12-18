---
name: financial-distress-analysis
description: Screen corporate bankruptcy and financial distress with Altman Z variants, Ohlson O and sourced liquidity and leverage measures.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Financial distress
Read ../../references/quantitative-methodology.md. Resolve security, obtain and validate the same point-in-time snapshot. Select analytics_profile using sourced business classification; do not infer from ticker. Run python scripts/financial_distress.py --input research.json --out distress.json from the package root. Report each annual value, variant, component, missing input, classification, and source; inspect deteriorating trends and conflicting signals. For Ohlson use original definition of funds from operations (not automatically CFO or REIT FFO) and the GNP price index (1968=100) with absolute USD assets. Missing inputs block the score; no calibrated default probability claim. For banks and insurers use sourced regulatory capital, liquidity, asset quality and solvency instead. Examine debt maturity, covenant headroom, refinancing, cash runway and going-concern disclosures. Feed material results to risk, thesis, scenarios and valuation as sourced estimates. Never create or override ratings. References: Altman (1968), Financial Ratios, Discriminant Analysis and the Prediction of Corporate Bankruptcy; Altman (2000), Predicting Financial Distress of Companies; Ohlson (1980), Financial Ratios and the Probabilistic Prediction of Bankruptcy.

The supplementary rounded-coefficient Zmijewski X-score is a directional screen using ROA, leverage and current ratio; report as exploratory, not a calibrated default probability.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart distress-score history or scenario thresholds from the calculated output; screens are not default probabilities or allegations. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
