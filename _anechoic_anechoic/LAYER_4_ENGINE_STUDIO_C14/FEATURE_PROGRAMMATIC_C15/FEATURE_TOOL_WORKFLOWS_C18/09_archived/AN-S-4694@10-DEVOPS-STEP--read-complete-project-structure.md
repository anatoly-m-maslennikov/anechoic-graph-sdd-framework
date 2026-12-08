---
atom_family: SPEC
atom_id: AN-S-4694
container:
  component: C18
tier: 3
context:
  template: step
  viewpoint: DevOps
state:
  status: archived
  version: 10
  updated_at: 2026-11-02 19:44:26 +0400
---
## Summary

Read complete Project Structure

# Summary

Read complete Project Structure

## Operation

this Step invokes exactly CA-O-218 for CA-O-205's complete current Project Structure Read.

### Input and parameter binding

bind `operation = "read"`, `target = {kind: "Configuration", identity: "Project Structure"}`, null query/delta **and** the Workflow request's optional exact current-source precondition as expected_state. null expected_state admits an unpinned current Read. bind the Project, current source authority, declared schema version **and** applicable CA-D-441/CA-R-1829 schema through the Workflow's context; bind its complete-source read permission separately from later write permission. no historical source is selected for a current update.

bind remaining required inputs from that admitted request **and** exact Action/Step/Workflow definitions **and** Run context. CA-O-218 resolves storage privately **and** checks supplied bindings; this Step does **not** introduce storage access **or** schema selection into the connector.

return the unaltered Read result. the Workflow proceeds **to** CA-O-209 **only** with complete verified source text/document, matching current_state, no errors **and** no mutation effects. pass that complete document **and** observed state evidence explicitly **to** CA-O-209; do **not** pass an empty, partial **or** guessed source. denied, stale, unsupported, invalid **or** unavailable results stop **without** invoking Modify.

## Details

this is a source contract, **not** runtime admission **or** a completed read. exact realization/definition pins, permission **and** CA-R-1525/CA-R-1720 Run recording remain required. no retry/resume edge is introduced.
