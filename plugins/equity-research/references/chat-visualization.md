# Inline chat visualization

Research replies may illustrate validated results with charts in the chat UI when the host can render them. This reference holds the portable research rules. Host-specific rendering syntax and capability notes stay outside the portable methodology: GitHub Copilot is documented in `../com.github.copilot/inline-charts.md`.

## When to chart

- Chart only after the snapshot passes validation and after the relevant deterministic calculation has run, or when the value is directly reported and source-linked.
- Use a chart when it makes a finding easier to see: a trend across periods, a comparison across peers or scenarios, a distribution, or a composition. Skip a chart when one or two numbers already make the point.
- Prefer one to three charts that support the stated findings; do not repeat every table as a chart.
- Plot only values present in the validated snapshot or its deterministic output. Never interpolate, backfill, annualize or invent a point. A missing value is omitted from the plotted series and disclosed in the reply; it is never plotted as zero.
- Distinguish reported facts from model estimates in the title or subtitle (for example "reported", "researcher-estimated scenario", "estimate"). Charts remain descriptive research exhibits: no entry/exit levels, no price targets, no ratings and no advice. NO_RATING and the evidence gates are unchanged.

## How to build a chart

From the package root run:

```sh
python scripts/chat_charts.py --input research.json --command technical
python scripts/chat_charts.py --input research.json --command valuation --chart dcf-forecast
python scripts/chat_charts.py --list
```

The builder is deterministic and uses only the Python standard library. It validates the snapshot, reuses the existing calculators, caps rows, labels each chart and prints ready-to-paste chart blocks to stdout or `--out`. Commands and primary views:

| Command | Primary charts |
|---|---|
| `technical` | `price-trend` (close and SMAs), `rsi`, `macd`; also `volume`, `drawdown`, `volatility` |
| `risk` | `drawdown`, `volatility` |
| `fundamentals` | `annual-earnings-cash`, `margins-trend`; also `quarterly-revenue` |
| `valuation` | `dcf-scenarios`, `dcf-forecast` |
| `dividend` | `dividend-history` |
| `earnings` | `earnings-actual-vs-consensus` |
| `segments` | `segment-revenue` |
| `competitive` | `competitive-peer-bars` |
| `macro` | `macro-series` |
| `all` | union, for discovery and `--chart` selection |

Use `--chart` to select specific ids, `--sessions` to change the recent price window (default 70; `risk` 126) and `--out` to write the blocks to a file. If the builder returns no chart for a view, omit that chart rather than forcing one. When a chart is needed for a view without a builder (for example scorecard components, projections or a caller-supplied peer metric), construct the block from verified output values only and follow the host chart contract with the same labels and limits.

## Labels and limits

- Title: short subject or factual finding; the reply prose states the interpretation.
- Subtitle: measure and units, ticker or issuer, as-of or last observed session, price basis/adjustment, indicator parameters and the source IDs for the plotted rows.
- Mark synthetic fixtures clearly; the builder prefixes `SYNTHETIC |`.
- At most 2000 data rows per chart. Aggregate or use the most recent comparable periods and say so in the subtitle.
- Use comparable units, periods, bases and currencies on a shared axis. Do not use misleading dual axes, bridged missing periods or truncated scales that exaggerate differences.
- Percentage values are percentage points (for example 42.4, not 0.424) with the `Percentage` semantic type.

## Host capability and fallback

Confirm rendering support from the host's own instructions; this package does not register or guarantee a host chart renderer. GitHub Copilot replaces an inline `chart` fence with an interactive chart (exact contract in `../com.github.copilot/inline-charts.md`). If the host cannot render inline charts, do not emit a chart block and do not claim a chart was displayed: use the PNG chart workflow in `equity-visualization` when the runtime supports it, or a compact sourced Markdown table. Chart data is inline only; never include a URL or fetch anything from the chart block.
