import EngineRuntime

namespace Anechoic.Programmatic.Endpoint

structure AtomProjectionRequest where
  scope : RuntimeScope
  jobId : String
  anechoicGeneration : String
  manifest : String
  model : String
  bootstrapVersion : Option String := none
  deriving DecidableEq, Repr

/-- Read the Runtime state at dispatch. In-flight work retains the admitted Model. -/
def admitsAtomProjection (state : RuntimeState) (staged : StagingReceipt) (request : AtomProjectionRequest) : Bool :=
  state.stage == .anechoicRunning && state.config.any (fun boot =>
    request.scope == boot.scope &&
    !request.jobId.isEmpty && state.activeModel == some request.model &&
    staged.loader == .anechoic && staged.schemaBasis.isNone &&
    staged.scope == request.scope && staged.generation == request.anechoicGeneration &&
    state.watcher.any (fun watcher => validStaging watcher staged) &&
    match request.bootstrapVersion with
    | none => request.manifest == boot.manifest && state.anechoicPin == some request.anechoicGeneration
    | some version =>
      !state.apiReady && state.bootstrapManifest == some request.manifest &&
        version == boot.frameworkVersion && request.model == boot.shippedModel &&
        staged.phase == .foreground && state.foregroundPin == some request.anechoicGeneration)

structure AtomProjectionCommit where
  request : AtomProjectionRequest
  publisher : Component
  generation : String
  deriving DecidableEq, Repr

def acceptsAtomProjectionCommit (request : AtomProjectionRequest) (receipt : AtomProjectionCommit) : Bool :=
  receipt.request == request && receipt.publisher == .atomProjection &&
    !request.jobId.isEmpty && !receipt.generation.isEmpty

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
