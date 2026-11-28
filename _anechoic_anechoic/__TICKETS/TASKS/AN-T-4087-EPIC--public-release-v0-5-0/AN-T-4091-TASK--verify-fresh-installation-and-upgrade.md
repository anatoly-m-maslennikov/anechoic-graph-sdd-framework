---
atom_family: TKT
atom_id: AN-T-4091
container:
  atom: AN-T-4087
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-11-28T08:08:02+00:00'
---
## Summary

Verify fresh installation and upgrade

## Work

Use AN-T-2072 and the sealed candidate. Replay INSTALL.md on a fresh
Project and upgrade a disposable Project from a supported prior
version. Use the documented upgrade path for the prior settings.

## Acceptance

Record source SHA, old and new image IDs, readiness, MCP initialization
and a real query. Verify the image actually changes on upgrade.
Preserve Project records, settings, port, data, and image retention.

Verify the documented rerun behavior and the pinned-image reuse
warning. Correct the Setup prerequisite list and the obsolete
repo-root project.toml reference in the Release guide.
