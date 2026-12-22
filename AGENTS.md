# Development instructions

- Maintain one canonical portable package in `plugins/equity-research/`. Do not duplicate shared skills across hosts.
- Keep skill names unique and equal to their directory names. Each skill needs YAML frontmatter with name and description.
- Keep host-specific integration separate from research methodology.
- Run `python3 scripts/validate.py` before committing. Update the smoke test when changing expected behavior. On Windows use `python` (3.11 or 3.12) instead of `python3`, install with `powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Profile dev`, and keep LF line endings (`.gitattributes`); the structural checks compare exact content.
- For future financial research, distinguish sourced facts, assumptions, estimates and opinions; cite sources and dates. Never fabricate prices, filings, citations or metrics. No trade execution.
- Ticker lookup and research interpretation depend on host tools. Run deterministic unit tests and never represent structural checks as source verification or claim host tests that were not run.
- Keep the portable and Codex compatibility manifests synchronized (name, version, description); the compatibility manifest explicitly points to the shared skills directory.

- Run python3 -m unittest discover -s plugins/equity-research/tests -v for runtime changes. Keep fixture data explicitly synthetic.

- All official outputs are general research only. Never generate provisional/final investment ratings or direct/indirect advice; NO_RATING is mandatory. Load the regulatory scope skill for all requests and review the full output. Preserve evidence-review gates and the canonical disclaimer. Do not claim regulatory approval.

- Never weaken the publication gate, trust anchor, or fail-closed policy to make a test pass. Use ephemeral test signing keys only in unit tests. Install both requirements-guardrails.txt and requirements-reporting.txt for complete runtime testing.
