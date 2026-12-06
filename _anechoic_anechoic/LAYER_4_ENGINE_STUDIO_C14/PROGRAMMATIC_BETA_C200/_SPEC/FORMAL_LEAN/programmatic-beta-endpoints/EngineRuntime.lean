import Processors
import RebuildTargets

namespace Anechoic.Programmatic.Endpoint

def runtimeScopeField : String × Shape := ("scope", .record scopeFields [])

def bootstrapReceipt : Shape := .record
  [runtimeScopeField, ("publisher", .literal "atom_projection"),
   ("framework_version", .text), ("bootstrap_model_sha256", digest),
   ("manifest_sha256", digest), ("anechoic_generation", digest), ("data_generation", digest),
   ("settlement", .literal "committed")] []

def admit_project : Contract :=
  contract .engineRuntime "admit_project" .admitProject .internal [.operator, .component .apiBackend]
    { required := [("project_root", .text), ("manifest_sha256", digest)] } (.record scopeFields [])
    [success [.projectBinding], failure [.validation]]

def start_project : Contract :=
  contract .engineRuntime "start_project" .superviseRuntime .internal [.operator, .component .apiBackend]
    { required := [runtimeScopeField, ("project_root", .text), ("framework_version", .text),
        ("manifest_sha256", digest), ("settings_sha256", digest), ("bootstrap_model_sha256", digest),
        ("database", .text), ("storage_id", .text)] }
    (.record [("state", .enum ["ready", "starting"])] [])
    [success [.runtime, .serving], failure [.invalidBasis, .io], uncertainty]

def stop_project : Contract :=
  contract .engineRuntime "stop_project" .superviseRuntime .internal [.operator]
    { required := [runtimeScopeField] } (.record [("state", .literal "stopped")] [])
    [success [.runtime, .serving], failure [.io], uncertainty]

def attach_shared_watcher : Contract :=
  contract .engineRuntime "attach_shared_watcher" .sharedWatcher .internal
    [.component .anechoicLoader, .component .implementationLoader]
    { required := [runtimeScopeField, ("roots", strings)] }
    (.record [runtimeScopeField, ("watcher_id", .text), ("roots", strings)] [])
    [success [.watcher], failure [.invalidBasis, .io]]

def formalSectionKeyFields : List (String × Shape) :=
  [("atom_id", .text),
   ("section", .enum ["identity", "boundaries", "contract", "solution", "formal_claim"])]

def queuedInvocationFields : List (String × Shape) :=
  let formalWork := Shape.alternatives [
    .record [("kind", .literal "model"), ("model_manifest_set", digest), ("template_set", digest)] [],
    .record [("kind", .literal "structure"), ("model_sha256", digest), ("identity_set", digest)] [],
    .record [("kind", .literal "architecture"), ("model_sha256", digest),
      ("structure_sha256", digest), ("declaration_set", digest)] []]
  [runtimeScopeField, ("invocation_id", .u64), ("processor", .enum
    ["processors", "project_model", "project_structure", "architecture",
     "implementation_analysis", "atom_projection"]), ("input_generations", strings),
   ("trigger", .enum ["input_change", "explicit"]),
   ("formal_inputs", nullable (.record [("manifest_sha256", digest), ("work", formalWork)] [])),
   ("formal_sections", .array (.record (formalSectionKeyFields ++ [("hash", digest)]) [])),
   ("removed_formal_sections", .array (.record formalSectionKeyFields []))]

def dispatch_processor : Contract :=
  contract .engineRuntime "dispatch_processor" .ownQueues .internal [.component .engineRuntime]
    { required := queuedInvocationFields } (.record queuedInvocationFields [])
    [success [.queue], failure [.invalidBasis]]

def pendingSectionWork : Shape :=
  .alternatives [
    .record [("change", .literal "apply"), ("current", formalHashRow)] [],
    .record (("change", .literal "remove") :: formalSectionKeyFields) []]

def find_pending_formal_work : Contract :=
  contract .engineRuntime "find_pending_formal_work" .ownQueues .internal [.component .engineRuntime]
    { required := [runtimeScopeField, ("manifest_sha256", digest), ("current_generation", digest),
        ("applied_generation", digest), ("template_projection", preModelTemplateProjection),
        ("last_applied_templates", nullable digest)],
      optional := [("restart_attempt_history", digest)] }
    (.record [("pending", .array pendingSectionWork), ("template_inputs_changed", .boolean),
      ("invocations", .array (.record queuedInvocationFields []))] [])
    [success [.queue], failure [.invalidBasis]]

def activatedBasis : Shape :=
  .record (formalInputFields ++ formalBasisFields) []

def activate_formal_basis : Contract :=
  contract .engineRuntime "activate_formal_basis" .superviseRuntime .internal [.component .engineRuntime]
    { required := [("basis", activatedBasis),
        ("current", .record [runtimeScopeField, ("manifest_sha256", digest),
          ("anechoic_generation", digest), ("declared_hashes", declaredFormalHashes)] [])] }
    (.record [("basis", activatedBasis), ("activation_manifest_sha256", digest)] [])
    [success [.serving], failure [.invalidBasis]]

