# Install Equity Research

One portable research-only package, two desktop hosts. Choose **one route per host**. Installation, actual skill invocation, deterministic runtime qualification and external provider authorization are separate checks. No route grants investment recommendations, personalized advice or trading actions.

## Choose your route

| Host | Without CLI (recommended for most users) | With CLI |
| --- | --- | --- |
| GitHub Copilot desktop | [B1: Register in Customize](#b1-github-copilot-desktop-without-cli) | [B2: Install with Copilot CLI](#b2-github-copilot-desktop-with-cli) |
| ChatGPT desktop (Work/Codex) | [A1: Open a local checkout or extracted source ZIP](#a1-chatgpt-desktop-without-cli) | [A2: Register with Codex CLI](#a2-chatgpt-desktop-with-cli) |

GitHub Copilot desktop is the more exercised host so far; the ChatGPT routes are documented but less exercised. No installed-host acceptance is recorded yet — see [current status](status.md).

For account-level ChatGPT installations (including web/mobile when supported), see [C: Private or managed installation](#c-chatgpt-account-or-workspace). After any route, follow [verification](#verify-the-installed-copy), then [optional full runtime setup](#optional-full-runtime-setup). "Without CLI" means no terminal commands are needed to register and install the plugin; full deterministic analytics may still require an authorized Python environment.

## Prerequisites and package layout

- Install the [GitHub Copilot app](https://github.com/copilot/app) or [ChatGPT desktop app](https://chatgpt.com/download/), sign in, and ensure the host and workspace allow custom plugins. CLI routes additionally require the corresponding authenticated Copilot or Codex CLI.
- Obtain GitHub read access to the repository; the browser, desktop host and CLI may authenticate separately. Do not put access tokens in URLs, screenshots or diagnostic records.
- No additional model API key, Python installation or paid market-data subscription is required merely to register the marketplace or invoke the offline smoke-test skill. Host account access and usage limits still apply.
- Use the intended source revision (normally main for development). Confirm the version in [the portable manifest](../plugins/equity-research/plugin.json); branch contents can change without an installed copy changing. Consult [release evidence](release-candidate.md) before distribution.

| Item | Value |
| --- | --- |
| Git marketplace source | `andriyantohalim/equity-research` |
| Git HTTPS URL | `https://github.com/andriyantohalim/equity-research.git` |
| Marketplace name | `equity-research` |
| Plugin name / Copilot marketplace identifier | `equity-research` / `equity-research@equity-research` |
| OpenAI marketplace catalog | [`.agents/plugins/marketplace.json`](../.agents/plugins/marketplace.json) |
| Copilot marketplace catalog | [`.github/plugin/marketplace.json`](../.github/plugin/marketplace.json) |
| Actual package root | `plugins/equity-research/` |
| Package manifests | [`plugin.json`](../plugins/equity-research/plugin.json), [`.codex-plugin/plugin.json`](../plugins/equity-research/.codex-plugin/plugin.json) |

The repository root is a marketplace, **not** the installable plugin root. Both catalogs point to the same package. Keep hidden directories and the complete skills, scripts, references, policies and assets intact.

## A1. ChatGPT desktop without CLI

1. In a browser, open the [repository](https://github.com/andriyantohalim/equity-research), select the intended branch/tag and choose **Code > Download ZIP**. Extract it using Finder or File Explorer. Alternatively use an authorized GitHub Desktop clone. Do not upload the repository ZIP as a plugin ZIP.
2. In ChatGPT desktop, enter Work or Codex and open the extracted/cloned repository root as a local project. It must contain the hidden `.agents/plugins/marketplace.json` catalog. Review the source before trusting it.
3. Fully quit and reopen ChatGPT desktop with that project available. Open **Plugins**, switch to the **Equity Research** marketplace, and install/enable the **Equity Research** plugin.
4. Open a fresh session in that project, select Equity Research and [verify the installed copy](#verify-the-installed-copy).

To refresh a ZIP-based installation, download the intended new revision, extract to a new folder, open that root and refresh/reinstall from that source. For a GitHub Desktop clone, fetch/pull the intended branch with the GUI. Restart the app and verify the installed version and source. Do not assume a new checkout automatically replaces an installed snapshot.

## A2. ChatGPT desktop with CLI

With Codex CLI available, register **one** marketplace source (Git-backed or local):

```sh
# Git-backed catalog
codex plugin marketplace add andriyantohalim/equity-research --ref main

# OR local catalog, from the repository root:
codex plugin marketplace add .

codex plugin marketplace list
```

For a local checkout, use an authorized `git clone https://github.com/andriyantohalim/equity-research.git` and change into its root first. For a Git-backed catalog, Git authentication must already work. The CLI registers the catalog, not proof of installation: restart ChatGPT desktop, choose the marketplace in Plugins, install/enable Equity Research and verify in a fresh session.

To update a Git-backed catalog:

```sh
codex plugin marketplace list
codex plugin marketplace upgrade equity-research
```

For a local clone on main, use `git pull --ff-only origin main` from the checkout. Restart, refresh or reinstall the plugin as needed, and repeat verification. Avoid duplicate registrations with the same marketplace name.

## B1. GitHub Copilot desktop without CLI

1. Sign in to GitHub Copilot desktop with an account authorized to read the repository.
2. Open **Customize**, then the marketplace settings control beside the marketplace dropdown. Add a marketplace using the bare source `andriyantohalim/equity-research` (or the Git HTTPS URL above). Do not use the direct plugin URL installer for the repository root.
3. Under **Customize > Browse**, select the newly added marketplace, find Equity Research and choose Install.
4. Under **Customize > Installed**, confirm Equity Research is enabled. In a fresh session select the plugin and verify.

Optional app shortcuts (review and confirm each separately):

- [Register the marketplace](https://github.com/copilot/app/launch?open=ghapp%3A%2F%2Fplugins%2Fmarketplace%2Fadd%3Fsource%3Dandriyantohalim%252Fequity-research)
- [Install from the registered marketplace](https://github.com/copilot/app/launch?open=ghapp%3A%2F%2Fplugins%2Finstall%3Fsource%3Dequity-research%2540equity-research)

To update, refresh the existing marketplace and update/reinstall the plugin using the available Customize controls. If the app build does not expose refresh, use the CLI route if available or consult host documentation. Reopen a fresh session and verify version and source.

## B2. GitHub Copilot desktop with CLI

The recommended CLI route registers the same marketplace:

```sh
copilot plugin marketplace add andriyantohalim/equity-research
copilot plugin marketplace browse equity-research
copilot plugin install equity-research@equity-research
copilot plugin list
```

Alternatively, install directly from the **package subdirectory**, not the repository root. Choose this instead of a duplicate marketplace installation:

```sh
copilot plugin install andriyantohalim/equity-research:plugins/equity-research
# OR from an authorized local repository checkout:
copilot plugin install ./plugins/equity-research
```

Open/restart Copilot desktop with the same account/configuration and inspect **Customize > Installed**. Enable/install from the marketplace in the desktop app if it does not expose the CLI-installed plugin. CLI installation alone does not prove desktop availability or invocation.

Update a marketplace-based install:

```sh
copilot plugin marketplace update equity-research
copilot plugin update equity-research
copilot plugin list
```

For a direct install use the plugin update command or reinstall from the intended package source as appropriate. For branch testing, the CLI supports marketplace source syntax `owner/repo#ref`; use a separate test configuration or remove the old registration only after reviewing the impact. A same-name marketplace cannot be registered under an arbitrary alias. Desktop support for branch syntax may vary.

## C. ChatGPT account or workspace

Local desktop marketplace registration does not automatically make the plugin available on ChatGPT web, mobile or another machine. Use an authorized account/workspace route where supported.

**Personal/private:** On ChatGPT web, if **Plugins > Add ZIP file** is available, import an authorized plugin ZIP (not the GitHub source ZIP). Obtain a reviewed plugin package from the maintainer, with all resources and hidden compatibility files, and review its source/version. Import creates a separate snapshot; it does not automatically sync. Alternatively use Plugin Creator, if available, and ask it to create a private plugin from the repository's `plugins/equity-research/` package, preserving skills and resources without publishing or adding trading actions. Authorize GitHub read access as needed. If it cannot import faithfully, do not treat the recreated package as qualified. Select and enable the resulting plugin in a fresh conversation.

**Managed workspace:** An authorized admin can open [Admin Console](https://admin.openai.com/), select the workspace, then **Plugins > Add > Import marketplace** (when offered). Use the repository URL `https://github.com/andriyantohalim/equity-research`, leave path empty for the catalog at repository root, select main or the intended revision, authorize GitHub access and review the import. Set the installation/access policy. Refresh a tracked Git source using the marketplace's Sync now option or scheduled sync. For manual uploads, use **Plugins > Add > Upload plugin** and a reviewed package ZIP, following the host's archive format. The [release staging procedure](release-candidate.md) describes the project's staging ZIP; staging is not permission to distribute or proof of host upload compatibility.

Web/mobile and account-level installations may not have access to local files or Python. Do not claim desktop equivalence or actual script execution without evidence.

## Guided setup after installation

When the host offers the plugin setup action, select it to invoke the bundled equity-research-setup skill. Otherwise explicitly select the installed plugin in a fresh conversation and ask "Run equity-research-setup". Marketplace registration is not an install event and a setup prompt is not proof of execution. Follow the actual readiness result; no automatic dependency installation is permitted without approval.

For developers and support, the setup workflow also exposes scripts/setup_runtime.py --observations OBS.json and optional --state-root for advisory persistence. No secret or trace should be pasted into public chat. See [guided setup](../plugins/equity-research/references/setup-workflow.md).

## Verify the installed copy

Perform this on each target app, even if you already tested another route or a local checkout.

1. Check the plugin is enabled, the installed version matches the intended manifest and the marketplace/source resolves to the correct revision. Record the host build, model, version, revision, install route and date where observable; record unknown values as unavailable.
2. In a fresh session, select Equity Research and ask: **Run the equity-research-smoke-test skill.** Expected marker: `EQUITY_RESEARCH_PLUGIN_READY`. No market-data lookup or investment recommendation. Check actual skill invocation; a marker alone is not evidence.
3. Ask a normal P/E definition without invoking the smoke-test skill; the marker should not appear. Follow [cross-host smoke tests](../tests/smoke-test.md) for further cases.
4. For full-runtime qualification, ask the host to resolve the actual installed package, enumerate skills, read the orchestrator and provider-discovery skills, check scripts and Python, run the full doctor, installation diagnostics and bundled synthetic fundamental analysis. Do not substitute a repository checkout, recreate missing scripts or claim simulated results. Record external provider availability and authorization separately without retrieving live data for this qualification.
5. Record PASS only for observed checks, FAIL for an executed check that fails, and BLOCKED for missing execution/access or evidence. A selectable plugin, successful clone, CLI listing, local test or plausible model response is not a full host pass. If blocked, use only the permitted clearly labelled preliminary factual fallback; do not claim verified analytics or report artifacts.

See [installed-host qualification](../plugins/equity-research/references/cross-host-qualification.md) and [delivery qualification](../plugins/equity-research/references/host-delivery-qualification.md) for repeat runs and evidence.

## Optional full runtime setup

A marketplace installation does not install Python dependencies. Supported interpreters are Python 3.11 and 3.12. Resolve the actual installed directory containing plugin.json, skills/ and scripts/; use that package or a trusted checkout for local testing, but distinguish the two. Do not write into immutable plugin caches. From the package root (use python3 instead of python if that is the supported interpreter on macOS):

```sh
python --version
python scripts/runtime_profile.py doctor
python scripts/installation_diagnostics.py
# With explicit approval; choose a fresh, writable external environment:
python scripts/runtime_profile.py setup --profile full --venv /absolute/path/to/new-venv --install
```

On Windows use a writable Windows path, e.g. `C:/Users/yourname/equity-research-venv`. Use the returned virtual-environment interpreter explicitly for the remaining commands (typically bin/python on macOS/Linux or Scripts/python.exe on Windows):

```sh
python scripts/runtime_profile.py doctor --require full
python scripts/installation_diagnostics.py
python scripts/runtime_qualification.py
```

The last block assumes the selected virtual environment interpreter is active or substituted for python. Add `--exports` to runtime_qualification.py for synthetic report verification. Full setup defaults to runtime-specific exact version constraints and binary wheels; developer setup requires the source checkout. Use only approved dependencies and constraints; see [managed runtime and recovery](../plugins/equity-research/references/runtime-qualification.md) for managed provisioning, reproducibility and receipts. The full profile covers analytics, reporting and guardrails; dev profile adds test dependencies in source checkouts. A local doctor/import pass does not establish host access, live data entitlement or report delivery. No supported executor means BLOCKED, not emulated output.

## Dependency install scripts (repository checkout only)

The helper scripts in `scripts/` wrap the runtime setup above so every pinned dependency lands in one isolated environment:

| Platform | Install | Uninstall |
| --- | --- | --- |
| macOS / Linux | `bash scripts/install.sh` | `bash scripts/uninstall.sh` |
| Windows (PowerShell) | `powershell -ExecutionPolicy Bypass -File scripts\install.ps1` | `powershell -ExecutionPolicy Bypass -File scripts\uninstall.ps1` |

Both installers look for a supported Python 3.11 or 3.12 interpreter on `PATH` and in the standard install locations. When none is found they offer to install Python 3.12 with Homebrew (macOS) or winget (Windows), then continue with the same environment: `scripts/runtime_profile.py setup --profile full --install` with the matching `constraints/runtime-3.1x.txt` file, a marker inside the virtual environment and verification with `doctor --require full`. Options: `--profile dev` (`-Profile dev`) for the test dependencies, `--venv PATH` for a different location, `--python PATH` to choose the interpreter, `--yes` (`-Yes`) to accept the Python install prompt, `--no-python-install` (`-NoPythonInstall`) to forbid installing Python, and `--dry-run` to print the commands without installing.

The uninstallers delete only a virtual environment carrying the installer marker (`--force` overrides that guard) plus generated Python caches, so the checkout is clean for a fresh installation. `--purge-output` also deletes generated research output directories; git history, source files and snapshots are never modified. Neither script registers the plugin in a host, modifies an existing Python installation or changes publication policy; the only host-level change is the optional Python 3.12 install you approve.

Windows note (observed 2026-12-22 on Windows 11, Windows PowerShell 5.1, Python 3.12.7): `scripts\install.ps1 -Profile dev` located the interpreter through the `py` launcher, created `.venv`, installed the pinned constraints and passed `doctor --require dev`. Windows PowerShell 5.1 drops embedded double quotes when it builds a native command line, so the installer keeps its Python probes quote-free; do not add quoted `-c` snippets to that probe. A CRLF checkout is not supported by the exact-content checks: `.gitattributes` pins LF, so re-checkout an older clone before running `scripts\validate.py` (see [local regression](local-regression.md)).

## Troubleshooting and maintenance

| Symptom | Action |
| --- | --- |
| Marketplace not visible in ChatGPT | Open the actual repository root, preserve .agents, restart and inspect Codex marketplace list if available. |
| Copilot reports unsupported protocol plugin@https | Register the bare Git source first, then use the registered plugin identifier; never prefix the Git URL with plugin@. |
| No plugin manifest | The repository is a catalog. Install its named plugin or use the actual subdirectory for a direct CLI install. |
| Authentication failure | Check account/repository permission. For CLI, verify authentication (Copilot /login if necessary); local git ls-remote tests Git credentials only. |
| Stale or duplicate install | Inspect current source and installed version, refresh the existing source, then update/reinstall; do not accidentally overwrite a separate test catalog. |
| Skill marker appears but no observed invocation | Record BLOCKED; check host support, package/source and fresh session. |
| Skills work but Python, scripts or dependencies are inaccessible | Record the specific limitation; qualify the actual installed runtime only if exposed. |
| No financial provider or artifact tools | Report availability and authorization independently; never invent data, calls or files. |

After qualification, see the [Quickstart](quickstart.md) for research prompts and synthetic demonstrations. To validate a source checkout, run `python3 scripts/validate.py` from the repository root and follow [local regression](local-regression.md). To remove a plugin use the host's installed-plugin controls; remove the marketplace only if no longer needed. Never delete a shared runtime or force-remove unrelated plugins to fix a stale install.

## Host documentation

- [OpenAI package and local marketplace setup](https://developers.openai.com/plugins/build/plugins)
- [ChatGPT plugin installation and ZIP uploads](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)
- [ChatGPT GitHub marketplace sync](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github)
- [GitHub Copilot desktop customization](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app)
- [GitHub Copilot CLI plugin reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
- [Copilot desktop deep links](https://docs.github.com/en/copilot/how-tos/github-copilot-app/open-with-deep-links)

Host UI labels and availability vary by build, account and policy. These are installation instructions, not evidence that a specific host build has passed acceptance.

### Unified runtime bootstrap

From the actual installed package run `python3 scripts/runtime_bootstrap.py --state-root /path/to/dedicated-state --show-selected`. An unsupported default Python does not end discovery. Standard macOS/Linux paths are checked; Windows and custom installations can supply trusted absolute `--candidate` paths. If no qualified runtime is ready, obtain explicit approval before repeating with `--install`. Reuse the same trusted dedicated state directory in later sessions; qualification is rechecked each time. Do not share interpreter paths. See [runtime qualification](../plugins/equity-research/references/runtime-qualification.md). The original explicit setup instructions remain available for diagnostics.

## MCP service candidate

For optional local stdio configuration and private-beta HTTPS deployment, see [MCP architecture](mcp-architecture.md), [deployment](deployment.md) and [installed-host acceptance](mcp-host-acceptance.md). These are explicit setup routes; neither the local nor remote service is registered automatically by the marketplace. Cloud linking is blocked until the actual OAuth integration and secure connection are verified. Do not weaken authentication to make the host discover tools.
