---
atom_family: SPEC
atom_id: AN-S-4733
container:
  component: C63
tier: 2
context:
  template: POLICY
  viewpoint: DevOps
relations:
  CONTRIBUTES_TO:
  - AN-S-3380
state:
  status: archived
  version: 2
  updated_at: '2026-11-30T12:38:49.199172+00:00'
---
## Summary

Retain resources after Local Release promotion

## Claim

### Prose Claim

Assign every completed runtime build a unique build tag. Replace it with
its verified candidate tag before removing the build tag. Production
promotion adds the production tag before removing the candidate tag.

After production is Ready and the candidate is tagged, clean up stopped
containers, build cache, and temporary paths. Prune Docker build cache
toward at most 4 GB used and at least 2 GB free. Purge temporary paths older
than 48 hours. Preserve shared locks, managed tool caches, and resumable
Atom Review state.

Purge obsolete Anechoic runtime images as the last cleanup action.
Keep the new production image and its immediate production predecessor.
Protect images referenced by any container or open release. Report
unverified image ownership and incomplete cleanup in the receipt.
