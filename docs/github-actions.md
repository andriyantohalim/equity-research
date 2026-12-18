# GitHub Actions checks

`.github/workflows/equity-research-checks.yml` runs the verification gates for this repository: structural package checks, a ruff defect lint, local JSON Schema validation, the plugin unit suite, the repository tooling tests, a synthetic research run, a runtime dependency profile check, five-format report rendering with artifact hash verification and a fail-closed synthetic publication smoke test on Python 3.11 and 3.12. Triggers are pushes to `main`, pull requests and manual dispatches. Superseded runs on the same ref are cancelled.

## When every run fails within seconds

A job that reports a duration of two or three seconds and has no steps ran nothing at all. Check the annotation:

```sh
gh run view <run-id>
```

`The job was not started because recent account payments have failed or your spending limit needs to be increased` is a billing condition on the GitHub account, not a defect in this workflow. The repository is private, so hosted runner minutes are billed. Confirm current history and annotations with:

```sh
gh run list --limit 20
gh run view <run-id> --json jobs --jq '.jobs[] | {name, conclusion, steps}'
```

An empty `steps` array for a failed job means the runner never started.

## Option A — restore hosted runners

In GitHub, open Settings → Billing & plans (account level), update the payment method and set a spending limit for GitHub Actions. Hosted jobs start on the next push, pull request or manual run of the workflow. No workflow change is required.

## Option B — trusted self-hosted runner

If hosted minutes stay unavailable, a machine with Python 3.11 and 3.12 can run the same job. Register one runner for this repository:

1. Install the runner under a dedicated non-admin account, following GitHub's self-hosted runner instructions for macOS or Linux (`config.sh` with the repository URL and a registration token from Settings → Actions → Runners, then `./run.sh`).
2. Register it as a service so it survives logout (`./svc.sh install` and `./svc.sh start`; the macOS service user needs the same persistent login considerations as the local CI controller).
3. Provide `python3.11` and `python3.12` on the job PATH. A launch agent inherits only `/usr/bin:/bin:/usr/sbin:/sbin`, so add the Homebrew directory to `~/actions-runner/.env` (for example `PATH=/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin`) and restart the service. The workflow uses these preinstalled interpreters directly, because `actions/setup-python` installs a system package with `sudo` and a service runner has no interactive password prompt. No sudo privilege is required for a run.
4. Add a repository variable named `CI_RUNNER` with the value `self-hosted` (Settings → Secrets and variables → Actions → Variables). The job then selects that runner; leave the variable unset to keep `ubuntu-latest`.
5. Start a manual run from the Actions tab or with `gh workflow run 'Equity research checks'` to confirm the job passes.

Security boundaries: only point `CI_RUNNER` at a machine that executes commits you trust. A self-hosted runner has no isolation from the host, so untrusted fork pull requests must not reach it; use hosted or disposable runners for those. The runner installs packages using version constraints captured from a successful macOS CI environment, and the job creates a disposable virtual environment in `RUNNER_TEMP` instead of modifying system Python.

## What a green check does and does not mean

A passing workflow means the deterministic checks succeeded for that commit on the selected runner. It is not live market-data verification, not host plugin acceptance and not regulatory approval. Reproduce the same gates locally with [local regression](local-regression.md). The former comment-driven macOS local CI controller and its `local-ci/macos-arm64` status were retired once the self-hosted runner ran the same checks on the same machine; `scripts/local_regression.py` remains the manual offline baseline.

## Dependency reproducibility and security (M21)
CI installs reporting, guardrails and testing requirements against `plugins/equity-research/constraints/ci-3.11.txt` or `ci-3.12.txt`, verifies the observed pins and runs pip check. These are exact versions observed on macOS arm64, not hashes or proof of Linux wheel compatibility. The 2026-12-18 regeneration ran locally for Python 3.11 and 3.12 because no CI job could start; re-verify it in CI when a runner is available. Keep constraints under review; regenerate from a clean approved environment and test both Python versions before changing them. Public runtime ranges remain compatible with existing install instructions. On 2026-12-18 `pip-audit 2.9.0` reported advisories in the previously pinned Pillow 12.3.0 and cryptography 46.0.7; the ranges were raised to `Pillow>=13,<14` and `cryptography>=50,<52`, the four constraint files were regenerated, and both runtime and CI locks now report no known vulnerabilities locally. To explicitly authorize online vulnerability checks, set repository variable CI_AUDIT=true and manually dispatch Equity research checks. It installs pip-audit 2.9.0 in a separate temporary environment and scans the exact pins against public advisory data. Network failures or advisories fail the audit step; skipped scans do not certify security. No secrets or portfolio data are submitted. Run and review the audit before release; automated CI is not a complete dependency or license review.

