---
name: fundamental-analysis
description: Perform sourced fundamental equity analysis of a listed company's business, financials, valuation, risks, and assumptions. Use for company research or investment due diligence, not trade execution or personalized financial advice.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Fundamental analysis

Use a disciplined, evidence-based process. The result is research for the user to interpret, not a buy/sell recommendation or trade instruction.

## Inputs

Establish the security and reporting basis before analyzing:

1. Confirm the issuer, listed ticker, exchange, share class, and reporting currency.
2. Ask for or identify the analysis date and intended horizon only when they materially affect the work.
3. Prefer the issuer's latest annual report, interim report, investor presentations, regulatory filings, and official exchange disclosures.
4. Use reputable independent sources for corroboration. Label secondary sources and their publication or access dates.
5. Never infer an exchange listing, share count, price, filing period, accounting policy, forecast, or citation that the evidence does not support.

## Analysis sequence

### 1. Business and competitive position

- Explain what the company sells, who pays, its customer and geographic mix, and how it earns revenue.
- Identify business segments, key brands or products, distribution channels, and principal competitors.
- Assess durable advantages and vulnerabilities: scale, network effects, switching costs, pricing power, regulation, technology, and management execution.
- Separate facts, management claims, analyst-style assumptions, and opinion. Cite the source and date for material facts.

### 2. Industry and market context

- Describe the industry's structure, economics, cyclicality, growth drivers, and principal risks.
- Explain relevant market or regulatory changes only from sourced evidence.
- Identify where the company's performance is likely to be sensitive to macroeconomic variables such as interest rates, commodity prices, currency, inflation, or demand.

### 3. Financial history

For at least three to five comparable reported periods where available, analyze:

- Revenue growth and mix
- Gross margin, operating margin, and net margin
- Return on invested capital and, when relevant, return on equity
- Operating cash flow and free cash flow
- Working capital, inventory, receivables, payables, and capital intensity
- Debt, leverage, liquidity, maturities, covenants, and refinancing risk
- Dilution, share count, dividends, buybacks, and capital allocation

Do not mix reported, adjusted, and normalized measures without defining and reconciling them. State the accounting standard and reporting period used. Explain unusual items or restatements rather than hiding them in adjusted totals.

### 4. Quality of earnings and balance sheet

- Compare recurring earnings with operating and free cash flow.
- Inspect accruals, working-capital changes, asset write-downs, goodwill and intangible assets, pension or lease obligations, and off-balance-sheet commitments.
- Identify related-party transactions, audit qualifications, going-concern warnings, litigation, concentration, insider ownership changes, or governance concerns when relevant and sourced.
- Do not claim fraud or accounting impropriety without direct evidence.

### 5. Forward view

- Build an explicit scenario set only when enough evidence is available: a base case, upside case, and downside case.
- Distinguish sourced estimates from analytical assumptions. Show the key drivers, units, time period, and sensitivity.
- State how forecast changes affect revenue, margins, cash conversion, capital expenditure, leverage, and valuation.
- Avoid false precision. If inputs are unavailable or uncertain, give a range or state that the analysis cannot be performed reliably.

### 6. Valuation

Use only the methods appropriate to the issuer and data quality. Common methods include:

- Discounted cash flow
- Comparable company multiples
- Historical multiples
- Enterprise value to sales or EBITDA
- Dividend or asset-based methods

For every valuation, disclose the metric, period, peer set, market date, assumptions, and source. Explain the method's strengths and weaknesses. A valuation result is an estimate, not a sourced market fact.

### 7. Risk and catalyst map

Separate:

- Known risks supported by filings or public disclosures
- Analytical assumptions
- Potential catalysts
- Downside triggers
- Governance or event risks

Do not present an upside or downside trigger as a prediction.

## Output

Use this structure when the user did not specify another format:

