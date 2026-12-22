# Local regression baseline (M01)

GitHub Actions is optional. Run on a clean checkout using Python 3.11 or 3.12, with output outside the repository (or in an ignored directory). Hosted workflow failures, including jobs that never start because of billing, are covered in [GitHub Actions checks](github-actions.md).

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r plugins/equity-research/requirements-reporting.txt -r plugins/equity-research/requirements-guardrails.txt -r plugins/equity-research/requirements-testing.txt
python scripts/local_regression.py --out /tmp/equity-regression-UNIQUE
```

Windows (PowerShell), from the repository root — `python` replaces `python3` and the output directory must be a fresh path outside the checkout:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Profile dev
.venv\Scripts\Activate.ps1
python -m pip install coverage==7.10.7
python scripts\local_regression.py --out "$env:TEMP\equity-regression-UNIQUE"
```

The runner captures revision, exit codes, output digests, dependency inventory, the full unit suite, synthetic calculations and report reproducibility evidence. Install coverage==7.10.7 and, for the `lint` check, the ruff version from `plugins/equity-research/requirements-testing.txt` before running. Retain the entire fresh external output directory for the dual-Python release evidence collector. A skipped test, dirty tree or failed command blocks PASS. Retain the JSON locally; inspect logs for sensitive information before sharing. No live financial data, production key or paid CI required. A successful synthetic test run is not real-equity or host acceptance.

Line endings: the structural checks compare exact content, so the checkout must stay LF. `.gitattributes` sets `* text=auto eol=lf`, which keeps LF even where Git's `core.autocrlf=true` is the Windows default. Refresh a clone created before that file existed with `git rm --cached -r .` and `git reset --hard` (safe on a clean tree) if `scripts/validate.py` reports a modified skill preflight.

Observed gate result on one Windows host (2026-12-22, Windows 11, Windows PowerShell 5.1, CPython 3.12.7): 34 of the 36 manifest checks passed — structural checks, ruff, both unit suites, schema contracts, synthetic research, five-format rendering, report reopening, repeat-render reproducibility, publication denial and the performance budget. `plugin_tests` reached the 1200 s check budget under the coverage tracer and was aborted, so `coverage_gate` then failed closed on the incomplete coverage data (43% overall against a 70% floor). The same suite completes without coverage in 572 s on the LF checkout, against 1019 s on a CRLF checkout of the same code, so the extra time is the coverage tracer's per-subprocess cost on that host rather than a failing or hanging test. No manifest budget was changed here: raise `plugin_tests`' `timeout_seconds` in `scripts/qualification_manifest.py` only as a reviewed change, because it alters the manifest fingerprint recorded in release evidence.

Baseline status: NOT VERIFIED unless a retained regression result matches the exact candidate revision and supported Python environment. Earlier test logs do not certify a changed revision.

For a retained report directory, run `python plugins/equity-research/scripts/verify_reports.py --directory PATH` to reopen all five formats and validate audit/model hashes, order, rating and disclaimers. This does not certify visual layout, external formula recalculation or source truth.
