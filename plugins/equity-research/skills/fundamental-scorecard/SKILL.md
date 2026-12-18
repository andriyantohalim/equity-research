---
name: fundamental-scorecard
description: Compute transparent fundamental strength checks and coverage-aware Piotroski F-score; explain independent research dimensions.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Fundamental scorecard
Read ../../references/quantitative-methodology.md. Run python scripts/fundamental_scorecard.py --input research.json --out scorecard.json after validating the snapshot. Report the nine checks and exact known count. A partial score is not a complete F-score. Gross shares_issued is the number of newly issued shares during the fiscal year (not ending outstanding shares or net dilution); source actual issuance and do not infer it from weighted diluted shares. Use comparable annual periods and beginning assets for ROA and average assets for leverage and turnover, including the third year. Do not assign a composite rating or treat non-dividend payers as deficient. For other dimensions show sourced valuation, growth, dividend, momentum and capital efficiency measures separately, with benchmark methodology and coverage; do not invent peer percentiles. Reference: Piotroski (2000), Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers.

For low book-to-market growth companies, use scripts/academic_models.py --input research.json --assumptions model.json --out growth-score.json with method "mohanram", as_of, source_ids, basis_note, metrics and medians (roa, cash_roa, roa_variance, sales_growth_variance, rd_intensity, capex_intensity, advertising_intensity). Source contemporaneous industry medians among low book-to-market firms and original comparable history/asset definitions (Mohanram 2005); no arbitrary medians. If cohort data unavailable do not compute the score.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart component scores or the score trend from the deterministic output; label the scale and avoid presenting a score as a rating. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