def reload_project_manifest : Contract :=
  contract .engineRuntime "reload_project_manifest" .hotReloadManifest .internal [.component .engineRuntime]
    { required := projectManifestCommitFields }
    (.record [runtimeScopeField, ("manifest_sha256", digest), ("tables_commit", digest)] [])
    [success [.projectBinding], failure [.invalidBasis, .validation]]

def committedRebuildReceipt : Shape :=
  .record [runtimeScopeField, ("job_id", .text), ("target", .text), ("resolved_target", .text),
    ("publisher", .enum ["processors", "atom_projection", "implementation_analysis",
      "project_model", "project_structure", "architecture"]), ("anechoic_generation", digest),
    ("implementation_generation", nullable digest), ("data_generation", digest),
    ("settlement", .literal "committed")] []

def request_data_rebuild : Contract :=
  contract .engineRuntime "request_data_rebuild" .ownQueues .internal [.component .workbench]
    { required := [runtimeScopeField, ("job_id", .text), ("target", .text)] }
    committedRebuildReceipt [success [.queue], failure [.invalidBasis, .validation, .sql], uncertainty]

structure RuntimeRebuildIntent where
  scope : Scope
  jobId : String
  target : String
  deriving DecidableEq, Repr

/-- Runtime reads these bindings from its admitted Processor registry. -/
structure RebuildTargetBinding where
  scope : Scope
  target : String
  resolvedTarget : String
  owner : Component
  implementationRequired : Bool
  deriving DecidableEq, Repr

structure RuntimeRebuildRequest where
  intent : RuntimeRebuildIntent
  binding : RebuildTargetBinding
  anechoicGeneration : String
  implementationGeneration : Option String
  deriving DecidableEq, Repr

def resolveRebuildTarget (state : RuntimeState) (bindings : List RebuildTargetBinding)
    (intent : RuntimeRebuildIntent) : Option RuntimeRebuildRequest := do
  let boot ← state.config
  let current : Scope := ⟨boot.scope.project, boot.scope.runtime, boot.scope.instanceId⟩
  let anechoicGeneration ← state.anechoicPin
  let binding ← match bindings.filter (fun entry => entry.scope == current && entry.target == intent.target) with
    | [binding] => some binding
    | _ => none
  let implementationGeneration :=
    if binding.implementationRequired && state.activeBasis.isSome &&
        state.implementationSchemaBasis == state.activeBasis then state.implementationPin
    else none
  if state.apiReady && intent.scope == current && !intent.jobId.isEmpty &&
      admitsDataRebuildTarget intent.target && admitsDataRebuildTarget binding.resolvedTarget &&
      queueProcessor binding.owner &&
      (!binding.implementationRequired || implementationGeneration.isSome) then
    some ⟨intent, binding, anechoicGeneration, implementationGeneration⟩
  else none

/-- The Processor emits this receipt after its data transaction commits. -/
structure ProcessorRebuildCommit where
  request : RuntimeRebuildRequest
  publisher : Component
  dataGeneration : String
  deriving DecidableEq, Repr

def acceptsRebuildCommit (intent : RuntimeRebuildIntent) (resolved : RuntimeRebuildRequest)
    (receipt : ProcessorRebuildCommit) : Bool :=
  admitsDataRebuildTarget intent.target && admitsDataRebuildTarget resolved.binding.resolvedTarget &&
    resolved.intent == intent && receipt.request == resolved && resolved.binding.scope == intent.scope &&
    resolved.binding.target == intent.target && resolved.binding.owner == receipt.publisher &&
    queueProcessor receipt.publisher &&
    [intent.scope.project, intent.scope.runtime, intent.scope.instanceId, intent.jobId, intent.target,
      resolved.binding.resolvedTarget, resolved.anechoicGeneration, receipt.dataGeneration].all
        (fun value => !value.isEmpty) &&
    resolved.implementationGeneration.isSome == resolved.binding.implementationRequired &&
    resolved.implementationGeneration.all (fun generation => !generation.isEmpty)

def readinessReply : Shape :=
  let common := [runtimeScopeField, ("archive_complete", Shape.boolean), ("implementation_running", .boolean),
    ("manifest_sha256", digest)]
  .alternatives [
    .record (common ++ [("api_ready", .literalBool false), ("foreground", .nullValue)]) [],
    .record (common ++ [("api_ready", .literalBool true), ("foreground", bootstrapReceipt)]) []]

def project_readiness : Contract :=
  contract .engineRuntime "project_readiness" .superviseRuntime .internal [.component .apiBackend]
    { required := [runtimeScopeField] } readinessReply [success]

def engineRuntimeEndpoints : List Contract :=
  [admit_project, start_project, stop_project, attach_shared_watcher, dispatch_processor,
   find_pending_formal_work, activate_formal_basis, reload_project_manifest, request_data_rebuild,
   project_readiness]

end Anechoic.Programmatic.Endpoint
