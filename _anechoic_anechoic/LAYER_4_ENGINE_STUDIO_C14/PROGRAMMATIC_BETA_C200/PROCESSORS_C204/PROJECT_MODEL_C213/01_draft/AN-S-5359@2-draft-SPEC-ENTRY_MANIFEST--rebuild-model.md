---
atom_family: SPEC
atom_id: AN-S-5359
container:
  component: C213
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-16T14:54:27Z'
---
## Summary

rebuild_model

## Identity

```lean
import EndpointAdmission
import ErrorPolicy
import ModelEngineContract

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.projectModel, "rebuild_model", .endpoint⟩
```

## Purpose

Publish the validated Project Model and its Templates.
Any Component can call this Endpoint. Return its outcome, warnings,
and errors after Canon records the build attempt and diagnostics.

## Contract declaration

```lean
def entryContract := ModelCompiler.Contract.rebuild_model
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .projectModel).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```


### Terminal outcomes

- **Success after publication.** Publish the exact validated Model,
  resolved Templates, and Last handled hashes together. Verify the
  adapter's commit receipt against the existing attempt ID and candidate.
- **Success with the same Model.** Compare the validated Model with
  the published Model. If the content matches, leave the publication
  in place. An empty Project roster selects the Canonical Model, so
  removing the last override can require publication.
- **Failure.** Return one failure report containing all reported errors,
  including read, compiler, validation, or publication failures. Skipped
  invalid Manifests produce source warnings. If all inputs are skipped,
  fail. A compiler outage ends the build with an internal error
  and includes any earlier warnings. If Project compilation fails after
  Canonical validation, select the validated Canonical Model for serving.
  A failure while validating the Canonical basis keeps the startup
  selection. In either case, the failed compilation leaves the published
  tables unchanged.
- **Database failure.** Forward the typed error with its trace.
  A `commit_outcome_unknown` error keeps its transaction ID and ends the
  invocation with the effects already confirmed.

Both results use status `done` and may include warnings. Keep commit
receipts and the internal distinction between the success paths inside
the Model Engine.

The [typed Solution](../../../_SPEC/FORMAL_LEAN/policy-library/ModelCompilerSolution.lean)
checks content before publication. Preserve warnings on
either outcome. A build error never retries the request, reports a
different Model as the result, or runs application undo.
