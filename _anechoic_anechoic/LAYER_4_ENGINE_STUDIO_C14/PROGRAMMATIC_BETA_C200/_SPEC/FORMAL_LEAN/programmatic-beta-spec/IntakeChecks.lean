import RuntimeChecks

namespace Anechoic.Programmatic

def activeRuntime : List RuntimeEvent := bootstrapReady ++ formalCandidate ++ [.activateFormal exampleFormalBasis exampleActivation]

def implementationReceipt : StagingReceipt :=
  ⟨runtimeScope, .implementation, "watcher", "impl-1", none, ["src"], [], [], .continuous,
    some exampleFormalBasis, some "cursor-1", some "cursor-2"⟩

example : run shipped startupInput {} [.loadBootstrap startupInput,
    .openDb startupDbGrant { startupDbOpening with connection :=
      { startupDbOpening.connection with database := ⟨"project-db", "wrong-store"⟩ } }] =
    none := by decide
example :
    let start := [.loadBootstrap startupInput, .openDb startupDbGrant startupDbOpening]
    run shipped startupInput {} (start ++ [.installSchema { startupSchema with publisher := .engineRuntime }]) = none ∧
    run shipped startupInput {} (start ++ [.installSchema { startupSchema with installed := [] }]) = none ∧
    run shipped startupInput {} (start ++ [.installSchema { startupSchema with writer := startupDbOpening }]) = none ∧
    run shipped startupInput {} (start ++ [.installSchema { startupSchema with inspection :=
      { startupSchema.inspection with footprints := [⟨.schemaDefinition, [], ["stg.atoms"]⟩] } }]) = none := by decide
example : let unshipped := { startupInput with shippedModel := "from-caller" };
    step shipped unshipped {} (.loadBootstrap unshipped) = none := by decide
example : run shipped startupInput {} (startup ++ [.commitStaging stagedForeground,
    .commitForeground { foregroundCommit with anechoicGeneration := "unknown" }]) =
    none := by decide
example : run shipped startupInput {} (startup ++ [.commitStaging stagedForeground,
    .commitForeground { foregroundCommit with scope := { runtimeScope with instanceId := "other" } }]) =
    none := by decide
example : run shipped startupInput {} (startup ++ [.commitStaging { stagedForeground with watcher := "different" }]) =
    none := by decide
example : run shipped startupInput {} (startup ++ [.commitStaging { stagedForeground with
    effects := [.renamed "atoms/old" "outside/new"] }]) = none := by decide
example : (run shipped startupInput {} (startup ++ [.commitStaging { stagedForeground with
    coveredPaths := ["atoms/revisions"], effects := [.renamed "atoms/old" "atoms/new", .removed "atoms/gone"] }])).bind
    RuntimeState.anechoicPin = some "anechoic-1" := by decide
example : (run shipped startupInput {} (bootstrapReady ++ [.activateManifest manifestCommit])).bind RuntimeState.config =
    some { startupInput with manifest := "manifest-2" } := by decide
example : run shipped startupInput {} (bootstrapReady ++ [.activateManifest { manifestCommit with
    tablesCommit := "" }]) = none := by decide
example : run shipped startupInput {} (bootstrapReady ++ [.activateManifest { manifestCommit with
    publisher := .engineRuntime }]) = none := by decide
example : run shipped startupInput {} (bootstrapReady ++ [.activateManifest { manifestCommit with
    anechoicGeneration := "stale" }]) = none := by decide
example : run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput,
    .commitModel { modelCommit with invocationId := "stale" }]) = none := by decide
example : run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput, .commitModel modelCommit,
    .commitStructure { structureCommit with model := some "another-model" }]) = none := by decide
example : (run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput,
    .rejectFormal formalInput "Model invalid"])).bind RuntimeState.activeModel = some "bootstrap" := by decide
example : run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput,
    .rejectFormal formalInput "Model invalid", .beginFormal formalInput]) = none := by decide
example : run shipped startupInput {} (activeRuntime ++ [.activateManifest manifestCommit, .startImplementation implementationStart]) =
    none := by decide
example : (run shipped startupInput {} (activeRuntime ++ [.startImplementation implementationStart,
    .activateManifest manifestCommit])).bind RuntimeState.activeBasis = some exampleFormalBasis := by decide
example : run shipped startupInput {} (activeRuntime ++ [.commitStaging implementationReceipt]) = none := by decide
example : (run shipped startupInput {} (activeRuntime ++ [.startImplementation implementationStart,
    .commitStaging implementationReceipt])).bind RuntimeState.implementationPin = some "impl-1" := by decide
example : run shipped startupInput {} (activeRuntime ++ [.startImplementation implementationStart,
    .commitStaging { implementationReceipt with coveredPaths := ["src/subdirectory"] }]) = none := by decide
example : run shipped startupInput {} (activeRuntime ++ [.startImplementation implementationStart,
    .commitStaging { implementationReceipt with schemaBasis := none }]) = none := by decide

example : run shipped startupInput {} (activeRuntime ++ [.startImplementation implementationStart,
    .commitStaging { implementationReceipt with coveredSince := some "gap" }]) = none := by decide

end Anechoic.Programmatic
