import EngineRuntime
import C213

namespace Anechoic.Programmatic.Endpoint

def modelRefreshRequest (input : FormalInput) (model : String) : AtomProjectionRequest :=
  ⟨input.scope, input.invocationId ++ "/model-projection", input.anechoicGeneration, input.manifest, model, none⟩

private def admits_model_refresh (state : RuntimeState) (request : AtomProjectionRequest) : Bool :=
  match state.formalBuild with
  | .structureNext input model =>
    request == modelRefreshRequest input model
  | _ => false

/-- The staging-driven scheduler runs only the newest unpublished generation after Canon settles. -/
def pendingStagedAtomProjection (state : RuntimeState) : Option String := do
  let generation ← state.anechoicPin
  if state.stage == .anechoicRunning && state.apiReady && state.formalBuild == .idle &&
      state.atomProjectionJob.isNone && state.publishedAtomStage != some generation then
    some generation
  else none

/-- A Canon refresh uses the retained Stage 1 generation while newer staging can continue. -/
def admitsAtomProjection (state : RuntimeState) (staged : StagingReceipt) (request : AtomProjectionRequest) : Bool :=
  state.stage == .anechoicRunning && state.atomProjectionJob.isNone && state.config.any (fun boot =>
    request.scope == boot.scope && !request.jobId.isEmpty &&
      staged.loader == .anechoic && staged.schemaBasis.isNone &&
      staged.scope == request.scope && staged.generation == request.anechoicGeneration &&
      state.watcher.any (fun watcher => validStaging watcher staged) &&
      state.stagingRelease.all (fun release => release.1 != request.anechoicGeneration) &&
      (admits_model_refresh state request ||
        (state.formalBuild == .idle &&
          match request.bootstrapVersion with
          | none => state.projectionModel == some request.model && request.manifest == boot.manifest &&
              state.anechoicPin == some request.anechoicGeneration
          | some version =>
            !state.apiReady && state.bootstrapManifest == some request.manifest &&
              version == boot.frameworkVersion && request.model == state.startupModel.getD boot.shippedModel &&
              state.projectionModel == some request.model &&
              staged.phase == .foreground && state.foregroundPin == some request.anechoicGeneration)))

structure AtomProjectionCommit where
  request : AtomProjectionRequest
  publisher : Component
  generation : String
  deriving DecidableEq, Repr

def acceptsAtomProjectionCommit (request : AtomProjectionRequest) (receipt : AtomProjectionCommit) : Bool :=
  receipt.request == request && receipt.publisher == .atomProjection &&
    !request.jobId.isEmpty && !receipt.generation.isEmpty

def reserveAtomProjection (state : RuntimeState) (staged : StagingReceipt)
    (request : AtomProjectionRequest) : Option RuntimeState :=
  if admitsAtomProjection state staged request then
    some { state with atomProjectionJob := some request }
  else none

inductive ProjectionSettlement where
  | committed (receipt : AtomProjectionCommit)
  | failed
  | unknown

def settleAtomProjection (state : RuntimeState) (request : AtomProjectionRequest)
    (outcome : ProjectionSettlement) : Option RuntimeState := do
  let boot ← state.config
  if request.scope != boot.scope || state.atomProjectionJob != some request then none
  else match outcome with
  | .committed receipt =>
    if acceptsAtomProjectionCommit request receipt then
      some { state with
        atomProjectionJob := none
        publishedAtoms := some receipt.generation
        publishedAtomStage := some request.anechoicGeneration }
    else none
  | .failed => some { state with atomProjectionJob := none }
  | .unknown => some state

inductive ProjectionAfterModel where
  | reuse (receipt : AtomProjectionCommit)
  | refresh (request : AtomProjectionRequest)
  deriving DecidableEq, Repr

def projectionAfterModel (state : RuntimeState) (previous : AtomProjectionCommit) : Option ProjectionAfterModel := do
  let .structureNext input model := state.formalBuild | none
  let source := previous.request
  if state.atomProjectionJob.isSome || !state.foregroundReadyFor input.scope ||
      state.publishedAtoms != some previous.generation ||
      !acceptsAtomProjectionCommit source previous || source.scope != input.scope ||
      source.manifest != input.manifest || source.anechoicGeneration != input.anechoicGeneration then none
  else if source.model == model then some (.reuse previous)
  else some (.refresh (modelRefreshRequest input model))

