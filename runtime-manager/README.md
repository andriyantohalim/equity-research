# Runtime Manager development candidate

M157 introduces a strict JSON runtime manifest (JSON is a YAML subset), profile inheritance and a read-only content-bound installation plan. It is not an Agent Plugins manifest extension. Only the reviewed Equity Research `none` and `uv` providers are accepted; generic package managers and external application installation are deferred. The plan binds the platform, exact Python patch, package and requirements, state location, and operator-selected uv and dependency lock artifacts. A missing reviewed artifact blocks provisioning. No package binaries or host hooks are shipped in this batch.

M158 adds the standalone Go CLI and native/cross-build matrix. M159 stages an operator-reviewed uv executable by independently verified SHA-256, uses only its absolute path, installs a managed exact Python version into isolated state, and checks the resulting interpreter path and version. The initial bootstrap requires an operator-supplied trusted uv executable; automated release archive acquisition and independent Python-distribution hash evidence are not yet implemented. The uv provider uses its built-in Python distribution catalog, not an arbitrary URL from a manifest.

M160 uses an explicit platform-specific, fully pinned/hash-locked requirements file. Existing constraints are not equivalent to that lock. An operator must supply independently reviewed uv and lock digests, run `plan` and then explicitly invoke `apply` with the same inputs plus `--approve-plan`, `--trusted-uv-sha256`, and `--trusted-lock-sha256`. The manager rechecks the exact plan, creates an isolated environment, uses uv's hash-required binary-only sync, checks installed metadata and dependencies, runs actual synthetic analytics and export qualification, and probes MCP initialization/tool discovery for local-mcp. No generated or unreviewed lock is shipped. Use the human-controlled terminal only; this is not an MCP-accessible provisioning action or a proof of host consent. Network is used only by the approved uv subprocesses; the manager does not install arbitrary apps or change system Python.


## M161 — transactional runtime lifecycle

The manager uses a dedicated external state directory (host `PLUGIN_DATA` when supplied, otherwise an explicit path with an existing parent). It shares uv downloads and managed Python inside that state only. An atomic directory lock prevents concurrent apply operations. An interrupted process may leave a lock; inspect the process and state before manually removing the empty lock directory. Never delete unrelated data or automatically clear an active lock.

An environment is created at its final unique path and never relocated. A qualified `active.json` pointer is published only after actual checks succeed. Failed candidates remain available for manual diagnosis and the prior active pointer is preserved. The dependency identity is separate from the package identity; unchanged dependencies can be reused, but all installed metadata, dependency and synthetic qualification checks run again. A failed reuse blocks rather than silently replacing the environment. The receipt is advisory, not signed or proof of host acceptance.

Example operator workflow (replace paths, version and digests with independently reviewed values):
```text
runtime-manager plan --manifest ABS_MANIFEST --package ABS_PLUGIN --state ABS_STATE --profile local-mcp --python 3.12.PATCH --uv ABS_UV --lock ABS_LOCK
runtime-manager apply [same flags] --approve-plan PLAN_SHA256 --trusted-uv-sha256 REVIEWED_UV_SHA256 --trusted-lock-sha256 REVIEWED_LOCK_SHA256
```

The code and native matrix are candidates. No binary distribution, trusted uv catalog, complete cross-platform dependency locks, real clean-machine online install evidence, package-bundled launcher, MCP gateway, hook registration or automatic desktop onboarding has been qualified in M157–M161. M162–M166 must close those gaps. Windows and macOS runner results are required separately; cross-compilation alone does not establish native operation.

`go.mod` declares `toolchain go1.26.10`, the exact toolchain the native workflow provisions through `actions/setup-go`. Local builds therefore use the same compiler and standard library as CI instead of whichever Go release happens to be installed; `go 1.23.0` remains the declared language minimum. A machine without go1.26.10 needs either network access for automatic toolchain retrieval or a `GOTOOLCHAIN=local` override, which builds with the installed release instead and is not the qualified configuration.
