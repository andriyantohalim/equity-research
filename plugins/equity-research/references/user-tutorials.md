# Equity Research tutorials

All examples below are research-only. An example prompt is not a claim that a host has actually invoked the plugin.

## 1. First factual lookup
Select the installed plugin, run its smoke test and check the actual invocation indicator. Ask: "Resolve the issuer, exchange and reporting currency for NVDA. Cite dated original sources." A good result identifies the correct listing, dates and sources, or explains why evidence is unavailable. No rating or portfolio information is needed.

## 2. Targeted research
Ask: "Summarize the last five comparable fiscal years of revenue, margins and cash flow for the verified issuer. Use original filings; explain unavailable periods." Verify the reporting currency, units, period type and source receipts. If the host cannot retrieve evidence, supply authorized inputs or narrow the question. Do not replace missing data with zero.

## 3. Local fictional report
From the installed package root, using an approved full runtime (see runtime_profile.py):
```sh
python scripts/installation_diagnostics.py
python scripts/generate_sample_reports.py --sample synthetic --out output/tutorial-basic
python scripts/verify_reports.py --directory output/tutorial-basic/synthetic
```
Open research.pdf or research.html, then inspect the workbook and slides in native applications. The sample index binds verified formats to snapshot and audit hashes. All sample data is explicitly synthetic and NO_RATING. The full chart-first diagnostic renderer is distinct from text-first configured research exports.

## 4. Compare report layouts
Generate the built-in competitive and chart-first examples with a new output directory:
```sh
python scripts/generate_sample_reports.py --sample competitive-synthetic --sample report-v3-synthetic --out output/tutorial-exhibits
```
Review tables, chart source labels, price windows, pagination and missing evidence. A structural pass is not human visual acceptance. To generate all three examples omit --sample. No live data is retrieved.

## 5. Recover from a blocker
If a report is not verified, run `python scripts/recovery_guidance.py render_failed`. A blocked exit is intentional; follow the suggested next action and never deliver an unverified file. If the policy is missing, stop affected research rather than bypass it. For advanced analysis follow the current request-bound acknowledgement; it cannot enable advice.
