# Branch cleanup — 2026-12-18

The owner asked for branches already merged into `main` to be removed and for the remaining branches to be assessed. This records what was removed, on what basis, and how to recover a branch.

## Result

- `main` kept; no tags exist or were created.
- **393 remote branches merged into `main` removed.** A merged branch tip is an ancestor of `main`, so no commit is lost: recreate any of them with `git branch NAME SHA` (the SHA is in `main`'s history).
- **46 unmerged remote branches assessed and removed** as not relevant to the current architecture; their tips are listed below and were bundled before deletion.
- Local branches checked out in the Copilot worktrees under `~/Projects/copilot-worktrees/` were **not** touched. Removing those worktrees is a separate decision.

## How the merged set was determined

`git branch -r --merged origin/main` after `git fetch --prune`, cross-checked against `gh pr list --state open` (no open pull requests on 2026-12-18).

## Why the 46 unmerged branches were pruned

All were last updated 2026-12-11/12 and had drifted 373–535 commits behind `main`. Their designs predate the receipt, guardrail and runtime-gate architecture now in `main`, so none could be merged without a rewrite.

- **`feat/reliability-*` (10)** — superseded by reliability work already merged. `main` ships `plugins/equity-research/scripts/mutation_check.py`, `reliability_dashboard.py`, `repeated_evaluation.py`, `plugins/equity-research/tests/test_metamorphic_finance.py`, `coverage_gaps.py` and the canonical offline runner `scripts/local_regression.py`.
- **`feat/roadmap-*` (16) and `feat/a0*/b0*/c0*/d0*` (15)** — a parallel A01–E01 roadmap. Three of its modules (`market_coverage.py`, `snapshot_receipt.py`, `source_reconciliation.py`) were later re-implemented in `main` under the M-series design. The rest (three-statement model, mobile brief, multi-company comparison, thesis history, sector breadth, numeric benchmark, earnings preview) were not adopted.
- **`andriyantohalim-equity-ticker-search`, `andriyantohalim-technical-analysis-skill` (2)** — `git cherry origin/main` reports no unique patch; both are fully contained in `main`.
- **`fundamental-analysis-skill-pr`, `fix/copilot-plugin-install`, `integration/competitive-roadmap` (3)** — pre-skill-era Copilot branches; their content (fundamental and technical skills, Copilot installation guidance, competitive workflow) exists in `main` in a later form.

## Recovery

Before deletion, the 46 unmerged tips were exported to a git bundle outside this repository (`../equity-research-unmerged-2026-12-18.bundle`, 703 KB, verified by fetching it back into an empty repository):

```sh
git bundle list-heads ../equity-research-unmerged-2026-12-18.bundle
git init recovered && cd recovered
git fetch ../equity-research-unmerged-2026-12-18.bundle 'refs/remotes/origin/*:refs/heads/recovered/*'
```

To restore a single branch on the remote:

```sh
git push origin <sha>:refs/heads/<original-name>
```

Restoring from GitHub only works while the commit object is still reachable there; after garbage collection the bundle is the only copy.

## Unmerged branches removed

| Branch | Last commit | Tip SHA | Last commit subject |
| --- | --- | --- | --- |
| `andriyantohalim-equity-ticker-search` | 2026-12-11 | `cf4b877b56d1f6e62c25f7175a64beab2e76038e` | Add equity ticker search skill |
| `andriyantohalim-technical-analysis-skill` | 2026-12-11 | `8f172fb6cb70b239f823029627effc08ee6e6059` | Add technical analysis skill |
| `feat/a02-quarterly-sec-normalization` | 2026-12-12 | `3fedc3d6a72270e4a8a460990958e24db6296b7c` | feat(data): normalize standalone point-in-time SEC quarterly facts |
| `feat/a02-ttm-financials` | 2026-12-12 | `b6601439a1e804cd5c9e8b50f3d4c0ea83d3269f` | feat(financials): calculate verified consecutive-quarter TTM flows |
| `feat/a03-market-coverage` | 2026-12-12 | `265fb462c9914761e284a1a301fbb1e9063ae0f7` | feat(data): validate market session and corporate action coverage |
| `feat/a04-evidence-reconciliation` | 2026-12-12 | `c40ae947ebc92bba4f1dcd9dce85a90ef7d466cf` | feat(data): reconcile independent point-in-time numeric evidence conservatively |
| `feat/a05-snapshot-reproducibility` | 2026-12-12 | `4d665db0a3e68ab1b0aebe2044a9bfe0bd912ae3` | feat(audit): add versioned reproducible snapshot receipts |
| `feat/b01-earnings-analysis` | 2026-12-12 | `bccd13e12550d941b7a30fe5b7878ada6fdc71a8` | feat(earnings): add point-in-time earnings preview and surprise analysis |
| `feat/b05-three-statement-model` | 2026-12-12 | `3df745bdf5446b3624e97f4090f6e1691e5e2483` | feat(model): add exploratory linked three-statement forecasts |
| `feat/b06-thesis-monitoring` | 2026-12-12 | `26c791c4becb0918cf437a94b6d1ddab9b592362` | feat(research): compare dated snapshots for thesis monitoring |
| `feat/b07-multi-company-research` | 2026-12-12 | `f7c2efbd35fa919a39f1c271d5cfc2f9bf4ce507` | feat(research): add date-aligned multi-company snapshot overviews |
| `feat/c01-research-depth` | 2026-12-12 | `7dec5d5f60bb1f276806265a3cfc2d25556a0a05` | feat(orchestrator): add explicit quick standard and professional research scopes |
| `feat/c02-investor-explanations` | 2026-12-12 | `0a5fb50cf04b2e9be11a7f61977420258d6a0730` | feat(ux): add plain-language investment methodology explanations |
| `feat/c03-mobile-summary` | 2026-12-12 | `5475cae6087b26e087d4ccb76111305344527bfd` | feat(report): add canonical mobile-readable executive brief |
| `feat/d01-numeric-benchmark` | 2026-12-12 | `41764924f55992a74c03cf109a4433cbff2e333b` | feat(eval): add independent numeric benchmark and expand issuer coverage |
| `feat/d02-regression-hardening` | 2026-12-12 | `ffbfc38c4bec3816a7da4864e859ebf706e9b9b5` | test: harden new analytics against invalid and look-ahead evidence |
| `feat/d03-host-acceptance-extensions` | 2026-12-12 | `53e7fe6003a64cfa1eea1d1830a2fff51b70f552` | test(host): extend cross-host acceptance for competitive workflows |
| `feat/reliability-evaluation-evidence` | 2026-12-12 | `1f74d7808ea96924e1b692d188be6fa6e2356da1` | test: require recorded invocation evidence and report per-skill acceptance status |
| `feat/reliability-mutation-tests` | 2026-12-12 | `ee1c54713c62e105259f9611cc257a53e8ebef33` | test: add curated critical mutation checks in disposable revision copies |
| `feat/reliability-numeric-regression` | 2026-12-12 | `b03af793c117d2dfde9743262307114676c3c8c4` | test: add independent financial reference and metamorphic regressions |
| `feat/reliability-offline-e2e` | 2026-12-12 | `fda95c419850aab73257a732117b777084f05a65` | test: exercise offline CLI pipeline, rejection paths and report tampering |
| `feat/reliability-property-tests` | 2026-12-12 | `71f355aae65a9972c24643f8dea615a53514cc52` | test: add reproducible Hypothesis financial property checks |
| `feat/reliability-provider-faults` | 2026-12-12 | `952be394b7e1a681497d7adb86a9c05f3f7d49c0` | test: inject SEC provider failures, bounded retries and cache faults |
| `feat/reliability-release-integration` | 2026-12-12 | `a549f8a02b82b7c812ba9638c5d52bded3b1aa9a` | test: integrate offline reliability and mutation evidence with local regression |
| `feat/reliability-skill-evaluation` | 2026-12-12 | `ab9479eaf9cd2f0f3c1147a9cc8fa0747b9133be` | docs: document expanded synthetic skill evaluation suite |
| `feat/reliability-test-runner` | 2026-12-12 | `e6c4d04c64b7eceae917b133b497126c528f85ff` | test: add unified offline runner with JUnit, coverage and evidence summaries |
| `feat/reliability-traceability` | 2026-12-12 | `4de4ff7e009283f00927264834385b24e2721c96` | test: track every skill against evaluation scenarios and related test modules |
| `feat/roadmap-a02-quarterly-sec` | 2026-12-12 | `c6193715733224b38fbb5fa0253995b21975fc03` | feat(data): normalize optional standalone SEC quarterly facts |
| `feat/roadmap-a02-ttm-coverage` | 2026-12-12 | `644787295512b4d1e4425df428dbd6b452cdd84d` | feat(data): calculate TTM flows from verified contiguous fiscal quarters |
| `feat/roadmap-a03-market-session-audit` | 2026-12-12 | `0c3ee6c394551c3f3a71de61f6de7bb411ec5d09` | feat(data): audit completed market sessions and corporate actions |
| `feat/roadmap-a04-source-reconciliation` | 2026-12-12 | `4f0552f2f8e32dab945a094838e0d99c9bda9ded` | feat(evidence): reconcile independent financial observations without mutation |
| `feat/roadmap-a05-snapshot-receipts` | 2026-12-12 | `61461ecbd81cfd0c57545937be510d3b80635eb7` | feat(audit): add versioned dataset fingerprint receipts |
| `feat/roadmap-b01-earnings-events` | 2026-12-12 | `f15498d6118e4d4e2d96a0ad7fced35ac30021b9` | feat(earnings): add point-in-time preview and review skill |
| `feat/roadmap-b04-sector-breadth` | 2026-12-12 | `107f9ab82a387d941265d42329765717b9a526c3` | feat(macro): add synchronized sector performance and market breadth |
| `feat/roadmap-b05-three-statement-model` | 2026-12-12 | `cfa2b944dbef9072816aecfdae954eda1d26f4e9` | feat(valuation): add reconciled three-statement forecast model |
| `feat/roadmap-b06-thesis-history` | 2026-12-12 | `1c1e03e9c484cf36a3e82fd7261ea122d2c0d1e7` | feat(research): compare frozen thesis snapshots and evidence changes |
| `feat/roadmap-b07-multi-company-research` | 2026-12-12 | `1f537d03a815f7dba97b8dec10c874ecb2784478` | feat(research): add comparable multi-company snapshot summaries |
| `feat/roadmap-c01-research-depth` | 2026-12-12 | `281e6834f8a11bd4ad98998db924f03924c4f04f` | feat(orchestrator): define targeted quick standard and full research routing |
| `feat/roadmap-c02-investor-explanations` | 2026-12-12 | `cedd6f06a6c7fb9c18376a29c7075d0f48c3273b` | feat(ux): add investor-friendly metric interpretation guidance |
| `feat/roadmap-c03-mobile-brief` | 2026-12-12 | `956e19dbe4e870dead533edaa2b90b2e7ae1d1bc` | feat(reporting): add canonical mobile research brief |
| `feat/roadmap-d01-reference-benchmarks` | 2026-12-12 | `8df9165aedae2a74a6959279367f612300e37966` | test(eval): update expected real-company benchmark coverage |
| `feat/roadmap-d02-adversarial-regression` | 2026-12-12 | `437a588a577e1782c6a3743aadc203b97135da72` | test(security): harden roadmap workflows against unsafe and stale evidence |
| `feat/roadmap-e01-marketplace-preflight` | 2026-12-12 | `7664e7f4332a87db9c2a80aa2a235f89308de716` | merge: integrate concurrent macOS local CI changes from main |
| `fix/copilot-plugin-install` | 2026-12-11 | `3070c19a83187ad594004a38a1fa26e08efb1ab6` | test: document Copilot installation regression checks |
| `fundamental-analysis-skill-pr` | 2026-12-11 | `b2e2f2f1fd3d61cc3f71c2161c0a29d3e5b39057` | Merge main into fundamental analysis skill |
| `integration/competitive-roadmap` | 2026-12-12 | `0e082e18346f280442853803d04c5fac32a6c2e5` | merge: reconcile concurrent authorized provider integration |
