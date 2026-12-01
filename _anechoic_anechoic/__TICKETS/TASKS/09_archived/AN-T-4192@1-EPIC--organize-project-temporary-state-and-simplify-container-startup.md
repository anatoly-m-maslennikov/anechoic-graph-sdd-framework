---
atom_family: TKT
atom_id: AN-T-4192
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
state:
  status: archived
  version: 1
  updated_at: '2026-12-01T10:45:21.173310+00:00'
---
## Summary

Organize Project temporary state and simplify container startup

## Outcome

The Operator starts the selected container image with one input, the folder to mount. The runtime uses global settings from the root of that folder when present. When the file is absent, it uses defaults delivered in the image. Local Release retains build and container logs across Docker cleanup and groups disposable files by purpose.

## Tasks

- [ ] Organize Project temporary files. Group build scratch, release staging, test runs and reports, and disposable diagnostics under `.anechoic_tmp/`. Keep the declared Python cache path. Protect locks, active workspaces, and evidence used by an open Local Release. Switch producers, readers, and cleanup rules together.
- [ ] Archive Local Release logs. Save complete available build output with the release run and image identity. Export timestamped stdout and stderr before removing an owned runtime or canary container. Record the container ID, image ID, and exit code. Keep a stopped container for retry when export fails. Retain the archive under `.anechoic_runtime/logs/local_release/`.
- [ ] Define global runtime settings and TTLs. Read the optional `.anechoic_global_runtime_settings.toml` at the mounted root. Validate overrides against defaults included in the selected image. Give disposable state and retained release logs separate TTLs. Preserve the current 48-hour scratch default and the existing exceptions for open runs and test reports.
- [ ] Use the mount folder as the only startup input. The selected image discovers the optional mounted-root settings and uses them when valid. Missing settings use the image defaults. Invalid settings fail with a configuration diagnostic. For this host, the mount folder is `/Users/am/Documents/My_Repos`. Keep Project selection and Project data scoped to each repository.

## Verification

- Start a disposable image with just the mount folder. Prove that mounted settings take effect when present, image defaults take effect when absent, and invalid settings produce a diagnostic.
- Exercise build success and failure, canary removal, obsolete container removal, and archive failure. Read the retained logs by run, container, and image identity after cleanup.
- Exercise TTL expiry and Local Release resume with fixtures. Verify that cleanup preserves active artifacts, existing locks, and retained log records within their configured TTL. Keep the current production listener during verification.
