---
atom_family: SPEC
atom_id: AN-S-5250
container:
  component: C110
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5250@1-draft
state:
  status: ready
  version: 2
  updated_at: '2026-12-02T23:02:11+00:00'
---
## Summary

Declare Atom Lifecycle Tools

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C111',
    name='Atom Lifecycle Tools',
    layer=0,
    lens_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'io': {'server': {
            'lifecycle_descriptors': {
                'transport': 'in_process',
                'entry': 'atom_lifecycle_tools__shared.descriptors'},
            'lifecycle_invoke': {
                'transport': 'in_process',
                'entry': 'atom_lifecycle_tools__shared.invoke'}},
        'client': [{'component': 'C115', 'interface': 'database_read'}]},
 'code': {'imports': ['DATABASE_ADAPTER.read.open_read',
                      'DATABASE_ADAPTER.read.KernelReadError'],
          'exports': {
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.descriptors': {'private': ['C45', 'C66']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke': {'private': ['C45', 'C66']}}}}
```

## Component Contract

```lean
import Lean

namespace AtomLifecycleToolsContract

inductive Caller where
  | backend
  | orchestrator
  | other (componentId : String)
  deriving DecidableEq

inductive Operation where
  | descriptors
  | createUpdateAtom
  | changeAtomStatus
  deriving DecidableEq

structure Invocation where
  requestReceived : Bool
  exactProjectBinding : Bool
  exactRuntimeBinding : Bool

def admitted (grants : List (Caller × Operation)) (caller : Caller)
    (operation : Operation) (context : Invocation) : Bool :=
  context.requestReceived && context.exactProjectBinding &&
    context.exactRuntimeBinding && decide ((caller, operation) ∈ grants)

theorem noInvocationWithoutRequest (grants : List (Caller × Operation))
    (caller : Caller) (operation : Operation) (context : Invocation)
    (missing : context.requestReceived = false) :
    admitted grants caller operation context = false := by simp [admitted, missing]

theorem noImplicitCallerGrant (grants : List (Caller × Operation))
    (caller : Caller) (operation : Operation) (context : Invocation)
    (missing : (caller, operation) ∉ grants) :
    admitted grants caller operation context = false := by simp [admitted, missing]

inductive Effect where
  | catalogRead
  | exactAtomPathRead
  | admittedFileRead
  | guardedFileWrite
  | databaseWrite
  | otherComponentCall
  | projectionPublication
  deriving DecidableEq

def allowedEffect (operation : Operation) (effect : Effect) : Bool :=
  match operation, effect with
  | .descriptors, _ => false
  | _, .catalogRead | _, .exactAtomPathRead => true
  | _, .admittedFileRead | _, .guardedFileWrite => true
  | _, _ => false

theorem descriptorsHaveNoEffects (effect : Effect) :
    allowedEffect .descriptors effect = false := rfl

theorem noDatabaseWrites (operation : Operation) :
    allowedEffect operation .databaseWrite = false := by cases operation <;> rfl

theorem noOtherComponentCalls (operation : Operation) :
    allowedEffect operation .otherComponentCall = false := by cases operation <;> rfl

theorem noProjectionPublication (operation : Operation) :
    allowedEffect operation .projectionPublication = false := by cases operation <;> rfl

inductive CatalogOperation where
  | catalog
  | atomPath
  | other
  deriving DecidableEq

structure CatalogBinding where
  projectMatched : Bool
  runtimeMatched : Bool
  committedCatalogMatched : Bool
  credentialAdmitted : Bool

def catalogReadAdmitted (operation : CatalogOperation) (binding : CatalogBinding) : Bool :=
  (operation != .other) && binding.projectMatched && binding.runtimeMatched &&
    binding.committedCatalogMatched && binding.credentialAdmitted

theorem noOtherCatalogOperation (binding : CatalogBinding) :
    catalogReadAdmitted .other binding = false := rfl

theorem catalogReadRequiresAdmittedBinding (operation : CatalogOperation) (binding : CatalogBinding)
    (wrongProject : binding.projectMatched = false) :
    catalogReadAdmitted operation binding = false := by
  simp [catalogReadAdmitted, wrongProject]

inductive AtomFamily where
  | spec
  | ticket
  deriving DecidableEq

inductive Status where
  | draft
  | ready
  | inQueue
  | active
  | archived
  | other
  deriving DecidableEq

structure Revision where
  atomId : String
  version : Nat
  family : AtomFamily
  status : Status
  deriving DecidableEq

def isCurrent (revision : Revision) : Bool :=
  match revision.family, revision.status with
  | .spec, .ready | .spec, .active
  | .ticket, .inQueue | .ticket, .active => true
  | _, _ => false

def currentIds (revisions : List Revision) : List String :=
  (revisions.filter isCurrent).map Revision.atomId

def distinctIds : List String → Bool
  | [] => true
  | first :: rest => !rest.contains first && distinctIds rest