## Coverage enforcement (M22)
The unit suite runs under coverage.py 7.10.7. CI reports statement coverage for Python runtime scripts and separately aggregates regulatory, security, request classification, policy engine, publication and core calculations. Initial enforcement floors are 70% overall and 80% critical aggregate; planned release targets remain 85% and 95%. Unexecuted scripts are included. Missing critical files or invalid counters block CI. These are line coverage statistics, not proof of semantic correctness or branch coverage; continue adding meaningful tests before release.

## Runner isolation and portability (M23)
Every job creates a unique private temporary directory, fresh venv and job-local Matplotlib/cache locations; the checkout does not persist credentials. Clear inherited PYTHONPATH and review public-key override. Cleanup runs even on failures. Pull requests from a different repository are routed to GitHub-hosted Linux in the checked-in workflow; never enable a personal self-hosted runner for untrusted contributors. A malicious workflow modification is not isolated by YAML conditions. Restrict self-hosted runner access at repository/runner-group settings and prefer a dedicated disposable VM/runner account without secrets or personal files. The owner must configure these external controls; this change cannot verify them.

For Linux qualification, manually dispatch Equity research checks with `linux=true` (requires working hosted minutes). It runs the same Python 3.11/3.12 matrix as macOS. Neither a successful macOS run nor the presence of this option establishes Linux compatibility. Keep the existing CI_RUNNER setting for normal development; no billing or runner settings are changed.

## Performance and usage benchmarking (M24)
CI measures local validation, fundamental, technical, valuation and report-model wall time on the synthetic fixture (three samples per phase), with Python/OS/architecture and snapshot digest in the log. Run `python plugins/equity-research/scripts/performance_benchmark.py --input /path/to/snapshot.json --iterations 5 --out /new/performance.json` for repeatable experiments. Actual model tokens and pricing are unknown unless supplied through `--usage` JSON with model, input_tokens, output_tokens and optional rates (currency, input_per_million, output_per_million). The estimate uses caller-declared flat rates and is not a billing receipt. No cost or performance threshold is asserted without a measured baseline. Measure full rendering separately; actual host latency, live acquisition and API costs require observed external telemetry.

## Candidate Windows and Linux portability
Manually dispatch `Runtime portability (opt-in)` for the candidate revision. The four hosted jobs derive their Python versions from runtime_compatibility.py. Hosted minutes may be billed; no automatic hosted PR matrix is enabled by this workflow. The existing macOS-observed dependency constraints are tested as candidates, not declared cross-platform locks. Record actual failures and qualification evidence separately. Primary CI matrix drift is checked by a unit test.

CI and local qualification now use `python scripts/local_regression.py --out /fresh/external/directory` after installing the pinned development dependencies and coverage==7.10.7. The canonical manifest records commands, expected exits, timeouts, observed result digests and skipped-test state; expected publication denial is exit 2. The release gate requires the matching manifest and exact ordered results, so old v1 records must be regenerated. Logs remain local/CI; a receipt is not an authenticated review.

## Single self-hosted runner queue

`CI_RUNNER=self-hosted` routes every job to one machine with one job slot, so runs queue behind each other. Two consequences:

- A pull request merged and deleted while its runs are still queued leaves runs whose checkout ref (`refs/pull/N/merge`) no longer exists; those jobs fail at `actions/checkout` with `upload-pack: not our ref`. That failure says the run is stale, not that the code is wrong — cancel superseded queued runs rather than re-running them.
- Pushing a new commit to `main` cancels the previous `main` run for the same workflow (concurrency is per workflow and ref), so avoid pushing while a `main` run is in flight if you want its evidence to complete.

## Defect lint

`pyproject.toml` configures ruff for the `E9` (syntax) and `F` (pyflakes) rule families only; formatting and style rules are deliberately not enforced. The `lint` step of the qualification manifest runs `python -m ruff check .` from the repository root, so a local regression run and the CI job apply the same gate. Ruff is installed through `requirements-testing.txt`, not the runtime requirements, and no fixed version is part of the macOS constraints files. Findings such as an unused import or an unreferenced local are real defects to fix, not to silence with `noqa`; the two exceptions are availability probes that must import a module only to test for its presence.

