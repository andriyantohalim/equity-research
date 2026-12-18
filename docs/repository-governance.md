# Repository governance (M116)

Keep main as the canonical private integration branch. Use one milestone branch per feature, preserve commits, run the complete pinned Python 3.11/3.12 matrix, and open one final integration PR. Resolve conflicts explicitly; never bypass failed or missing checks.

Owner actions still required: configure the release-staging environment with required reviewers and main-only deployment; review access, runner isolation and credentials; independently approve licenses, privacy notice and release evidence. These are configuration recommendations, not observed settings. Observed 2026-12-18: the GitHub API reported `Branch not protected` for `main`; protection was then configured the same day — pull request required, `verify (3.11)` and `verify (3.12)` required from the GitHub Actions app, force pushes and deletions blocked, administrator bypass still enabled (`enforce_admins=false`). Required checks cannot report while the single self-hosted runner is backlogged, so an administrative bypass is possible and is not a passing CI result.

Run scripts/audit_repository.py --base main --out NEW.json for read-only branch divergence, worktree and tag inventory. Remote refs may be stale. Before considering cleanup verify remote state, open PRs, worktrees and rollback requirements. Do not automatically delete branches, tags or Git history. Retain milestone history and candidate evidence privately. The owner-directed cleanup of merged and superseded remote branches on 2026-12-18 is recorded in [branch cleanup](branch-prune-2026-12-18.md).

No release tags or marketplace submission are created by development tooling. Review SECURITY.md for incident reporting.

CI external actions are pinned to full commit SHAs resolved from their upstream v4/v5 refs. Review upstream changes before updating pins; immutable references reduce tag substitution risk but do not certify upstream code or runner integrity.
