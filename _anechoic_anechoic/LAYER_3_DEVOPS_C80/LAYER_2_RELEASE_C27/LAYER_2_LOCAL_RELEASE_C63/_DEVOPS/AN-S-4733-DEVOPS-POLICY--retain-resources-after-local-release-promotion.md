---
atom_family: SPEC
atom_id: AN-S-4733
container:
  component: C63
tier: 2
context:
  template: POLICY
  lens: DevOps
relations:
  CONTRIBUTES_TO:
  - AN-S-3380
  IS_REPLACEMENT_FOR:
  - AN-S-4733@2
  - AN-S-4733@3
  - AN-S-4733@4
  - AN-S-4733@5
state:
  status: active
  version: 6
  updated_at: '2026-12-01T19:40:36.091824+00:00'
---
## Summary

Retain resources after Local Release promotion

## Claim

### Prose Claim

Assign every completed runtime build a unique build tag. Replace it with
its verified candidate tag before removing the build tag. Production
promotion adds the production tag before removing the candidate tag.

On host Start, verify the running folder-only runtime in the selected Docker
context. Require its declared root and same-path bind to agree. If several
distinct verified roots admit the Project, refuse to choose one. Use the
Project root for a standalone release. Record the resolved root in the
release journal. Continue reuses the recorded root.

Before pending gates on Start or Continue, acquire the installation lock
and expire eligible scratch under `.anechoic_tmp/release/staging/` and `.anechoic_tmp/simple_local_release/`. Use
the temporary-state TTL from the recorded settings root. Protect paths used
by open release journals. Report blocked paths or cleanup failures and proceed
with the pending release phases.

Before pending gates, retire only proven obsolete production images owned by
this Project. Verify the current running production container and Ready
history. Keep the current and last distinct Ready images, all images referenced
by open runs, and images used by any container. If evidence is missing or
ambiguous, retain the affected resources and report it. Archive available
container output before removing an eligible stopped container. Remove images
only after the stopped-container pass. Keep other Projects' resources.

Archive expiry and cleanup of other Project temporary paths occur after
completed delivery. Apply the existing Docker build cache policy.

After production is Ready and the candidate is tagged, clean up stopped
containers, build cache, and temporary paths. Prune Docker build cache
toward at most 4 GB used and at least 2 GB free. Apply the temporary-state TTL from the target runtime's global settings. The default is 48 hours. Use the mounted root for a mounted runtime and the Project root for a standalone release. Give eligible JSON test reports five extra days. Preserve shared locks, managed tool caches, resumable Atom Review state, and evidence used by open releases.

Archive available build output by release run. Before removing an owned stopped runtime or canary container, archive its available timestamped output with its container ID, image ID, and exit code. Keep the container and report the failure if the archive cannot be saved. Retry a retained canary before starting another one on Continue.

Archive the available timestamped stdout and stderr from the same export.
A partial capture does not authorize removal.

If removal fails after export, retain the container and the saved archive.
Keep earlier archives when a retry saves more output for the same container.
A temporary path referenced by any open release stays protected.

Keep each run's archived logs and metadata under `.anechoic_runtime/logs/local_release/`. The archive TTL defaults to 30 days. For completed releases, measure that TTL from the newest archive file in the run. Preserve open-release archives.

Purge obsolete Anechoic runtime images as the last cleanup action.
Keep the new production image and its immediate production predecessor.
Protect images referenced by any container or open release. Report
unverified image ownership and incomplete cleanup in the receipt.
