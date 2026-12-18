---
name: technical-analysis
description: Analyze an equity's price action, trends, support and resistance, moving averages, momentum, volume, and chart patterns using sourced market data. Use for technical research, chart interpretation, and technical risk assessment without trade execution.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Technical analysis

Perform technical analysis only when the requested equity and market are clear. If the ticker has not been verified, use the `equity-ticker-search` workflow first. Use available host tools or direct, reputable market-data sources; do not infer or fabricate prices, volumes, chart levels, dates, or historical returns.

## Scope and inputs

1. Confirm the issuer, listed security, exchange, currency, and time zone.
2. Record the analysis date and the price/volume data source and timestamp.
3. Confirm or state the default analysis horizon: short term (days to weeks), medium term (weeks to months), or long term (months to years).
4. Identify the chart basis: unadjusted or adjusted prices, split-adjusted data, and regular-session or extended-session prices.
5. If a request is ambiguous or live data is unavailable, analyze only the stated time range or say that fresh technical signals cannot be verified.

## Analysis workflow

1. **Trend:** Determine whether price action is uptrending, downtrending, or range-bound across the requested horizon. Reference closing-price structure, higher highs/lows or lower highs/lows, and meaningful trend breaks.
2. **Levels:** Identify recent support and resistance from repeated reactions, prior highs/lows, consolidation boundaries, moving averages, gaps, or measured ranges. Label levels as approximate and explain the evidence.
3. **Moving averages:** Report relevant averages such as 20/50/200-day where useful. Describe slope, crossovers, and price location; do not treat any average as a guaranteed signal.
4. **Momentum:** Describe relevant indicators such as RSI, MACD, stochastic oscillator, or rate of change with their exact parameters and date. State divergence only when the indicator and price observations support it.
5. **Volume:** Compare recent volume with a clearly defined baseline. Distinguish accumulation/distribution and breakout confirmation from isolated volume spikes.
6. **Patterns:** Consider ranges, channels, triangles, flags, wedges, head-and-shoulders, or gaps only when the price data visibly fits a defined pattern. Separate observation from interpretation.
7. **Volatility and risk:** Report a relevant volatility measure or practical risk markers when available, such as ATR, broad historical range, breakout distance, or downside invalidation. Do not invent stop prices or position sizes.
8. **Catalysts:** Note scheduled or historically relevant market events only if sourced; do not attribute a move to an unverified cause.

## Evidence and uncertainty

- Cite direct source URLs and publication or access timestamps for sourced facts and figures.
- Label observations, assumptions, estimates, and opinions separately.
- Quote indicator parameters and the calculation window for every derived metric.
- Reconcile conflicting timeframes rather than selecting a conclusion that confirms one desired view.
- Avoid certainty language around forecasts. Describe scenarios and the evidence that would invalidate each one.
- Never fabricate charts, data points, citations, filings, prices, indicators, or patterns.

## Response

Lead with a concise technical read: trend, key support/resistance, momentum, volume, and primary technical risk.

Present a compact evidence table or bullets using dated observations and sourced values. Include:

- Security, exchange, currency, analysis date, and horizon
- Most relevant chart observations
- Indicator readings and parameters
- Bullish and bearish scenarios
- Data limitations and conflicting evidence

End by stating that this is technical information, not a forecast or personalized investment advice. Do not execute trades, choose a buy/sell/hold rating, or invent a target price.

## Shared workflow and deterministic calculations
Use equity-data-acquisition and equity-data-validation before computing. Read ../../references/research-contract.md. From package root run python scripts/research.py technical --input research.json --out technical.json. The runtime calculates SMA20/50/200, EMA12/26, MACD(12,26,9), Wilder RSI14/ATR14, volume average20, daily returns, annualized volatility20 and drawdown; missing warm-up remains null. State adjustment basis and date of last actual session. Relative strength requires a date-aligned benchmark with consistent adjustment; do not invent it. Chart patterns and support/resistance are evidence-based interpretations, not deterministic predictions. Use equity-visualization for requested charts. If execution is unavailable, report limitations rather than manufacturing indicator readings.

## Chat illustration
When the host renders inline charts, illustrate the technical read from the validated snapshot instead of only listing indicator numbers. From the package root run `python scripts/chat_charts.py --input research.json --command technical` and include the returned chart blocks in the reply. The primary charts are the closing price with 20/50/200-day moving averages, Wilder RSI(14) and MACD(12,26,9); add `--chart volume`, `--chart drawdown` or `--chart volatility` (or `--command risk`) only when those views explain the stated observation, keeping the reply to one to three charts. Use `--sessions` to change the recent window (default 70 observed sessions) and `--list` to see every id. The builder computes, caps and labels every point from the same indicators reported above; never hand-type chart points, backfill missing warm-up values or plot a gap as zero. State the price basis, currency, session window, indicator parameters and source IDs in the surrounding text and caption. Charts are descriptive exhibits: do not add entry or exit markers, stop levels, target prices or ratings. If the host cannot render inline charts or the builder returns no chart, provide a compact sourced table and say so; never claim a chart was displayed. See ../../references/chat-visualization.md.

## Research-only interpretation
Do not translate support/resistance or indicator thresholds into entry/exit, stop-loss, allocation or buy/sell signals. Report dated observations and conditional scenarios only. Apply equity-regulatory-guardrails before output.
