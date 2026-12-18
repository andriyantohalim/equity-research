# Driver-based FCFF and WACC

Run scripts/forecasting.py --snapshot research.json --assumptions forecast-assumptions.json --out forecast.json. Assumptions contain as_of and currency matching the snapshot; cost_of_capital and forecast each contain source_ids, rationale and inputs.

Cost inputs: market_equity, market_debt, risk_free, beta, equity_risk_premium, pre_tax_debt_cost, tax_rate (decimal rates). Forecast inputs: revenue, noncash_working_capital, years (1–10 objects, each revenue_growth, ebit_margin, tax_rate, da_pct_revenue, capex_pct_revenue, noncash_wc_pct_revenue). Monetary quantities use the snapshot currency and absolute units. Tax on negative EBIT is zero rather than inventing a tax benefit; no automatic tax loss carryforwards. WACC assumes fixed current market weights, not a dynamic capital structure.

Output is exploratory. Use the calculated flows and WACC to populate explicit reviewed FCFF DCF scenarios with separate assumptions and source IDs; do not mutate an approved snapshot. The existing FCFF policy and signed publication gate still apply. Verify original sources and method suitability. No new rating authority.