def uniqueCurrent (revisions : List Revision) : Bool := distinctIds (currentIds revisions)

def sameRevision (left right : Revision) : Bool :=
  left.atomId == right.atomId && left.version == right.version

def entersCurrent (incoming : Revision) (revisions : List Revision) : Bool :=
  isCurrent incoming && !(revisions.any fun row => sameRevision incoming row && isCurrent row)

def archivePriorCurrent (incoming : Revision) (resolvedAuthored : List Revision)
    (previous : Revision) : Revision :=
  if isCurrent previous &&
      (previous.atomId == incoming.atomId || resolvedAuthored.any (sameRevision previous)) then
    {previous with status := .archived}
  else previous

def planEnterCurrent (incoming : Revision) (revisions : List Revision)
    (resolvedAuthored : List Revision := []) : Option (List Revision) :=
  let prior := revisions.filter fun row => !sameRevision incoming row
  let predecessors :=
    if entersCurrent incoming revisions then
      prior.map (archivePriorCurrent incoming resolvedAuthored)
    else prior
  let planned := incoming :: predecessors
  if isCurrent incoming && uniqueCurrent planned then some planned else none

theorem readyAndActiveCannotShareSpecId :
    uniqueCurrent [⟨"123", 1, .spec, .active⟩, ⟨"123", 2, .spec, .ready⟩] = false := by decide

theorem inQueueAndActiveCannotShareTicketId :
    uniqueCurrent [⟨"123", 1, .ticket, .active⟩, ⟨"123", 2, .ticket, .inQueue⟩] = false := by decide

theorem readyArchivesPriorActive :
    planEnterCurrent ⟨"123", 2, .spec, .ready⟩
      [⟨"123", 1, .spec, .active⟩, ⟨"123", 2, .spec, .draft⟩] =
      some [⟨"123", 2, .spec, .ready⟩, ⟨"123", 1, .spec, .archived⟩] := by decide

theorem inQueueArchivesPriorActive :
    planEnterCurrent ⟨"123", 2, .ticket, .inQueue⟩
      [⟨"123", 1, .ticket, .active⟩, ⟨"123", 2, .ticket, .draft⟩] =
      some [⟨"123", 2, .ticket, .inQueue⟩, ⟨"123", 1, .ticket, .archived⟩] := by decide

theorem advancingCurrentKeepsArchivedHistory :
    planEnterCurrent ⟨"123", 2, .ticket, .active⟩
      [⟨"123", 2, .ticket, .inQueue⟩, ⟨"123", 1, .ticket, .archived⟩] =
      some [⟨"123", 2, .ticket, .active⟩, ⟨"123", 1, .ticket, .archived⟩] := by decide

theorem readyArchivesAuthoredPredecessorOfDifferentId :
    planEnterCurrent ⟨"124", 1, .spec, .ready⟩
      [⟨"123", 1, .spec, .active⟩, ⟨"124", 1, .spec, .draft⟩]
      [⟨"123", 1, .spec, .active⟩] =
      some [⟨"124", 1, .spec, .ready⟩, ⟨"123", 1, .spec, .archived⟩] := by decide

theorem readyKeepsUnrelatedCurrentRevision :
    planEnterCurrent ⟨"124", 1, .spec, .ready⟩
      [⟨"123", 2, .spec, .active⟩, ⟨"124", 1, .spec, .draft⟩]
      [⟨"123", 1, .spec, .archived⟩] =
      some [⟨"124", 1, .spec, .ready⟩, ⟨"123", 2, .spec, .active⟩] := by decide

theorem advancingReadyDoesNotApplyAuthoredReplacementAgain :
    planEnterCurrent ⟨"124", 1, .spec, .active⟩
      [⟨"123", 1, .spec, .active⟩, ⟨"124", 1, .spec, .ready⟩]
      [⟨"123", 1, .spec, .active⟩] =
      some [⟨"124", 1, .spec, .active⟩, ⟨"123", 1, .spec, .active⟩] := by decide

theorem sameIdAndAuthoredMatchArchiveOnce :
    planEnterCurrent ⟨"123", 2, .spec, .ready⟩
      [⟨"123", 1, .spec, .active⟩, ⟨"123", 2, .spec, .draft⟩]
      [⟨"123", 1, .spec, .active⟩] =
      some [⟨"123", 2, .spec, .ready⟩, ⟨"123", 1, .spec, .archived⟩] := by decide

theorem inQueueArchivesAuthoredPredecessorOfDifferentId :
    planEnterCurrent ⟨"124", 1, .ticket, .inQueue⟩
      [⟨"123", 1, .ticket, .active⟩, ⟨"124", 1, .ticket, .draft⟩]
      [⟨"123", 1, .ticket, .active⟩] =
      some [⟨"124", 1, .ticket, .inQueue⟩, ⟨"123", 1, .ticket, .archived⟩] := by decide

end AtomLifecycleToolsContract
```

### Semantics

This boundary lets callers use the same Tool operation in different workflows.
