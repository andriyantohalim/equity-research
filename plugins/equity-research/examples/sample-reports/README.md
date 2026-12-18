# Institutional report reference samples

From the plugin directory, install both requirements files and run:

```sh
python -m pip install -r requirements-reporting.txt -r requirements-guardrails.txt
python scripts/generate_sample_reports.py --out /tmp/institutional-samples
```

Generates and structurally verifies five formats for each of three synthetic fixtures. Outputs must retain NO_RATING and one consolidated disclosure. No live data or committed binary baselines.

Inspect PDF pages, Word layout, slide presentation, recalculated workbook and HTML at mobile and desktop widths. Record chart-data comparisons, clipping and missing glyphs separately. Structural PASS is not visual acceptance. Keep visual baselines outside the public package.

## Report v3 acceptance
- `synthetic`: factual brief with historical candlesticks, price changes, annual dashboards and drawdown.
- `competitive-synthetic`: comparable peer observations when available.
- `report-v3-synthetic`: standard reader with synthetic quarterly financials, earnings consensus, segments, dated events, macro observations and conditional valuation. These are fictitious values, not securities research.

For each output, inspect `charts/chart-manifest.json` (snapshot digest and exact chart source IDs), `report-quality.json` (embedded versus generated exhibits and usefulness checks) and `research-audit.json` (artifact hashes). The numeric usefulness rubric is not automatically scored. A structurally passing report still requires independent source/numerical and human visual review. Static PNGs, native Excel charts and the offline HTML price inspector use the same validated snapshot. Missing history remains missing; no provider calls or current-price attestations are implied.
