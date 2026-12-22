# Current status

Revision-bound snapshot of what this repository can currently claim. It is a manual summary, not a release approval, a host acceptance result or a legal opinion. Update it when the candidate revision or the blockers change.

- Candidate: plugin **0.99.19**, 50 skills, 131 evaluation cases (`plugins/equity-research/plugin.json`).
- Licence: MIT for the source code (`LICENSE`); market-data and dependency rights are separate and still under review.
- Detailed evidence: [release candidate](release-candidate.md), [release readiness M186](release-readiness-m186.md), [release compliance](release-compliance.md), [licensing review](licensing-review.md).

## Verified locally and offline

Deterministic, synthetic checks that a clean checkout can reproduce without market data, credentials or paid CI:

```sh
python3 scripts/validate.py
python3 -m ruff check .
python3 -m unittest discover -s plugins/equity-research/tests -v
python3 -m unittest discover -s tests -v
python3 scripts/local_regression.py --out /fresh/external/directory
```

`local_regression.py` is the canonical gate: it runs the unit suite under coverage, the schema contracts, the synthetic research and five-format rendering pipeline, repeat-render reproducibility, the fail-closed publication smoke test and the performance budget, and records each command's exit code. See [local regression](local-regression.md).

Local Windows developer run (2026-12-22, Windows 11, Windows PowerShell 5.1, CPython 3.12.7, `scripts\install.ps1 -Profile dev`): the installer created `.venv` and passed `doctor --require dev`; `scripts/validate.py`, `ruff check .`, the plugin unit suite and the repository unit suite exited 0 with no skipped test. Three Windows defects were found and fixed by that run ([changelog](../CHANGELOG.md)): the PowerShell interpreter probe, CRLF-tolerant skill preflight comparison and `git archive` line-ending conversion in the public snapshot export. The canonical `local_regression.py` gate did **not** pass on that host: 34 of 36 checks passed, but `plugin_tests` hit the 1200 s check budget under the coverage tracer and `coverage_gate` then failed closed on the incomplete coverage data. The suite itself passes without coverage in 572 s on the LF checkout (1019 s on a CRLF checkout). The manifest budget was left unchanged; see [local regression](local-regression.md) for the measurement. This is one developer machine with one Python version — it is not the opt-in hosted Windows workflow, not dual-Python matrix evidence, not host acceptance and not CI evidence.

Dependency audit (2026-12-18, online, local): `pip-audit 2.9.0` against the regenerated `runtime-3.11/3.12.txt` and `ci-3.11/3.12.txt` reports no known vulnerabilities. The `CI_AUDIT` workflow step remains opt-in and has not run for this revision.

These results prove internal consistency only. They do not verify live market data, source accuracy, independent review or host behaviour.

## Not verified

| Area | State | Where |
| --- | --- | --- |
| Installed-host acceptance (ChatGPT desktop, Copilot desktop) | not performed | [host acceptance](mcp-host-acceptance.md), [cross-host qualification](../plugins/equity-research/references/cross-host-qualification.md) |
| Legal and regulatory review (Singapore FAA and target markets) | not performed | [release compliance](release-compliance.md) |
| Marketplace policy review and submission | not performed | [marketplace review](marketplace-review.md) |
| Market-data and dependency rights review | outstanding | [licensing review](licensing-review.md) |
| Privacy notice | draft only | [privacy draft](privacy-draft.md) |
| Real-equity benchmark data and independent source review | outstanding | [release candidate](release-candidate.md) |
| Linux and Windows qualification | opt-in workflows not observed; one local Windows developer run only (see above) | [GitHub Actions checks](github-actions.md) |
| External private beta | not launched | [private beta](private-beta.md) |

Owner-reported informal testing so far: GitHub Copilot desktop, with little ChatGPT desktop exercise. Informal use is not recorded acceptance evidence and does not change the table above.

## Branch protection

`main` is protected (configured 2026-12-18): a pull request is required, the `verify (3.11)` and `verify (3.12)` checks must pass, and force pushes and branch deletion are blocked. Administrator bypass stays enabled on purpose (`enforce_admins=false`), so protection is a guardrail rather than an absolute gate, and a merge made with bypass is not CI evidence. The `CI_RUNNER=self-hosted` runner is a single machine with one job slot, so required checks report only as fast as its queue drains.

## Public source repository

The public source repository is `andriyantohalim/equity-research` (MIT, one commit). It is a sanitised snapshot, not this history: this development repository is `andriyantohalim/equity-research-internal` and stays private because its history still contains the removed rating implementation. Procedure and refresh steps: [public source snapshot](public-source-snapshot.md).

## Open owner actions

1. Keep the self-hosted runner available; confirm a green `verify (3.11)` and `verify (3.12)` run for each candidate revision.
2. Configure the release-staging environment with required reviewers and `main`-only deployment.
3. Record the data-rights and dependency review for the exact staged archive.
4. Approve a privacy notice.
5. Refresh the public snapshot after each change that friends should test, and record their feedback as external beta evidence.

## Next gate

The candidate stays research-only and unreleased until an exact revision has recorded reviewer evidence for every row in "Not verified" and the release checklist in [release compliance](release-compliance.md) is satisfied. A merge into `main`, a passing CI run or a version bump is not a release, and none of the metadata in this repository implies acceptance.

See [repository governance](repository-governance.md) for branch, history and cleanup rules.
