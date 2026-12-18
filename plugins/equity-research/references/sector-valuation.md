# Supplementary sector valuation (exploratory)

Use scripts/sector_valuation.py --snapshot research.json --assumptions assumptions.json --out sector-estimate.json. Assumptions: as_of, currency, source_ids, rationale, method, inputs. All rates decimal, amounts absolute, shares compatible with issuer. No automatic industry suitability or source truth claim.

- fcfe: flows (aggregate equity cash flow, 1–10 years), cost_of_equity, terminal_growth, shares. Reconcile financing and debt changes in FCFE.
- ddm: dividends (aggregate common distributions), cost_of_equity, terminal_growth, shares. Justify sustainable payout and growth.
- residual_income: opening_common_equity, years (net_income_common and dividends_common per year), cost_of_equity, terminal_growth, shares. Assumes clean surplus, no unexplained issuance/OCI; review bank regulatory capital and sustainable ROE.
- affo_multiple: annual_affo, benchmark_multiple, shares. Verify reconciliation and comparable AFFO definition.
- nav: asset_values (non-overlapping market valuations), liabilities, other_claims, shares. Verify appraisals and all claims.
- sotp: segments (name and enterprise_value), cash, debt, other_claims, corporate_cost_pv, shares. No double counting corporate costs or assets.

Use figures only as explicitly sourced estimates in detailed research. Not automatically integrated into the canonical DCF scenario values or final rating. The operating-company FCFF gate remains unchanged; banks, insurers, REITs and other unsupported methods still produce NO_RATING. Separate method-specific publication policies, sector-specific financial data and reviewed benchmark cases are required before enabling them.
