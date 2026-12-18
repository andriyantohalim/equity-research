# GitHub Copilot inline chart blocks

Host-specific rendering contract for the GitHub Copilot desktop/CLI chat UI. This note records host behaviour; it is not a package guarantee, host acceptance record or certification. Re-check against the current host instructions before relying on a field.

When a chart would make data in the reply easier to understand, the host replaces a fenced `chart` block with an interactive chart. The block holds one JSON object:

```json
{
  "data": { "values": [ { "month": "2026-01", "revenue": 120 } ] },
  "semantic_types": { "month": "YearMonth", "revenue": "Amount" },
  "chart_spec": {
    "chartType": "Line Chart",
    "title": "Subject or finding stated in words",
    "subtitle": "Measure and units, date, currency, basis and sources",
    "encodings": { "x": "month", "y": "revenue" }
  }
}
```

- Inline rows only in `data.values`, at most 2,000; never use `data.url` or file/network loading.
- `chartType` is exactly one of: Bar Chart, Grouped Bar Chart (second category on `group`), Stacked Bar Chart (second category on `color`), Line Chart, Area Chart, Scatter Plot, Pie Chart (value on `size`, category on `color`; set `chart_spec.chartProperties.innerRadius` for a donut), Histogram (`x` only), Heatmap, Boxplot, Bullet Chart (`goal` is the target), Waterfall Chart, Lollipop Chart, Bump Chart, Slope Chart, Calendar Heatmap (`x` is the date, `color` the value), Table (`encodings: {}`). Geographic map types are not supported; use a bar chart or table for geographic comparisons.
- Encodings map channels to field names: `"x": "month"` or `{"field": "month", "sortOrder": "descending"}`. A `y` array of measure fields plots each as a series.
- `semantic_types` use the most specific of: Date, DateTime, Year, Quarter, Month, YearMonth, Amount, Price, Quantity, Count, Percentage, PercentageChange, Profit, Rank, Score, Region, Category, Name, Status.
- `title` states the finding; `subtitle` names the measure and units.
- Do not set `theme_spec`; the host styles charts. Optional `interaction_spec.interactions` presets are click-highlight, brush-x, legend-toggle, inspect-index and filter-controls.
- Write the block once after the data is final. The host saves each chart to the session automatically; do not write chart image files to imitate an inline chart.

`plugins/equity-research/scripts/chat_charts.py` validates the fields above and prints ready-to-paste blocks; see `../references/chat-visualization.md` for the research rules (labels, missing values, estimates, row limits and fallback).
