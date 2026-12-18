---
name: equity-visualization
description: Render reproducible equity price, volume, technical, financial and comparison charts and financial tables from validated data; use for visualization or report assets.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity visualization

## Inputs
Use validated research.json and computed outputs from fundamental-analysis, technical-analysis and equity-valuation. Read ../../references/research-contract.md. No fabricated example data unless explicitly requested and labeled synthetic.

## Workflow
1. Match chart type to the task: OHLC candlesticks plus volume; price and SMA overlays; RSI/MACD and drawdown; revenue/income/FCF trends; comparable peers or valuation scenario ranges. Use comparable units and periods, no misleading dual axes or interpolation.
2. Use the packaged renderer from package root after installing requirements-reporting.txt:
    python scripts/research.py charts --input research.json --out charts
   It generates PNG price/volume/technical, financial and valuation charts when inputs support them, plus a CSV financial table. For additional requested peer charts use verified peer data and a deterministic host plotting tool; do not assert unsupported charts exist.
3. Clearly label ticker, date range, currency, adjustment basis, units, source IDs and indicator parameters. Mark missing values as missing, never as zero. Indicate synthetic data prominently. Use consistent, accessible colors, legible axes, and neutral financial typography.
4. Verify actual file existence, plotted values against data, labels, clipping, legends, date alignment and no lookahead. If available, inspect rendered images before publication.
5. Return an artifact manifest or links to verified artifacts. If rendering dependencies are missing, report blocked and supply accurate tables or host-native output only when available. No invented files or trading signals.

For comprehensive reports use reviewed scenario fair values and comparable raw reference price when available, distinguish observed market EV from DCF estimates, and place analytical charts after the recommendation/disclaimer in detailed research. No invented target prices.

Use the shared report theme. When valid inputs exist, render DCF EV-to-equity waterfall, base WACC/growth sensitivity and conditional valuation method comparison; label estimates and source IDs. Do not synthesize peer ranges or a reference price. Missing inputs mean omit the chart, not fabricate values.

For competitive datasets render comparable peer bars and historical trends via competitive_charts.py using source IDs and matching bases. No unsourced radar scores or artificial missing values.

Use the reusable `scripts/report_charts.py` utilities for figure lifecycle, currency scaling, annotations and section routing. Render headless with Matplotlib and the institutional theme. Existing chart factories remain the authoritative implementations. Never use display scaling to modify stored financial values.

## Inline chat charts
When the reply is in chat rather than an exported report, illustrate validated results inline with the host chart contract described in ../../references/chat-visualization.md (GitHub Copilot syntax and limits are in ../com.github.copilot/inline-charts.md). From the package root run `python scripts/chat_charts.py --input research.json --command <technical|risk|fundamentals|valuation|dividend|earnings|segments|competitive|macro|all> [--chart ID]` to build deterministic, row-capped, labeled chart blocks from the validated snapshot and existing calculators; `--list` shows ids. Chart only sourced or computed values, keep missing values missing, mark synthetic fixtures, use comparable units and periods on one axis, and never draw targets, entry/exit signals or ratings. If the host cannot render inline charts, do not emit a block or claim one exists: use the PNG chart/report workflow above or a compact Markdown table.