### v0.99.13 qualification evidence

Primary CI uses the same canonical commands as local regression, with grouped logs, explicit command timeouts and 14-day retention of a path-free synthetic JSON summary (no raw reports, logs, private keys or source data). The coverage collection combines subprocess data using coverage.py 7.10.7; historical CI floors remain distinct from expanded production targets. Select the manual `release_coverage` option to enforce 85% overall, 95% expanded critical statements and 90% expanded critical branches. The coverage gap inventory is measured, not an acceptance waiver. Performance ceilings are conservative initial synthetic compute budgets, not cross-platform service guarantees. The opt-in hosted portability workflow remains separately billed.

For explicit online vulnerability auditing, use the existing manual CI_AUDIT opt-in and review pip-audit's actual status and JSON-derived dependency evidence. The audit covers exact runtime pins and blocks on skipped, mismatched or incomplete results or known findings. A missing scan is not evidence of safety. Audit output is job-local and not a public artifact; retain independently reviewed evidence outside ephemeral CI if needed for release. No automatic schedule or external release is configured.

## M177 — native CI recovery
The Runtime manager checks workflow now follows the configured CI_RUNNER for same-repository changes; Go (with race-detector support), a C toolchain, and Python 3.12 must be preinstalled on that trusted native runner. The full hosted OS matrix is available via workflow_dispatch hosted_matrix=true; fork PRs remain hosted. A single native runner plus six cross-compiles does not replace native Windows/macOS/Linux acceptance. The previously failed hosted jobs reported no steps, so no source-level failure or billing diagnosis is established. Review the run annotation in GitHub and restore billing or register dedicated trusted runners. Native checks now run on main pushes too. No branch protection or billing settings were modified. Use isolated runner accounts and never allow untrusted code onto a personal machine.

### Observed M177 runner failure and fix
PR #64 workflow run 50213359632 started on the configured macOS self-hosted runner, successfully checked out the PR, and failed at Verify native toolchain with `go: command not found` (exit 127). The pinned setup-go action now runs on both hosted and self-hosted runners with an exact Go 1.26.10 toolchain in the runner-managed tool cache, avoiding a system installation or sudo. Go toolchain retrieval requires network access or a preloaded runner cache; the C toolchain for race tests and existing Python 3.12 on the service PATH still need to be available. See https://github.com/actions/setup-go and https://pkg.go.dev/golang.org/dl/go1.26.10. This corrects the observed missing-Go cause, not proof that the next job passes. The hosted matrix remains separately required.

### Hosted pip-cache post-step failure and fix (2026-12-18)

Public-repository run 50253151566 completed every check step in `verify (3.11)` and `verify (3.12)` and then failed in `Post Run actions/setup-python` with `Cache folder path is retrieved for pip but doesn't exist on disk: /home/runner/.cache/pip`. The workflow redirects pip's cache into the disposable job workspace (`XDG_CACHE_HOME=$CI_WORK/cache`, removed by the cleanup step), so `~/.cache/pip` is never created and the action's cache save step has nothing to store; the pinned `actions/setup-python` v5 revision reports that condition as an error and fails the job after a green check. The `cache: pip` and `cache-dependency-path` inputs were removed, so hosted jobs download wheels directly from PyPI on each run. The action only runs on GitHub-hosted runners; self-hosted runners keep using their preinstalled interpreters and the job-local cache. A contract test in `tests/test_ci_workflow_contract.py` asserts the action-level pip cache stays disabled while `XDG_CACHE_HOME` remains job-local. This is a workflow correction, not a passing hosted run — confirm with the next run.

### Skipped test failed the repository-tests gate (2026-12-18)

Private-repository run 50257078127 on the self-hosted macOS runner passed every check step and then ended with `fail`: `repository_tests` printed `OK (skipped=1)` because `test_powershell_syntax` in `tests/test_install_scripts.py` skipped when no PowerShell host was found. The qualification deliberately treats any unittest skip in a suite run as a failed check, so the whole `local_regression.py` run returned a non-zero exit. `tests/test_install_scripts.py` now falls back to the static script contract when `pwsh`, `powershell` or `bash` is unavailable instead of calling `skipTest`; behavioural bash checks still run on POSIX hosts and the PowerShell AST parse still runs where PowerShell exists. The gate itself was not relaxed.
