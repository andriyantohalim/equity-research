---
name: equity-report-generation
description: Generate consistent Word, Excel, PowerPoint, PDF or HTML equity research deliverables using validated research data, charts and source-linked narrative.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity report generation

## Inputs and gate
Read ../../references/research-contract.md and ../../references/report-structure.md. Use one validated research.json, source-linked sections, calculation outputs and chart assets. Do not independently regenerate financial figures per format. Resolve errors and review material claims before publication; incomplete research must be labeled partial.

## Workflow
Host-facing delivery: execute scripts/runtime_bootstrap.py --state-root STATE --action report with the selected input, configuration, format and output, then repeat with --verify, per references/host-delivery-qualification.md. This takes precedence over the offline diagnostic workflow. Selected fundamental-margin exhibits use verified engine result rows and are reopened with text and pixel checks. Use scripts/cross_format_delivery.py for multiple requested formats. If qualification fails, provide only a verified structured factual brief (Markdown or equivalent chat), no advanced thesis or host-native alternative renderer.

## Offline diagnostic workflow
1. Use the canonical executive-first model from scripts/report_model.py. Present Executive Summary, Research Thesis, Bullish and Bearish Considerations, Bull/Base/Bear Scenarios, Research Conclusion and immediate disclaimer; only then detailed company, fundamental, financial health, business, industry, competitive, technical, dividend, valuation, news, sentiment, macro and risk research, supporting calculations, sources and final disclaimer. Use reviewed summary claims and section IDs, no new research or free-form rating. All reports are research-only with NO_RATING; a signed ledger can support evidence review but cannot authorize advice. PDF/HTML derive a reader profile from evidence coverage: incomplete essentials produce a scoped company note, not thesis/scenario filler. See the reader-edition contract in ../../references/report-structure.md. Keep material sourced facts and supplied risks, one scope paragraph, one plain-English research-only notice and both canonical disclaimers. Machine NO_RATING remains in the canonical model; other formats retain the canonical sequence.
2. Install optional requirements-reporting.txt in an approved environment. From package root run:
    python scripts/research.py report --input research.json --ledger output/ledger.json --out reports --formats docx,xlsx,pptx,pdf,html
   Omit --ledger for a partial report (NO_RATING). Select only requested formats. The renderer writes the canonical report-model.json and manifest with publication status; Excel begins with Investment Summary, followed by Detailed Research and numeric worksheets. Canonical and complete reader exports place the conclusion disclaimer before detailed research. Limited PDF/HTML notes place it after the factual findings. Every format repeats the disclaimer at the end. Renderer creates report from shared data, including financial table, charts when supported and source list. Excel includes raw historical data, indicator outputs, scenario values and a formula-driven DCF sheet where available. The bundled PDF renderer uses ReportLab; complex non-Latin scripts and typography may require a host-specific renderer. It is a basic financial workbook, not a full three-statement forecasting model.
3. Word/PDF/HTML prioritize readable narrative and charts; PPT emphasizes compact summary with separate evidence tables; Excel preserves numeric types, dates, units and assumption visibility. Prefer the bundled institutional template and deterministic renderer. Host-native alternatives must not be represented as qualified engine reports. For a blocked host-facing report, use only the explicitly labelled factual fallback.
4. Verify output files actually exist, open them where possible, inspect for clipped charts/tables and missing glyphs, compare financial values across formats, verify formulas/recalculation in a spreadsheet engine and record what was not checked. No fake download links or claims of successful generation.
5. If dependencies are unavailable or generation fails, report affected format; preserve successful outputs. Do not silently substitute formats. Mark research information, not personalized advice. No trade execution.

## Output
Artifact manifest with format/path, generation status, validation limitations and research as-of date. Separate source validation from document rendering checks.

Use a unique empty output directory. Never pass a hand-built report model into a renderer to override publication. Verify each artifact's actual rating/disclaimer and workbook DCF cells, retain research-audit.json and the manifest, and separately inspect layout and spreadsheet recalculation. Quarantined inputs must not be exported.

