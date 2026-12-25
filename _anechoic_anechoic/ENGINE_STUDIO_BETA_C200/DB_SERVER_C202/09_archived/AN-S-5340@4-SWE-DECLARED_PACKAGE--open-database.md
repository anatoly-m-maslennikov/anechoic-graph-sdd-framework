---
atom_family: SPEC
atom_id: AN-S-5340
container:
  component: C202
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: archived
  version: 4
  updated_at: '2026-12-24T18:00:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5340@3
---

## Summary

open_database

## Purpose

Open the requested existing database in the selected access mode, pinned to
its expected admitted file identity. Admit with a native no-create open.
Refuse an absent or replaced file without issuing or reusing a handle.
Recheck that identity before reuse or execution. Both logical modes refer
to the admitted identity.

### Proposed private Beta admission

- Do not require a Project-only profile for trusted RW administration.
  Existing trusted RW grants keep their native capabilities, including
  cross-database administration. Scope isolation evidence to the C221
  query opening, not trusted admin openings. Do not change global settings
  on a shared instance to enable C221 if that would narrow an existing RW
  grant.
- C202 must refuse a C221 RW opening in every profile and any C221 opening in
  a non-isolated profile. Determine the original component from the matched
  Runtime-issued grant; C209 is the authenticated transport peer, not the
  original component. A request field, a borrowed handle, or an open grant
  alone does not grant SQL execution: keep the separate execution authority
  bound to the exact issued opening, original owner, scope, and mode.
- Before returning or reissuing an isolated C221 RO handle, C202 must observe
  Boolean values on that opening's native connection: `enable_external_access`
  is `false`, `lock_configuration` is `true`, `autoload_known_extensions` is
  `false`, and `autoinstall_known_extensions` is `false`. A configured value,
  a RO transaction, or an observation from a different connection is not
  read-back. An unavailable, invalid, or mismatching observation must not
  yield a usable C221 handle.
- C209 must validate C202's opening and associated native observation as one
  correlated result: same server instance, invocation, issued handle,
  original owner, Project/Runtime/instance, database/storage, and RO mode.
  Only the exact accepted observation can satisfy C201 startup. Do not add
  fields to either active open reply or treat the observation as a caller
  credential. No new public route, query-specific write authority, SQL parser
  workaround, or permissive fallback is proposed.

### Contract review gate

- The shared C209 caller policy includes C221 in both DB caller sets. That
  eligibility does not itself issue a Runtime grant. The proposed C221
  restriction is a refusal at private Project grant admission, not a change
  to the shared caller roster or authority supplied by the query request.
- Active `AN-S-5341@2` (C202 execute) and `AN-S-5345@2` (C209 write) define
  ordinary RW as trusted local DuckDB administration, including across local
  databases. They do not distinguish a Project-only ordinary RW authority.
  The packaged C211 loader currently uses ordinary RW for its attempt
  start/failure writes alongside separate operation-specific staging batches.
  Applying the isolated native profile to that shared instance would remove
  a capability guaranteed by the ordinary RW contract. The batch grant does
  not reclassify C211's ordinary writes. Resolve this in reviewed execution
  authority before selecting the isolated profile in that launcher.
- The current C202/C209 typed open replies do not carry native settings
  evidence. `ReleaseToolStartup.IsolatedQueryOpening` describes the required
  correlation with the accepted opening, not an authorized production
  carrier from C202 through C209. Review the private carrier explicitly;
  do not widen active replies, invent a new operation, or infer settings
  from a handle or startup configuration.
- Until those gates are resolved, leave the existing typed contract and
  implementation unchanged and do not enable C221 runtime query routing.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbServer, "open_database", some .service⟩
def endpoint_id : String := "EP2"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbServer.access
```

## Formal Contract

```lean
def open_database (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) : FormalSpec.Api.IpcContract access :=
  Anechoic.DbServer.open_database binding mode
```

## Formal Solution

```lean
namespace Anechoic.DbServer.open_database

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.open_database

@[endpoint]
def open_database (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) (database : DatabasePath) :
    ConnectionRegistry × DatabaseReply (Connection mode) :=
  match open_in_requested_mode exchange native registry mode database with
  | .ok (updated, connection) => (updated, reply (.ok connection))
  | .error error => (registry, reply (.error error))
```