1. **Security and scope** - issuer, ticker, exchange, share class, reporting currency, analysis date, period, and source limitations.
2. **Investment thesis** - a concise summary of the company's economics, key strengths, and key uncertainties; label this as synthesis, not a recommendation.
3. **Business and market** - sourced description and competitive assessment.
4. **Financial performance** - trend table or concise bullets with reported and derived measures clearly identified.
5. **Quality assessment** - earnings quality, balance-sheet capacity, governance, and accounting concerns.
6. **Forecast and scenarios** - assumptions, scenarios, and sensitivities.
7. **Valuation** - methodology, inputs, source dates, range, and limitations.
8. **Risks and monitoring items** - key sources, thresholds, and information that could invalidate or revise the analysis.
9. **Sources** - direct URLs or filing references plus publication or access dates.

Clearly mark:

- **Sourced fact**
- **Assumption**
- **Estimate**
- **Opinion**
- **Not determinable**

Never fabricate figures, filings, citations, source access dates, or market prices. If reliable evidence is unavailable, report the gap and do not fill it with unsupported estimates. Do not execute, initiate, or recommend trades.

## Shared workflow and deterministic calculations
For standalone requests, resolve identity and use equity-data-acquisition and equity-data-validation when needed. Read ../../references/research-contract.md. In a full workflow delegate detailed business/peer research to business-analysis and valuation/scenarios to equity-valuation; retain the above coverage for standalone fundamental work when evidence permits. From the package root run python scripts/research.py fundamentals --input research.json --out fundamentals.json. Use comparable annual rows and the returned margins, growth, free cash flow, liquidity, ROE/ROIC and dilution measures; null means unavailable or not meaningful. The simple ROIC convention is documented in the contract and must be labeled. Do not derive TTM from overlapping quarters or mix adjusted and GAAP data. Return dated tables plus source-linked interpretation; record limitations when data or runtime is missing. Do not claim the calculator ran unless execution is observed.

For operating-company forecasts distinguish historical facts from explicit future revenue, margin, tax, depreciation, capex and working-capital assumptions. Use scripts/forecasting.py for deterministic FCFF projections when inputs are supported; do not claim a complete three-statement forecast.

For comprehensive research delegate dividend history, coverage, stress testing and shareholder yield to equity-dividend-analysis; retain sourced capital allocation summary, cash flow and debt context. Do not duplicate or independently alter deterministic dividend metrics.

For full research delegate detailed peer benchmarking and moat to equity-competitive-analysis; reuse deterministic fundamental metrics as appropriate.

For comprehensive research use equity-financial-health-analysis for Altman, Piotroski, Beneish and cash-flow accrual screens. Reconcile inputs with fundamental statements; do not double count correlated evidence or interpret screens as probabilities.

For supplementary quantitative diagnostics use financial-trend-analysis and the distinct models in financial-distress-analysis, earnings-quality-analysis and fundamental-scorecard; use canonical financial-health analysis for overlapping models.

Use equity-capital-allocation-analysis, equity-economic-profit-analysis and equity-growth-quality-analysis for detailed supplemental diagnostics. Reconcile canonical annual data and dividend cash uses; no duplicated independent weighting. Verified banks and REITs use equity-bank-analysis or equity-reit-analysis rather than unsupported industrial metrics.

Reconcile acquisition, disposal and restructuring impacts from equity-corporate-event-analysis to continuing operations and reporting dates; distinguish pro forma estimates from reported earnings and prevent double counting.

## Chat illustration
When the host renders inline charts, illustrate the reported fundamentals and valuation from the validated snapshot instead of leaving the reply as tables only. From the package root run `python scripts/chat_charts.py --input research.json --command fundamentals` and include the returned chart blocks: annual revenue, net income and free cash flow bars plus the gross/operating/net margin trend; add `--chart quarterly-revenue` when standalone quarters exist. Use `--command valuation` for reviewed DCF scenario estimates, `--command earnings` for reported vs pre-release consensus and `--command segments` for reported segment revenue. Keep the reply to one to three charts that support the stated findings. Chart only reported or computed values, omit unavailable metrics instead of plotting zero, state whether values are reported or estimated, and caption currency, units, fiscal periods and source IDs. Charts are descriptive: do not add recommendations, fair-value targets or ratings. If the host cannot render inline charts or the builder returns no chart, use dated tables and say so; never claim a chart was displayed. See ../../references/chat-visualization.md.
