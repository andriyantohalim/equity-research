# Equity Research quickstart

## First session: choose a task, not a configuration wizard

For ordinary factual research, simply select Equity Research and ask a question. No account information, investment holdings, API key or advance acknowledgement is required for standard research. If advanced optional analytics are requested, the host must use the separate request-bound acknowledgement process; no acknowledgement unlocks investment advice.

For a local guided checklist run `python plugins/equity-research/scripts/onboarding.py --host codex --goal lookup` (host: chatgpt, codex, copilot or other; goal: lookup, fundamentals, technical, full or demo). Use an actual observed capability record via `--observations` to obtain a capability-dependent next action. No settings are persisted; the checklist does not install or invoke anything.

## Before starting
Install or update using the [cross-host installation guide](installation.md), then follow its installed-copy verification checklist. Use authorized Git access. Select Equity Research in a fresh session and run the smoke-test skill. Confirm the host actually indicates invocation and the exact marker EQUITY_RESEARCH_PLUGIN_READY. A marker alone is not proof.

## Try the research workflow
- "Resolve the issuer and exchange for NVDA; do not run comprehensive research."
- "Summarize material INTC news during the last 30 days with dated source links and implications."
- "Perform fundamental analysis of a verified ticker, citing original filings and dates."
- "Perform comprehensive research with executive summary, thesis, bull/base/bear scenarios, valuation and detailed findings. State any missing data and keep structured ratings NO_RATING regardless of evidence review."
- "Generate a Word and Excel report from the reviewed research snapshot, if file tools are available."

A host without live source access or Python execution must report the limitation, not invent values or files. A skills-only install does not include a licensed market feed, signing service or trading capability. Public-research builds do not offer Buy/Hold/Sell ratings. Do not share credentials or private financial records.

## Local synthetic demonstration
From repository root (Python 3.11 or 3.12):
```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r plugins/equity-research/requirements-reporting.txt -r plugins/equity-research/requirements-guardrails.txt
python scripts/validate.py
cd plugins/equity-research
python scripts/research.py report --input examples/synthetic.json --out output/demo-unique --formats docx,xlsx,pptx,pdf,html
python scripts/verify_reports.py --directory output/demo-unique
```
Windows PowerShell activation is .venv\Scripts\Activate.ps1. Use a fresh output directory each run. The fictional data produces NO_RATING; it is not evidence of live financial accuracy. Review the report model, audit manifest and actual documents. See references/data-providers.md for SEC and authorized CSV ingestion and references/guardrail-review.md for private trusted review.

## Troubleshooting
Missing skill: confirm package version, refresh marketplace/reinstall and restart. Missing source: supply authorized data or stop with partial analysis. Missing dependency: install in the approved virtual environment. No signed review: evidence review remains unverified; structured ratings are always NO_RATING. Render failure: inspect manifest and use a fresh directory; do not claim a file exists if it does not. Report layout: open in native applications and inspect. Edited DCF What-if: exploratory only, not a new approval.

## Runtime profiles

Marketplace installation registers skills, not Python dependencies. With Python 3.11 or 3.12, from a trusted checkout or installed package:

```sh
python plugins/equity-research/scripts/runtime_profile.py doctor
python plugins/equity-research/scripts/runtime_profile.py setup --profile full --venv .venv-research --install
# Source checkout only, for regression:
python plugins/equity-research/scripts/runtime_profile.py setup --profile dev --venv .venv-dev --install
```

Use the returned virtual-environment interpreter for research commands. On an extracted archive, run the equivalent script at its actual package path. The setup command explicitly requires installation approval, will not overwrite an existing environment, and accepts a reviewed platform-specific `--constraints` file. Dependency ranges are not a tested lock. Retain `python -m pip freeze --all` and platform/Python metadata from an approved regression environment; review and reuse those constraints when appropriate. Skills-only mode must not claim deterministic execution or verified artifacts; full mode supports reporting and guardrails; dev mode adds test dependencies. Doctor checks imports, not live data or host permissions.

For installed package locations and arbitrary working directories, see [package path convention](../plugins/equity-research/references/package-paths.md). Commands use the package root unless an absolute script path is supplied.

## Installation diagnostics (M26)
Run `python plugins/equity-research/scripts/installation_diagnostics.py` from the source checkout, or the script under the extracted package root. Optional `--expected-version VERSION` checks the intended installation. The local diagnostic checks both manifests, required members, policy, Python and dependency imports; it emits stable finding codes and suggested recovery. No absolute paths, environment values or raw exception text are included. A local pass does not prove that the host loaded the plugin. If Python itself is unavailable, follow the manual quickstart smoke-test and policy checks; do not claim the script ran.

## Tutorials and sample library (M28)
See [step-by-step tutorials](../plugins/equity-research/references/user-tutorials.md). Generate the built-in fictional examples with `python plugins/equity-research/scripts/generate_sample_reports.py --out /new/sample-directory`; select individual cases with repeatable `--sample`. A completed sample-index.json records verified export formats and snapshot/audit hashes, never a live research or visual review pass.
