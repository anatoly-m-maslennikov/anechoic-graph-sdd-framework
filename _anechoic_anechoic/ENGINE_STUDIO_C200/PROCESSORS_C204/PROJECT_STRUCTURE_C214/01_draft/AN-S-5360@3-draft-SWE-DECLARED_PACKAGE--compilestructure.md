---
atom_family: SPEC
atom_id: AN-S-5360
container:
  component: C214
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 3
  updated_at: '2026-12-24T17:42:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5360@2
---

## Summary

compileStructure

## Purpose

Build Project Structure from the committed Model and active Identity sections.

For Beta Local Release, accept the admitted literal Identity form and the
admitted typed Component and Endpoint forms actually present in the live
Project. Recognize only reviewed declaration shapes and decode their fields;
do not evaluate source code or resolve arbitrary imports to obtain Identity.
Preserve the original staged and projected carrier text and original checked
section hash. A decoded Identity is a derived value, not a rewritten section
or an alternative authority. Bind it to the exact publication, source path,
Atom revision, Template, and section hash. Require a unique compatible Model,
parent, owner and flow; an unknown or inconsistent form fails the build.
For typed Components, require the committed Model's applicable execution
and Order parameters from an explicit checked declaration on the same
basis. Do not translate architectural `layer` into an Order `number` or
infer an execution mode from a service name or the absence of a field.
If the typed Identity and its admitted companion declarations do not carry
those parameters, the owning Component declarations or the Model contract
must be revised and reviewed before the conversion is admitted.

Return a C214 settlement only after the confirmed owner transaction on the
same C217 publication and C213 Model. Match that settlement before enabling
C218. No fixture-only identity roster, ignored active declaration, guessed
flow or inferred success from a partial catalog is acceptable. The release
functional check must include both active typed carriers and literal carriers
from this Project. This Draft retains the existing build contract below;
review the checked decoding and startup handoff before implementation.

## Formal Identity

```lean
import C214

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open FormalSpec.Api CanonBuilder StructureBuilder

def endpoint_identity : EndpointIdentity := ⟨.projectStructure, "compileStructure", some .background⟩
def endpoint_id : String := "EP26"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := StructureBuilder.access
```

## Formal Contract

```lean
def compileStructure (binding : IpcBinding) : IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "compileStructure"
  output := BuildReply
  typed_errors := FormalSpec.Api.Reply.typed_errors (.invalid_input "Invalid Structure build request")
  side_effects := .from_access (.db .rw)
  traits := [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit]
  caller := .only [.component "Engine Runtime"]
```

## Formal Solution

```lean
@[endpoint]
def compileStructure (invocation : Invocation StructureBuilder.Basis) :
    BuildSolution invocation StructureBuilder.Candidate where
  owner := .projectStructure
  work := .structure invocation.basis.published_model invocation.basis.identity_snapshot
  candidate_warnings := StructureBuilder.Candidate.warnings
  publication :=
    read_inputs Anechoic.CanonAtomInputs.structure_input fun inputs =>
      compile_inputs inputs fun identities =>
        commit_publication_and_applied_hashes identities StructureBuilder.access
```