## Distribution restriction
The official plugin is research-only: NO_RATING is the only permitted rating field. No provisional or final investment rating, implicit recommendation, personalized advice or trading instruction is permitted. Apply equity-regulatory-guardrails before every response, including targeted work and follow-ups. Independent review checks evidence and balance, not regulatory approval. If unavailable, provide only supported factual or conditional analysis.

Use the canonical Industry Analysis section after Business and before Competitive; include industry coverage in the executive summary and carry material drivers into valuation and thesis without duplicating analysis. Missing industry evidence means partial research / NO_RATING. Macro stays concise; all formats share the same source-linked model.

## Institutional report design
Use the bundled theme and chart engine, not free-form styling or regenerated numbers. Use the profile-specific executive-first sequence, place charts with the relevant analytical section, use consistent units and retain the exact research conclusion heading and disclaimers. The `report-quality.json` receipt reports structural checks only; inspect the actual rendered pages, slides and charts separately. The audit records template hashes and theme version. No claim of visual acceptance or spreadsheet recalculation unless performed.

## Economic exhibits
Include reviewed source-linked macro dashboard and upcoming economic/company calendar claims in existing Macro and News and Catalysts sections. For an explicitly requested supplementary heatmap use scripts/macro_charts.py on correlation CLI outputs; mark missing coefficients blank, label sample/window and benchmark, and verify file existence. This separate exhibit is not automatically embedded in canonical exports; do not claim otherwise. Preserve gate and rating.

Use the exact canonical disclaimer from scripts/thesis.py in every format. No disclaimer by itself establishes regulatory compliance.

## Historical market chart acquisition
Before report generation, request authorized instrument-specific daily OHLCV through the research cutoff, targeting 504 trading sessions, with explicit adjustment basis, currency, exchange, source IDs and independent latest-completed-session evidence. Use the existing provider planning and validation workflow; never manufacture candles from closing prices, fill trading gaps or imply a provider was invoked. The target is not a publication gate for a scoped factual note. Use market_coverage.coverage for observed dates and calendar age; it cannot certify freshness or exchange-session continuity. If only short or older history is available, show the actual period and limitation.

## Chart-first reader workflow
Use the supplied chart registry and renderer rather than invented chart data or host-generated decorations. Reader exports retain available historical price and factual financial exhibits even when a thesis is unsupported. With sufficient data, include recent candlesticks, historical price-change distribution, annual and standalone quarterly dashboards, reported segment revenue, comparable earnings consensus, peer comparisons, applicable accounting diagnostics, conditional valuation, sourced macro series and event dates. Earnings consensus and segment input schemas are in schemas/inputs; keep sources and point-in-time availability explicit. Upcoming event dates are scheduled or estimated, not guaranteed. The chart manifest binds generated images to the snapshot and source IDs; the quality receipt checks selected versus embedded exhibits. Use the offline HTML price inspector and native Excel charts when requested. Keep research-only boundaries, evidence gaps and required disclaimers unchanged. Do not claim the 85/100 usefulness target was met without documented independent review; automated checks do not establish visual, analytical or source accuracy.

Include supplied Corporate Developments and Strategic Changes after Business Analysis. Use source-linked canonical calculations and charts, retain conditional labels and omit absent optional detail. Keep limited reader notes factual and preserve existing guardrails.

## Configured reports
Apply references/research-configuration.md before delivery. For a selected scope use scripts/scoped_report.py --input research.json --configuration config.json --acknowledgement ack.json --format markdown --out research.md (omit acknowledgement only for standard scope). For other scoped outputs select --format html/pdf/docx/xlsx/pptx with the matching extension and fresh format-bound acknowledgement when required. Review the actual artifact and preserve limitations. Scoped exports are text-first, not chart-rich diagnostic workbooks. The existing fixed-layout five-format diagnostic export cannot be advertised as a configurable report; do not deliver it for a selected scope it cannot honor.

## Chat delivery
For chat answers that accompany or summarize a report, include host-native inline charts of validated exhibits when the host supports them (../../references/chat-visualization.md; `python scripts/chat_charts.py --input research.json --command all --list` shows available views). Exported artifacts keep their embedded PNG charts, manifests, quality receipts and disclaimers; chat blocks do not replace them and do not change publication status or NO_RATING.
