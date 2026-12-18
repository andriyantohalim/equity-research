---
name: earnings-quality-analysis
description: Evaluate accounting and cash-flow quality using Beneish M-score, cash-flow accruals and source-backed accounting review.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Earnings quality
Read ../../references/quantitative-methodology.md and validate the point-in-time snapshot. Run python scripts/earnings_quality.py --input research.json --out earnings-quality.json. Use consecutive comparable annual data, all eight Beneish variables, income from continuing operations for TATA and positive depreciation and SG&A expense conventions. Do not fill missing fields or apply the score to banks/insurers/funds. Show components, source IDs, trend and any unavailable fields. A score above -2.22 is a commonly used screening flag, not a finding of manipulation. Assess cash conversion, accrual trends (cash-flow-based proxy, not original Sloan balance-sheet formula), working capital, restatements, audit opinions and unusual items. Feed material concerns into risk, thesis and scenario assumptions without assigning ratings. Reference: Beneish (1999), The Detection of Earnings Manipulation; Sloan (1996), Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?

When complete balance-sheet inputs exist, report Sloan accruals separately using changes in current assets, cash, current liabilities, current debt, income taxes payable, and depreciation/amortization over average assets. For Dechow Model 1 use scripts/academic_models.py --input research.json --assumptions model.json --out model-result.json with method "dechow", as_of, source_ids, basis_note and explicitly sourced components: rsst_accruals, change_receivables, change_inventory, soft_assets, change_cash_sales, change_roa, issuance (0/1). Verify original Dechow et al. (2011) definitions, including average assets, cash sales and actual debt/equity issuance. Missing inputs are not zero; F-score relative to original 0.0037 baseline is not a current fraud probability.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart accrual, cash conversion or earnings-quality series from the deterministic output with matching periods and units. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
