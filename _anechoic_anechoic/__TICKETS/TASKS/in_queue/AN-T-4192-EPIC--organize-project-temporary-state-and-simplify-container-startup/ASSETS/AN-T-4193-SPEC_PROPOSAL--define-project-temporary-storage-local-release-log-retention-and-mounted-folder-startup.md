---
atom_family: TKT
atom_id: AN-T-4193
container:
  atom: AN-T-4192
priority: 2
context:
  template: spec_proposal
state:
  status: active
  version: 1
  updated_at: '2026-12-01T17:44:44.965816+00:00'
---
## Summary

Define Project temporary storage, Local Release log retention, and mounted-folder startup

## Proposed Spec

### Startup and global runtime settings

**S1.** The Operator supplies one required startup input, the absolute host folder to mount. Use one Projects directory bind and expose the directory at the same absolute path in the container. On this host the folder is `/Users/am/Documents/My_Repos`. Other hosts supply their own path.

**S2.** The mounted-folder startup flow checks for `.anechoic_global_runtime_settings.toml` directly at the mounted root. The container reads the same file. If the file is absent, the selected image supplies the defaults. If the file is valid, its declared values override the defaults. A retention-only file is valid and uses the image's startup defaults.

If the file is present but unreadable, malformed, or invalid, startup fails with a configuration diagnostic before the runtime serves traffic.

**S3.** Resolve the selected image to one immutable image ID for startup. The host launcher and container use that same image's default HTTP port when the settings omit an override. The launcher publishes the effective port and the runtime checks the published value before serving.

Use multi-Project mode for folder-only startup. Omit `container.mode` or set it to `projects`. Reject `project` before service readiness. Keep Project discovery within the mounted root and scope each Project's data and local state to that Project.

### Project temporary state and retention

**S4.** Use Project-relative paths. Put standalone image build scratch in `.anechoic_tmp/build/runtime_images/`. Put release staging in `.anechoic_tmp/release/staging/`. Keep release-owned image build scratch inside the owning run's staging directory so the same release owns recovery and cleanup.

Put disposable Local Release diagnostics in `.anechoic_tmp/logs/local_release/` and test output in `.anechoic_tmp/tests/runs/` and `.anechoic_tmp/tests/reports/`.

Keep Python caches under `.anechoic_tmp/python/`. Preserve owner and run identity. Keep existing release and test evidence readable during the transition.

**S5.** Global `[retention]` accepts two positive integer settings. `temporary_hours` defaults to 48 hours. `release_logs_days` defaults to 30 days.

On host Start, verify the running folder-only runtime in the selected Docker
context. Require its declared root and same-path bind to agree. If several
distinct verified roots admit the Project, refuse to choose one. Use the
Project root for a standalone release. Record the resolved root in the
release journal. Continue reuses the recorded root. Apply each threshold independently.

On Start and Continue, while holding the installation lock, expire eligible
scratch under `.anechoic_tmp/release/staging/` and `.anechoic_tmp/simple_local_release/`
before pending gates.
Use the temporary TTL from the recorded root. Preserve paths referenced by
any open release journal. Report cleanup failures and continue the release.

Expire retained archives and other Project temporary paths in completed
delivery cleanup. Preserve the existing Docker build cache policy.

Local Release cleanup gives eligible JSON test reports five extra days, preserves managed caches and locks, and preserves paths needed by an open release even after their TTL. For completed releases, the newest archive file determines when the run archive expires. Keep each transcript with its metadata until then.

### Local Release logs

**S6.** Store retained Local Release logs under `.anechoic_runtime/logs/local_release/<run-id>/`. Retain available build output for successful and failed builds, including builds started by `verify-image`, with the release run and image identity when available. Build failures remain diagnosable even when no image was produced.

**S7.** Before Local Release removes an owned stopped runtime or canary container, archive its available timestamped stdout and stderr and record its container ID, image ID, and exit code. Require a successful durable archive before removal. If export or persistence fails, report the failure and keep the stopped container available for retry. On Continue, retry the retained canary before starting a new one.

**S8.** Retained output remains readable after the source container or image is removed, until archive expiry. The archive captures output still available to Docker at export time. The archive does not promise recovery of output that Docker has already rotated or dropped.

### Formal acceptance conditions

- For valid mounted root `R` and selected image `I`, effective settings equal the image defaults if the canonical file is absent, or the image defaults overlaid with validated settings if it is valid. Any other file state fails startup before service readiness. A legacy filename or a file in a child Project does not participate in this lookup. A file that selects single-Project mode fails folder-only startup.
- For each owned container that Local Release removes, a durable record for that container and release run exists before removal. Exercise a successful export and a failed export. Prove that Continue archives and removes the retained canary before it launches a new one. Read the successful archive after removal.
- An age-based deletion requires an eligible path older than its applicable threshold and outside the protected set for open releases, managed state, and locks. Exercise both TTLs and resume an open release with protected staging and logs older than the thresholds.
- A write to one admitted Project changes only that Project's state. After
  restart, each Project resolves its state by its own canonical Project
  key. Roots outside the mount cannot read or write through the shared runtime.
- From a fresh host shell, verify that Start finds the running runtime's
  same-path mount, records that root, and uses its TTL. Verify refusal
  when distinct mounted roots admit the same Project.
- Verify pre-gate expiry under the installation lock on both Start and
  Continue. Verify that it preserves open-journal scratch, other Project
  temporary paths, and retained archives.
- Start disposable images with folder-only input for absent, valid, and invalid settings. Verify the image identity and effective HTTP port, including a retention-only file and an explicit image tag. Restart with two Projects under the same mount and verify each Project still resolves its own state. Exercise both successful and failed builds and verify the archived build output.

### Current Specs affected

Extend the path conventions in AN-S-1245 and AN-S-1342 while preserving their temporary-state boundary. AN-S-1159 already places retained logs in Project runtime state. Revise the fixed cleanup age in AN-S-4733 and add the log-before-removal condition. Align startup and settings declarations in C21, C45, C65, C81, and CS7.
