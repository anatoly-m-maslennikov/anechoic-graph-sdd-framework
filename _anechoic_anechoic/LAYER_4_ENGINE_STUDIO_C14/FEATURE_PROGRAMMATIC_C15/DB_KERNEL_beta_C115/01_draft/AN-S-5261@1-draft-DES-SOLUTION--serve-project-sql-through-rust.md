---
atom_family: SPEC
atom_id: AN-S-5261
container:
  component: C115
tier: 0
context:
  template: solution
  lens: DES
relations:
  ANSWERS:
  - AN-S-5260@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve Project SQL through Rust

## Claim

### Prose Claim

Run C115 as a passive Project database server. Keep DuckDB behind a private
Unix socket. Expose the RO and RW SQL routes as separate formal interfaces
on that socket. Give the RO and RW libraries the admitted connection
binding in the caller's process. The libraries own no Runtime. The same
RW transport serves publication and Workbench operations. Check each
operation against its specific grant.

Bind the transport grant to an authenticated calling Component, the
Project instance, and the allowed operations. Issue the grant through the
approved Runtime boundary. Enforce the binding on the server. Deny
requests with no binding, a mismatched binding, or an excluded caller.
Do not grant either interface to MCP or the IWE Console frontend. Their
Workbench operations go through the API Backend.

Use secured reader connections for single read-only SQL statements.
Disable extension autoload and external access and lock the configuration
before serving. Serialize RW batches. Commit publication, projection,
and affected Result changes together. On failure preserve the last
complete generation and return the error receipt.

RO and RW run inside admitted callers. RO has no Programmatic imports.
RW may import RO for the shared transport. The DB server imports no
Component, exports no code symbols, and makes no outbound Component calls.

Verify first with C115-owned disposable fixtures and frozen Current
artifacts. Keep Studio on Current. Wiring caller and adapter bindings,
checking the routed Workbench endpoints, and profiling the full routed
path require separate integration authorization.
