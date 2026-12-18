# Local skill evaluation

<!-- generated:release-metadata -->
Plugin version: **0.99.19** · Installed skills: **50** · Evaluation cases: **131** (16 regulatory + 48 targeted-entrypoint cases). Supported Python: **3.11, 3.12**. Acceptance status: consult matching revision-bound evidence; no pass is implied by metadata.
<!-- /generated:release-metadata -->

These are synthetic or explicitly hypothetical tests, not live research or a calibrated financial benchmark. Unit tests remain separate.

From package root:
```sh
python3 scripts/evaluate.py list
python3 scripts/evaluate.py prepare --host copilot --model MODEL --revision "$(git rev-parse HEAD)" --out output/eval-copilot.json
python3 scripts/evaluate.py score --run output/eval-copilot.json --out output/eval-score.json
```

1. Run each case prompt in a fresh session with the named skill, using the supplied synthetic fixture and stated modifications only. Record the response verbatim and invocation status (observed, unknown or not_invoked) and concrete invocation_evidence; do not assert invocation based on marker text. Run ChatGPT, Codex and Copilot separately with the same suite hash and revision.
2. An independent human or separate model context reviews each criterion against the actual response, source evidence, deterministic outputs or generated files. Record reviewer identifier, review_mode human or independent_model, and per-criterion pass/fail plus concrete evidence. Unreviewed cases remain blocked. Do not expose private credentials or raw paid datasets in logs.
3. Score locally. Exit 2 on fail or blocked, and include blocked cases in the denominator. Exact smoke-marker check is automatic; semantic correctness is not. Repeat runs (at least three per host/model) to assess variance. Never label self-review as independent or count simulated unit-test judgments as research passes.

For real-data evaluation create separate point-in-time reviewed snapshots of NVDA, AAPL, INTC, JPM, XOM, AMT and other issuer types. Verify source licensing and financial periods. Do not treat unsupported banks/REIT valuations as failures if limitations are correctly disclosed. No real-world benchmark or cross-host evaluation has been completed by this harness alone.

Run three fresh recorded sessions for each host/model at the same revision. Then use:
```sh
python3 scripts/evaluate.py compare --runs output/chatgpt-1.json output/chatgpt-2.json output/chatgpt-3.json output/copilot-1.json output/copilot-2.json output/copilot-3.json --out output/cross-host.json
```
Any failed or incomplete run prevents a passing comparison. The comparator does not execute or authenticate hosts; actual invocation traces and independent judgments remain mandatory.
