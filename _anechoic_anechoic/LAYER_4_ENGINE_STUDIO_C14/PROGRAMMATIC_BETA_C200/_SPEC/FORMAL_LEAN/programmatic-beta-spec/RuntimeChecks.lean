import Manifest
import Resources

namespace Anechoic.Programmatic

def runtimeScope : RuntimeScope := ⟨"project-a", "runtime-1", "instance-1"⟩
def shipped : InstalledFramework := ⟨"framework", "bootstrap", "schema-1",
  [⟨"stg.atoms", .anechoicStage, false⟩, ⟨"stg.code", .implementationStage, false⟩,
   ⟨"stg.anechoic_issues", .anechoicParseIssues, false⟩,
   ⟨"stg.code_issues", .implementationParseIssues, false⟩,
   ⟨"mrt.manifest", .manifestTables, false⟩, ⟨"mrt.hashes", .currentHashes, false⟩,
   ⟨"mrt.atoms", .atomProjection, true⟩, ⟨"ops.workspace", .workbenchState, false⟩,
   ⟨"mrt.model", .modelTemplates, false⟩, ⟨"mrt.structure", .structureIdentity, false⟩,
   ⟨"mrt.to_be", .architecture, true⟩, ⟨"mrt.as_is", .implementationAnalysis, true⟩,
   ⟨"ops.model_applied", .lastApplied .projectModel, false⟩,
   ⟨"ops.structure_applied", .lastApplied .projectStructure, false⟩,
   ⟨"ops.architecture_applied", .lastApplied .architecture, false⟩,
   ⟨"ops.model_attempts", .processorDiagnostics .projectModel, false⟩,
   ⟨"ops.structure_attempts", .processorDiagnostics .projectStructure, false⟩,
   ⟨"ops.architecture_attempts", .processorDiagnostics .architecture, false⟩]⟩
def startupInput : BootInput :=
  ⟨runtimeScope, shipped.version, "settings-1", "manifest-1", shipped.bootstrapModel, ["atoms"], ["src"],
    ⟨"project-db", "project-store"⟩, "open-1", .existing, [resourceFixture]⟩

def startupDbGrant : DatabaseGrant :=
  ⟨⟨startupInput.openingCall.request.scope, .dbAdapter, .dbRead, .ro⟩, startupInput.database, [], []⟩

def startupDbOpening : DatabaseOpening :=
  ⟨startupInput.openingCall,
    ⟨"connection", startupInput.database, runtimeScope.project, runtimeScope.runtime,
      runtimeScope.instanceId, .engineRuntime, .ro⟩⟩

def startupSchema : SchemaCommit :=
  let db := startupInput.database
  let scope : AccessScope :=
    ⟨runtimeScope.project, runtimeScope.runtime, runtimeScope.instanceId, .processors, db.name, "open_write"⟩
  let opened : DatabaseCall := ⟨"open-writer", db, ⟨scope, .dbAdapter, .dbWrite⟩, .openConnection .rw⟩
  let writer : ConnectionBinding :=
    ⟨"writer", db, scope.project, scope.runtime, scope.instanceId, scope.caller, .rw⟩
  let openGrant : DatabaseGrant := ⟨⟨scope, .dbAdapter, .dbWrite, .rw⟩, db, [], []⟩
  let writeScope := { scope with operation := "prepare_schema" }
  let ids := shipped.schemaObjects.map (·.id)
  let grant := { openGrant with authority := { openGrant.authority with scope := writeScope }, writable := ids }
  let transaction : DatabaseCall :=
    ⟨"install-schema", db, ⟨writeScope, .dbAdapter, .dbWrite⟩,
      .transaction writer.handle "schema-transaction" [⟨"packaged schema DDL", "bound-parameters"⟩]⟩
  ⟨runtimeScope, .processors, db, startupInput.dbInvocationId, shipped.schemaVersion, "schema-tables-1",
   openGrant, ⟨opened, writer⟩, grant, transaction, ⟨transaction, writer, [⟨.schemaDefinition, [], ids⟩]⟩,
   shipped.schemaObjects⟩

def startup : List RuntimeEvent :=
  [.loadBootstrap startupInput, .openDb startupDbGrant startupDbOpening,
   .installSchema startupSchema, .startAnechoic "watcher"]

