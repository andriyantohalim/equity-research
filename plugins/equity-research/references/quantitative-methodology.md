# Quantitative analytics contract

Use annual comparable consolidated financial statements in absolute reporting-currency units. Never treat missing inputs as zero. Additional financial fields are optional; collect and verify each against a filing, using source_id and supporting_source_ids for the exact period. Restated inputs must be available at the snapshot cutoff. Historical equity values require point-in-time market cap, not today's price multiplied by old shares. A model output is a screening estimate, not a rating, proof of fraud or probability guarantee.

Use the portable Python scripts from the package root. Each writes a separate JSON result and preserves the original snapshot. Run only after structural and source validation; passing structural validation does not verify the source. Use null for unavailable ratios and disclose why. Do not use ordinary corporate distress or accrual models for banks, insurers or funds. Do not average incomparable model variants or allow a strong score to conceal a serious individual risk. Do not alter publication policy, signed review or NO_RATING restrictions.

Optional annual fields (absolute monetary values unless noted): retained_earnings, market_cap_at_period_end, long_term_debt, shares_issued (gross newly issued shares in the period, not outstanding or diluted weighted average), receivables, ppe_net, depreciation, sga, interest_expense (positive), ebitda. Market cap requires an explicit period-end market observation with a supporting source; do not infer it from a current quote. Optional security.analytics_profile: public_manufacturing, private_manufacturing, nonmanufacturing, financial, fund, unknown; source the applicability rationale via supporting sources and narrative. Unknown profiles block sector-sensitive scores.

Additional model-specific inputs: income_continuing_operations; funds_from_operations_ohlson (original accounting definition); gnp_price_index_1968 (index normalized to 1968=100). Require explicit source and units.

### Additional academic models
- Sloan balance-sheet accruals use current assets, cash, current liabilities, current portion of debt, income taxes payable, depreciation and amortization, and average assets. Separate cash-flow accrual proxy.
- Dechow et al. (2011) Model 1 and Mohanram (2005) accept sourced derived inputs; no automatic provider mapping or industry universe is bundled. Zmijewski uses rounded coefficients. Merton requires independently estimated asset value and asset volatility. Never substitute equity volatility.
- Piotroski leverage and turnover use average assets, ROA uses beginning assets. See https://www.anderson.ucla.edu/documents/sites/about/clubs/asam/F-Score.pdf. Ohlson uses assets in dollars and GNP index base 100 in 1968. Source dates and accounting definitions must be verified.
- Diagnostic dimension percentages reflect the share of explicitly documented binary checks passed, not investment attractiveness; unavailable or inapplicable checks do not create zero scores. Valuation and momentum remain separate sourced measures and peer percentiles, not blended into a rating. No claim of replicating a commercial platform.

Dividend metrics and income checks use the canonical dividend_analysis capital rows and dividend_metrics.py; see dividend-methodology.md. Do not create duplicate dividend datasets or skills.