def suppliesCanonProjection (state : RuntimeState) (published : AtomProjectionCommit) : Bool :=
  let request := published.request
  acceptsAtomProjectionCommit request published && state.publishedAtoms == some published.generation &&
    state.publishedAtomStage == some request.anechoicGeneration &&
    state.config.any fun boot =>
    request.scope == boot.scope && request.manifest == boot.manifest &&
      state.atomProjectionJob.isNone &&
      match state.formalBuild with
      | .modelNext input =>
        input.manifest == request.manifest && input.anechoicGeneration == request.anechoicGeneration &&
          state.projectionModel == some request.model
      | .structureNext input model | .architectureNext input model _ =>
        input.anechoicGeneration == request.anechoicGeneration && request.model == model
      | _ => false

/-- The owner emits this readiness receipt only after the foreground data transaction commits. -/
def foregroundPublication (dispatchState : RuntimeState) (staged : StagingReceipt)
    (request : AtomProjectionRequest) (commit : AtomProjectionCommit) : Option ForegroundReceipt := do
  let version ← request.bootstrapVersion
  if admitsAtomProjection dispatchState staged request && acceptsAtomProjectionCommit request commit then
    some ⟨request.scope, commit.publisher, version, request.model, request.manifest,
      request.anechoicGeneration, commit.generation⟩
  else none

structure AuditRequest where
  scope : RuntimeScope
  jobId : String
  atomGeneration : String
  rulePin : String
  coverage : List String
  deriving DecidableEq, Repr

def admitsAudit (atomPublication : AtomProjectionCommit) (scope : RuntimeScope) (rulePin : String)
    (request : AuditRequest) : Bool :=
  acceptsAtomProjectionCommit atomPublication.request atomPublication &&
    atomPublication.request.scope == request.scope && atomPublication.generation == request.atomGeneration &&
    scope == request.scope && rulePin == request.rulePin &&
    !request.jobId.isEmpty && !request.rulePin.isEmpty

structure AuditCommit where
  request : AuditRequest
  publisher : Component
  generation : String
  deriving DecidableEq, Repr

def acceptsAuditCommit (request : AuditRequest) (receipt : AuditCommit) : Bool :=
  receipt.request == request && receipt.publisher == .atomProjection &&
    !request.jobId.isEmpty && !receipt.generation.isEmpty

def atomProjectionFields : List (String × Shape) :=
  [runtimeScopeField, ("job_id", .text), ("anechoic_generation", digest),
   ("manifest_sha256", digest), ("model_sha256", digest),
   ("bootstrap_framework_version", nullable .text)]

def atomPublicationFields : List (String × Shape) :=
  [("publisher", .literal "atom_projection"), ("data_generation", digest),
   ("settlement", .literal "committed")]

def atomProjectionReceipt : Shape :=
  .record (atomProjectionFields ++ atomPublicationFields) []

def publish_atoms_and_relations : Contract :=
  contract .atomProjection "publish_atoms_and_relations" .publishAtomsAndRelations .internal [.component .engineRuntime]
    { required := atomProjectionFields } atomProjectionReceipt
    [success [.derived], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def auditFields : List (String × Shape) :=
  [runtimeScopeField, ("job_id", .text), ("committed_atom_generation", digest),
   ("audit_rule_sha256", digest), ("coverage", strings)]

def publish_audit : Contract :=
  contract .atomProjection "publish_audit" .publishAudits .internal [.component .engineRuntime]
    { required := auditFields } (.record (auditFields ++ atomPublicationFields) [])
    [success [.derived, .diagnostics], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

/-- Atom and Relation Projection owns queryable Atoms, Relations, audits, and observations.
    Observation production awaits its governing policy. -/
def atomProjectionEndpoints : List Contract := [publish_atoms_and_relations, publish_audit]

end Anechoic.Programmatic.Endpoint
