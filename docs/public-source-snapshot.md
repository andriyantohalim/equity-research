# Publishing a public source repository

The owner wants a public source repository so friends can test the plugin, with a public plugin distribution later. This note records why a **single-commit snapshot** is the way to do that, and how to produce one.

## Published (2026-12-18)

- Public repository: `andriyantohalim/equity-research` — one commit (835 files, MIT, author address is the GitHub noreply address). Every refresh replaces it with a new single commit, so read the current tip rather than any hash written here.
- Development repository: `andriyantohalim/equity-research-internal` (private; renamed to free the canonical name). Branch protection moved with it.
- Hash-free on purpose: each export writes a manifest beside the snapshot recording its source revision, source tree, snapshot commit and per-file SHA-256. Do not copy those hashes back into documentation, or the document will be one refresh out of date.
- To refresh: merge into `main` here, run the scan and exporter below, then force-push the single commit to the public repository.

## Why not simply flip this repository to public

1. **The history contains the legacy rating implementation.** `plugins/equity-research/scripts/thesis.py` mapped valuation gaps to a candidate `SELL`/`BUY`/`HOLD` rating with a review step until commit `81cac0d` (2026-12-12, "remove rating generation from distributed runtime") deleted it. That code is still readable in every earlier commit. `docs/release-compliance.md` says not to expose that history. Publishing the repository publishes it.
2. **History carries internal process material** — 583 commits of milestone scaffolding, merged branches and review notes that are not useful to a reader of the source.
3. Rewriting this history instead would invalidate the revision-bound evidence the release gate refers to, so a fresh snapshot is safer than a rewrite.

## History scan (2026-12-18)

`python3 scripts/history_scan.py --out report.json` scans added lines in every reachable commit for credential patterns and risky paths:

- **583 commits scanned, status `clean`** — 0 credential findings, 0 suspicious paths.
- One synthetic fixture value (`token="synthetic"` in a test) matches the generic secret pattern and is recognised as a placeholder.
- The largest objects in history are synthetic example fixtures (149 KB); no binaries, `.env`, key or credential files were ever added.

The scan is a pattern heuristic and does not prove absence of sensitive material. It reports findings; it is not a certification.

## Recommended layout

- Keep **this** repository as the development repository and rename it, e.g. `andriyantohalim/equity-research-internal`. That frees the canonical name.
- Create the public repository as **`andriyantohalim/equity-research`** from a snapshot. `docs/installation.md`, the README and `plugins/equity-research/plugin.json` already point at that name, so no documentation or test changes are needed.
- Refresh the public repository by exporting a new snapshot after each release-worthy change. Development can move to the public repository later; nothing here requires that.

## Procedure

```sh
# 1. On a clean checkout of the revision to publish, confirm the history is clean.
python3 scripts/history_scan.py --out /tmp/history.json

# 2. Build the snapshot outside the repository. It is one commit, no history.
#    Pass --author-email with a noreply address so a personal email is not published.
python3 scripts/export_public_snapshot.py --out /tmp/equity-research-public \
  --author-name "Andriyanto Halim" --author-email "6124286+andriyantohalim@users.noreply.github.com"
git -C /tmp/equity-research-public log --oneline     # exactly one commit, no parent

# 3. Free the canonical name (private repository keeps working; GitHub redirects the old URL).
gh repo rename equity-research-internal -R andriyantohalim/equity-research

# 4. Publish the snapshot as the public repository and push.
gh repo create andriyantohalim/equity-research --public --source /tmp/equity-research-public --push
```

The exporter refuses to run when the checkout is dirty, the history scan is not clean, or the target directory is inside the repository or non-empty. It writes `equity-research-public.manifest.json` beside the snapshot with the source revision, source tree, snapshot commit and per-file SHA-256.

## What the snapshot contains

Everything in the tree at the chosen revision — plugin package, scripts, tests, workflows, documentation — as one commit. It contains no earlier history, no pull-request metadata and no tags. Internal process notes (release gate, compliance checklist, beta procedures) are included as they are; trim them in the public repository if you prefer a reader-facing document set.

## Still required before public plugin distribution

A public source repository lets people read and test the code; it is not a distribution approval. The release-gate items in [release compliance](release-compliance.md) still apply: independent regulatory and marketplace review, privacy notice, data and dependency rights, host acceptance on real desktops, external beta feedback, and the coverage targets.
