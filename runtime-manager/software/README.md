# Engineering software providers (development SDK)

Separate from the Equity Research Python bootstrap. M167 installs only explicitly approved, locally supplied portable ZIP archives, identified by an independently reviewed SHA-256. It validates member paths, decompressed sizes, case collisions and regular files, extracts into a new dedicated state directory, and verifies installed content. No network download, post-install scripts, system modification, symlinks or overwrite. ZIP only initially; tarballs and vendor installers require separate reviewed handling. This is a same-user local trust model, not protection from a malicious administrator. No provider is invoked by hooks or automatically by the Equity Research plugin.

M168 provides exact-ID/version Windows WinGet plans and a user-scope interactive apply API. The executable must be independently hash-reviewed; no acceptance flags, forced install, hash bypass or automatic elevation. WinGet's repository and dependencies are not cryptographically pinned by this SDK. Successful install exit is only a candidate; verify actual software and licenses independently. See https://learn.microsoft.com/en-us/windows/package-manager/winget/install.

M169 supports Homebrew core formula metadata inspection and human-executed formula plans on macOS/Linux. Homebrew does not guarantee an exact patch from a versioned formula name, so automatic apply is deliberately withheld. No casks/taps or automatic updates/upgrades. Verify the resolved formula and dependencies first; see https://docs.brew.sh/Versions and https://docs.brew.sh/Manpage.

M170 supports Linux Debian/Ubuntu APT exact-version simulation and an explicit manual system-install handoff. It does not execute privileged changes or assume all Linux distributions use APT. Review the entire simulation and distro/source trust before installing. No automatic privilege escalation, repository changes, unsigned package acceptance or rollback claims.

M171 provides local Docker pull/start/inspect/stop plans for explicitly digest-pinned images and owned container IDs. It rejects remote endpoints; only a Linux daemon is accepted. Start uses no network, ports, mounts or devices, non-root user, read-only root, bounded resources and no implicit pull; stop checks instance label, image and ID first. The operator supplies reviewed Docker executable, socket, image digest and instance owner ID. No daemon or container is provisioned by plugin installation. See https://docs.docker.com/reference/cli/docker/container/run/.

M172 discovers operator-supplied absolute executable paths without ambient PATH search. KiCad CLI, FreeCAD command-line executable, CMake, Ninja and ngspice use fixed, bounded version probes after explicit review and SHA-256 verification. Exact reported versions are required; output format variants fail closed. A version observation is not application functionality or licensing qualification.

M173 verifies portable vendor SDK archive inventory and binds ARM/RISC-V GCC, CMake and Ninja version probes to its approved executable members. It does not run vendor setup scripts, install drivers, accept licenses, execute compilers against user projects or claim target support. Vendor SDKs requiring tarballs, proprietary installers, registry modifications or online initialization remain manual. Actual compiler/linker and target-board qualification are separate.

M174 provides Linux sysfs VID/PID observations and reviewed Windows PowerShell/macOS system_profiler inventory probes. Only deduplicated vendor/product IDs are returned; serials, instance IDs, paths and raw output are withheld. Detection is not device authorization, driver compatibility or proof of physical access. Driver planning verifies an operator-supplied artifact digest but deliberately requires independent signature/compatibility review and manual privileged installation. No device I/O, driver execution, firmware flashing or permission changes.

M175 aggregates caller-supplied, explicitly named plugin/instance archive receipts and native executable observations into a redacted runtime inventory. Archive content is checked live; native executable presence/hash is not qualification. It does not enumerate other host data directories, execute applications, synchronize mutable environments or authorize shared writable state. Inventory entries are advisory and carry no host acceptance claim.

## M176 — SDK and operator CLI

The reusable Go package software is independent of the host application and of Python. The separate software-manager candidate CLI is built with go build ./cmd/software-manager from runtime-manager/. It is intentionally not an MCP tool, hook action, or automatic dependency of Equity Research. Every executable probe or installation action prints a plan and requires a terminal-only, action-bound confirmation. The low-level library assumes a trusted local operator and must not be exposed directly to an LLM as an approval bypass.

| CLI operation | Request |
|---|---|
| archive-plan / archive-install | ID, Version, Source, SHA256, State |
| archive-verify | Plan, Receipt |
| native-plan / native-inspect / winget-install | NativeRequest |
| docker-plan / docker-apply | DockerRequest |
| app-plan / app-probe | AppRequest |
| sdk-plan / sdk-probe | Plan, Receipt, Tools |
| usb-list | Linux only, no request |
| usb-plan / usb-probe | USBProbeRequest |
| driver-plan | DriverRequest |
| inventory | InventoryRequest |

Use --request ABS_JSON_FILE. Example portable archive request:
```json
{"ID":"arm-toolchain","Version":"14.2.1","Source":"/absolute/reviewed/toolchain.zip","SHA256":"REPLACE_WITH_INDEPENDENTLY_REVIEWED_SHA256","State":"/absolute/dedicated/plugin-state"}
```
The placeholder is intentionally rejected. First inspect archive-plan, then run archive-install yourself in a terminal and keep the JSON receipt. For a previously installed archive use archive-verify with the saved Plan and Receipt. For Homebrew and APT the plan is manual-only; inspect the provider output and execute through approved native admin workflow. No automatic uninstall of system packages or removal of containers/volumes. A timeout may leave an external operation incomplete; inspect manually, never infer rollback. Application and SDK probes check reported versions only, not functional compatibility.

The SDK remains incubated in this repository under its existing Go module. A consumer may pin a reviewed checkout and use a local Go module replace directive; no independent repository/tag, signed binary distribution or public release is created. AssessRelease requires the exact revision, 12 target/binary digests and independent review evidence; it never authorizes release. CI builds both CLI targets and runs unit/subprocess tests. Real package-manager installation, Docker daemon execution, vendor compiler/linker and USB/driver acceptance must be observed separately on relevant hardware. No generated evidence or fixture run counts as such acceptance.

Use release-assess --request ABS_EVIDENCE_JSON for the independent release consistency check. It exits nonzero if required evidence is missing.
