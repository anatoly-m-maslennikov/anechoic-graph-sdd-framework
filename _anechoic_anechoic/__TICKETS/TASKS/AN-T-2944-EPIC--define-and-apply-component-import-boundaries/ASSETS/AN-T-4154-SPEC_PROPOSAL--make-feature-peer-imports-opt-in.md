---
atom_family: TKT
atom_id: AN-T-4154
container:
  atom: AN-T-2944
priority: 2
context:
  template: spec_proposal
state:
  status: in_queue
  version: 1
  updated_at: '2026-11-30T10:28:19.565429+00:00'
---
## Summary

Make Feature Peer Imports opt-in

## Proposed Spec

A peer import goes from one Feature to a sibling Feature under the
same parent in the Project Structure. **Peer Imports** controls what
the importing Feature may import.

- **Forbidden** is the default. Reject imports from any Module in the
  Feature's subtree to a peer Feature.
- **Allowed** permits a Module directly in the importing Feature's root
  to import the peer Feature's root `__shared` entry when Code Access
  permits that specific dependency. Modules in descendant Packages
  cannot use this permission.

Allowed Layer dependencies remain available at any depth in the
importing Layer. Existing Code Access and Layer ordering apply. For
example, any Module under `TOOLS/` may import `Adapters/__shared` when
that Layer dependency is allowed.

## Verification

Check the same `TOOL1` to `TOOL2/__shared` import from the Feature root
and from a nested Package. Only the root import passes, and only with
both **Allowed** and the required Code Access. Check that an allowed
Layer import passes from both depths.
