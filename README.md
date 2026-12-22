# Equity Research

<img src="plugins/equity-research/assets/icon.svg" alt="Equity Research logo" width="112" height="112" />

Evidence-linked equity research skills for GitHub Copilot desktop and ChatGPT desktop (Work/Codex). Both hosts use the same portable plugin package at `plugins/equity-research/`: research workflows plus optional Python analytics and report renderers. General research only — no investment recommendations, personalized advice or trade execution, and no bundled market data, API keys or trading capability.

<!-- generated:release-metadata -->
Plugin version: **0.99.19** · Installed skills: **50** · Evaluation cases: **131** (16 regulatory + 48 targeted-entrypoint cases). Supported Python: **3.11, 3.12**. Acceptance status: consult matching revision-bound evidence; no pass is implied by metadata.
<!-- /generated:release-metadata -->

## Quick start

### 1. Install the Python dependencies with the install script

The install scripts check for Python 3.11 or 3.12, offer to install Python 3.12 when no supported interpreter is present (Homebrew on macOS, winget on Windows), then create an isolated virtual environment and install every pinned dependency of the plugin. An existing Python installation is never modified.

```sh
git clone https://github.com/andriyantohalim/equity-research.git
cd equity-research
bash scripts/install.sh                                        # macOS / Linux
powershell -ExecutionPolicy Bypass -File scripts\install.ps1   # Windows
```

| | macOS / Linux | Windows |
| --- | --- | --- |
| Install | `bash scripts/install.sh` | `powershell -ExecutionPolicy Bypass -File scripts\install.ps1` |
| Uninstall | `bash scripts/uninstall.sh` | `powershell -ExecutionPolicy Bypass -File scripts\uninstall.ps1` |

- The script finds Python **3.11 or 3.12** on `PATH` or in the standard install locations (override with `--python PATH`). When none is found it offers to install Python 3.12 — Homebrew on macOS, winget on Windows — and then continues; `--yes` accepts the prompt and `--no-python-install` forbids the interpreter install.
- `--profile dev` (Windows: `-Profile dev`) adds the test dependencies used for local regression.
- `--venv PATH` selects another environment path; `--dry-run` prints the planned commands first.
- The uninstaller removes the virtual environment and the generated Python caches, leaving a clean state for a fresh install. It refuses to delete a directory it did not create unless `--force` is given. Add `--purge-output` to also delete generated research output. Git history, source files and snapshots are never touched.

### 2. Install the plugin in your host

| Host | No CLI | With CLI |
| --- | --- | --- |
| GitHub Copilot desktop | [B1: Customize UI](docs/installation.md#b1-github-copilot-desktop-without-cli) | [B2: Copilot CLI](docs/installation.md#b2-github-copilot-desktop-with-cli) |
| ChatGPT desktop (Work/Codex) | [A1: Local project / ZIP](docs/installation.md#a1-chatgpt-desktop-without-cli) | [A2: Codex CLI](docs/installation.md#a2-chatgpt-desktop-with-cli) |

Host registration is separate from the Python setup above. The [installation guide](docs/installation.md) also covers the account/workspace route, updating and the verification checklist. The repository root is a marketplace, not the plugin itself.

### 3. Verify and start researching

In a fresh session with the plugin selected, ask: **Run the equity-research-smoke-test skill.** Expected marker: `EQUITY_RESEARCH_PLUGIN_READY`, with no market-data lookup, external call or recommendation. A model echoing the marker is not proof of discovery — check the host's skill invocation indicator where it is exposed.

Then try:

- `Run fundamental-analysis for INTC.`
- `Run technical-analysis for INTC.`
- `Run equity-research-orchestrator for NVDA and generate a sourced research report.`

Live prices, filings and report files need authorized host tools or data. Missing evidence must be disclosed; nothing is fabricated.

## What is included

- 50 skills for data acquisition and validation, fundamentals, valuation, technical analysis, risk, macro, guardrails, reporting and quality review — see [`plugins/equity-research/skills/`](plugins/equity-research/skills/).
- Deterministic local analytics (`scripts/research.py`, `scripts/thesis.py`, `scripts/workflow.py`) and optional DOCX, XLSX, PPTX, PDF and HTML report renderers.
- Fail-closed evidence and publication guardrails: outputs stay research-only with structured `NO_RATING`; evidence review never authorizes investment advice.

## Documentation

- [Quickstart](docs/quickstart.md) and [user tutorials](plugins/equity-research/references/user-tutorials.md)
- [Installation guide](docs/installation.md) · [Current status](docs/status.md) — what is verified at this revision, what is blocked and the next gate
- [Research contract](plugins/equity-research/references/research-contract.md) · [Regulatory scope](plugins/equity-research/references/regulatory-scope.md) · [Data providers](plugins/equity-research/references/data-providers.md)
- [GitHub Actions checks](docs/github-actions.md) · [Local regression](docs/local-regression.md) · [Release candidate](docs/release-candidate.md)
- [Security policy](SECURITY.md) · [Changelog](CHANGELOG.md) · [MIT licence](LICENSE) (code only, not market data)

## Develop locally

```sh
bash scripts/install.sh --profile dev        # Windows: powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Profile dev
source .venv/bin/activate                    # Windows: .venv\Scripts\Activate.ps1
python3 scripts/validate.py                  # Windows: python scripts\validate.py
python3 -m ruff check .
python3 -m unittest discover -s plugins/equity-research/tests -v
python3 -m unittest discover -s tests -v
```

On Windows the interpreter is `python` (3.11 or 3.12); a `python3` command there is often an unrelated interpreter. Keep LF line endings — `.gitattributes` pins them, and the structural checks compare exact content.

The canonical offline gate is `python3 scripts/local_regression.py --out /fresh/external/directory`. This tree is a single-commit snapshot of private development: work and open pull requests in the private development repository when you have access. It is a release candidate, not a certified public launch — read [current status](docs/status.md) before distributing.

## Research-only notice

All output is general research for information only. The runtime never issues investment ratings (structured `NO_RATING`), recommendations, personalized advice or trade execution. Evidence review checks provenance and quality, not legal compliance; regulatory-content checks are conservative screening plus host review, not legal certification or guaranteed host enforcement. No regulatory approval is claimed. See [regulatory scope](plugins/equity-research/references/regulatory-scope.md) and [release compliance](docs/release-compliance.md).

## References

- [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins)
- [Copilot plugin reference](https://docs.github.com/en/copilot/reference/plugin-and-marketplace-reference)
- [Copilot desktop customization](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app)
- [Agent Plugins](https://agent-plugins.org/)
