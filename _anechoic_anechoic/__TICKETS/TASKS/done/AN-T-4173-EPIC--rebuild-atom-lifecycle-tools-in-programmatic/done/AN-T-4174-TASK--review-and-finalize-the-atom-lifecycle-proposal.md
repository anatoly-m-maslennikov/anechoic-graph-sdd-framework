---
atom_family: TKT
atom_id: AN-T-4174
container:
  atom: AN-T-4173
priority: 2
context:
  template: task
  label: Task
state:
  status: done
  version: 1
  updated_at: '2026-11-30T21:30:14.214930+00:00'
---
## Summary

Review and finalize the Atom lifecycle proposal

## Work

Review AN-T-4172@1 against the Operator's input. Cross-check the affected Specs with one another. Resolve the open replacement, Version, archive, and placement decisions before implementation.

- Use three L1 Adapters. Atom File Reader includes File Search. Atom File Writer writes files. Database Reader is read-only.
- Each Adapter may import only within its own Anechoic Package. Tools may import only from the Adapters across Anechoic Package boundaries. Confirm the treatment of standard-library and external dependencies in the boundary declaration.
- Update Draft edits the selected Draft. Copy always creates a new Draft with a new Atom ID and leaves the source unchanged. Distinguish Copy from a same-ID successor revision.
- Retain the global Atom read-mode selector. Get current Template schemas and Components from the database in both modes.

Record any superseded rules and cross-check the final proposal against the Manifest Drafts and Solution.

## Completion Evidence

Reviewed AN-T-4172 against the Operator decisions and the governing lifecycle Specs. The proposal records the two L2 operations, the L0 Database Read-only Library, direct Adapter imports, exact replacement references, and both Ticket Status mappings. AN8 reviewed the shared catalog and publication boundary under AN-T-4148.