def stagedForeground : StagingReceipt :=
  ⟨runtimeScope, .anechoic, "watcher", "anechoic-1", none, ["atoms"], [], [], .foreground, none, none, none⟩

def foregroundCommit : ForegroundReceipt :=
  ⟨runtimeScope, .atomProjection, shipped.version, shipped.bootstrapModel, "manifest-1", "anechoic-1", "data-1"⟩

def bootstrapReady : List RuntimeEvent :=
  startup ++ [.commitStaging stagedForeground, .commitForeground foregroundCommit]

def formalInput : FormalInput := ⟨runtimeScope, "formal-job", "manifest-1", "anechoic-1",
    ⟨"model-inputs", "templates", "identities", "declarations"⟩⟩

def makeFormalReceipt (publisher : Component) (output : String) (model structurePin : Option String) :
    FormalReceipt :=
  ⟨runtimeScope, formalInput.invocationId, formalInput.manifest, formalInput.anechoicGeneration,
    publisher, output, model, structurePin⟩

def modelCommit : FormalReceipt := makeFormalReceipt .projectModel "model-1" none none
def structureCommit : FormalReceipt := makeFormalReceipt .projectStructure "structure-1" (some "model-1") none
def architectureCommit : FormalReceipt :=
  makeFormalReceipt .architecture "arch-1" (some "model-1") (some "structure-1")

def exampleFormalBasis : FormalBasis := ⟨formalInput, "model-1", "structure-1", "arch-1"⟩

def formalCandidate : List RuntimeEvent :=
  [.beginFormal formalInput, .commitModel modelCommit, .commitStructure structureCommit,
   .commitArchitecture architectureCommit]

def implementationStart : ImplementationStart := ⟨runtimeScope, "watcher", exampleFormalBasis, "cursor-1"⟩
def manifestCommit : ManifestCommit :=
  ⟨runtimeScope, .processors, "manifest-1", "manifest-2", "anechoic-1", "manifest-tables-2"⟩

example : step shipped startupInput {} (.startAnechoic "watcher") = none ∧
    run shipped startupInput {} (bootstrapReady ++ [.startImplementation implementationStart]) = none := by decide

example : run shipped startupInput {} (startup ++ [.commitForeground foregroundCommit]) = none ∧
    (run shipped startupInput {} bootstrapReady).map
      (fun runtime => (runtime.apiReady, runtime.archiveComplete)) = some (true, false) ∧
    (let reload := startup ++ [.commitStaging stagedForeground, .activateManifest manifestCommit,
        .activateManifest { manifestCommit with previousManifest := "manifest-2", manifest := "manifest-3" }]
     (run shipped startupInput {} (reload ++ [.commitForeground foregroundCommit])).map
       (fun state => (state.foregroundReadyFor runtimeScope, state.archiveComplete, state.config.map BootInput.manifest)) =
       some (true, false, some "manifest-3") ∧
     run shipped startupInput {} (reload ++
       [.commitForeground { foregroundCommit with manifest := "manifest-3" }]) = none) := by decide

def exampleActivation : FormalActivationInputs :=
  ⟨runtimeScope, formalInput.manifest, formalInput.anechoicGeneration, formalInput.hashes⟩

example : (run shipped startupInput {} (bootstrapReady ++ formalCandidate)).bind RuntimeState.activeModel =
    some "bootstrap" := by decide

example : (run shipped startupInput {} (bootstrapReady ++ formalCandidate ++
    [.activateFormal exampleFormalBasis exampleActivation, .startImplementation implementationStart])).map
    RuntimeState.implementationRunning = some true := by decide

example : run shipped startupInput {} (bootstrapReady ++ [.stopProject runtimeScope, .loadBootstrap startupInput]) =
    none ∧ step shipped startupInput {} (.loadBootstrap { startupInput with anechoicRoots := ["other"] }) =
    none := by decide

example :
    (run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput, .commitModel modelCommit,
      .rejectFormal formalInput "Structure failed"])).map
      (fun state => (state.apiReady, state.formalBuild, state.projectionModel)) =
    some (true, .idle, some modelCommit.output) := by decide

end Anechoic.Programmatic
