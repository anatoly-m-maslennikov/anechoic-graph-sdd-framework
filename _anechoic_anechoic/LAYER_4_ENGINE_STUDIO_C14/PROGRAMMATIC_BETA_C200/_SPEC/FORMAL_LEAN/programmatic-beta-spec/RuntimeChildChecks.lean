import RuntimeChecks

namespace Anechoic.Programmatic

def freshBoot : BootInput := { startupInput with startupDatabase := .fresh "new-database" }

def freshCall : DatabaseCall :=
  ⟨"new-database", startupInput.database,
    ⟨⟨runtimeScope.project, runtimeScope.runtime, runtimeScope.instanceId, .engineRuntime,
      startupInput.database.name, "provision_database"⟩, .dbAdapter, .dbProvision⟩,
    .provision⟩

def freshGrant : DatabaseGrant :=
  ⟨⟨freshCall.request.scope, .dbAdapter, .dbProvision, .rw⟩, startupInput.database, [], []⟩

def freshReceipt : DatabaseProvisionCommit := ⟨freshCall, startupInput.database⟩

example : run shipped freshBoot {}
    [.loadBootstrap freshBoot, .openDb startupDbGrant startupDbOpening] = none := by decide

example : (run shipped freshBoot {} [.loadBootstrap freshBoot, .provisionDb freshGrant freshReceipt,
    .openDb startupDbGrant startupDbOpening, .installSchema startupSchema, .startAnechoic "watcher"]).map
      RuntimeState.stage = some .anechoicRunning := by decide

example : run shipped startupInput {} [.loadBootstrap startupInput, .provisionDb freshGrant freshReceipt] =
    none := by decide

example : run shipped freshBoot {} [.loadBootstrap freshBoot,
    .provisionDb freshGrant { freshReceipt with database := ⟨"project-db", "other-store"⟩ }] = none := by decide

example : run shipped freshBoot {} [.loadBootstrap freshBoot,
    .provisionDb startupDbGrant freshReceipt] = none := by decide

example : run shipped freshBoot {} [.loadBootstrap freshBoot,
    .provisionDb freshGrant freshReceipt, .provisionDb freshGrant freshReceipt] = none := by decide

def duringInitialCapture : List RuntimeEvent :=
  bootstrapReady ++ formalCandidate ++ [.activateFormal exampleFormalBasis exampleActivation, .startImplementation implementationStart,
    .activateManifest manifestCommit]

def initialCapture : StagingReceipt :=
  ⟨runtimeScope, .implementation, "watcher", "impl-1", none, ["src"],
    [.renamed "src/old" "src/new", .removed "src/gone"], [], .continuous,
    some exampleFormalBasis, some "cursor-1", some "cursor-2"⟩

example : (run shipped startupInput {} (duringInitialCapture ++ [.commitStaging initialCapture])).map
    (fun state => (state.implementationPin, state.implementationCursor, state.implementationSchemaBasis,
      state.activeBasis)) = some (some "impl-1", some "cursor-2", some exampleFormalBasis, some exampleFormalBasis) := by decide

example : run shipped startupInput {} (duringInitialCapture ++
    [.commitStaging { initialCapture with coveredPaths := ["new-root"], effects := [] }]) = none := by decide

example : run shipped startupInput {} (duringInitialCapture ++
    [.commitStaging { initialCapture with coveredSince := some "cursor-gap" }]) = none := by decide

example : (run shipped startupInput {} duringInitialCapture).bind
    (fun state => attachWatcher state runtimeScope .implementation ["src"]) = some "watcher" := by decide

example : (run shipped startupInput {} duringInitialCapture).bind
    (fun state => attachWatcher state runtimeScope .implementation ["new-root"]) = none := by decide

def movingIntake : RuntimeState :=
  { config := some startupInput
    foregroundPin := some "foreground-pinned"
    anechoicPin := some "an-current"
    implementationPin := some "impl-current"
    activeBasis := some exampleFormalBasis
    formalBuild := .modelNext { formalInput with anechoicGeneration := "candidate-pinned" } }

def workQueue : WorkQueue := { scope := runtimeScope, processor := .implementationAnalysis }

def queuedIntake : WorkQueue :=
  let running : BuildBasis :=
    { project := runtimeScope.project, processor := .implementationAnalysis, generationPins := ["an-running", "impl-running"],
      sectionHashes := [] }
  let queued := { running with generationPins := ["an-queued"] }
  enqueueInputChange (dispatchNext (enqueueInputChange workQueue running)) queued

example : protectedStagingPins movingIntake [queuedIntake] =
    ["foreground-pinned", "an-current", "impl-current", "candidate-pinned", "anechoic-1",
     "an-running", "impl-running", "an-queued"] := by decide

example : permitsStagingCleanup movingIntake [queuedIntake]
    (protectedStagingPins movingIntake [queuedIntake]) ["old-staging"] = true ∧
    permitsStagingCleanup movingIntake [queuedIntake]
    (protectedStagingPins movingIntake [queuedIntake]) ["an-running"] = false ∧
    permitsStagingCleanup movingIntake [queuedIntake]
      (protectedStagingPins movingIntake []).eraseDups ["old-staging"] = false := by decide

example : let switched := { movingIntake with
              implementationPin := none
              implementation := some implementationStart
              activeBasis := some { exampleFormalBasis with input :=
                { formalInput with anechoicGeneration := "later-formal" } } };
    (protectedStagingPins switched []).contains "anechoic-1" = true := by decide

example :
    let staleInput := { formalInput with invocationId := "old-refresh" }
    let staleCapture := { stagedForeground with
      phase := .continuous
      generation := "old-unpublished"
      previousGeneration := some "anechoic-1" }
    let currentCapture := { staleCapture with generation := "latest", previousGeneration := some "old-unpublished" }
    let reload := { manifestCommit with anechoicGeneration := "latest" }
    let beforeReload := bootstrapReady ++ formalCandidate ++ [.activateFormal exampleFormalBasis exampleActivation,
      .commitStaging staleCapture, .beginFormal staleInput, .commitStaging currentCapture]
    let reloads := [.activateManifest reload,
      .activateManifest { reload with previousManifest := "manifest-2", manifest := "manifest-1" }]
    let sealed := fun (receipt : FormalReceipt) => { receipt with
      invocationId := staleInput.invocationId
      anechoicGeneration := staleInput.anechoicGeneration }
    let modelEvent := RuntimeEvent.commitModel (sealed modelCommit)
    let structureEvent := RuntimeEvent.commitStructure (sealed structureCommit)
    let architectureEvent := RuntimeEvent.commitArchitecture (sealed architectureCommit)
    let replay := { staleInput with anechoicGeneration := "latest" }
    let fresh := { replay with invocationId := "new-build" }
    let released := fun events => (run shipped startupInput {} events).any (fun state =>
      state.formalBuild == .idle && !state.formalBuildSuperseded && state.activeBasis == some exampleFormalBasis &&
      state.formalJobs.contains staleInput.invocationId &&
      !(protectedStagingPins state []).contains "old-unpublished")
    let duringModel := beforeReload ++ reloads
    let duringStructure := beforeReload ++ [modelEvent] ++ reloads
    let duringArchitecture := beforeReload ++ [modelEvent, structureEvent] ++ reloads
    (run shipped startupInput {} duringModel).any
      (fun state => state.formalBuildSuperseded && state.formalBuild.input == some staleInput) = true ∧
    released (duringModel ++ [modelEvent]) = true ∧
    released (duringStructure ++ [structureEvent]) = true ∧
    released (duringArchitecture ++ [architectureEvent]) = true ∧
    run shipped startupInput {} (duringModel ++ [modelEvent, structureEvent]) = none ∧
    run shipped startupInput {} (duringModel ++ [modelEvent, .beginFormal replay]) = none ∧
    run shipped startupInput {} (duringModel ++ [modelEvent, .beginFormal fresh]) = none ∧
    ((run shipped startupInput {} (duringStructure ++ [structureEvent])).bind fun state =>
      beginFormal { state with publishedAtomStage := some "latest" } fresh).isSome = true := by decide

example :
    let afterLoad := (run shipped startupInput {} (duringInitialCapture ++ [.commitStaging initialCapture])).getD {}
    let nextBasis := { exampleFormalBasis with input := { formalInput with manifest := "manifest-2" } }
    let afterSwitch := { afterLoad with activeBasis := some nextBasis }
    let delta := { initialCapture with
      generation := "impl-2"
      previousGeneration := some "impl-1"
      coveredPaths := ["src/new"]
      effects := [.changed "src/new"]
      coveredSince := some "cursor-2"
      coveredThrough := some "cursor-3" }
    let compatible := commitStaging afterLoad delta
    let incompatible := { delta with schemaBasis := some nextBasis }
    let freshCapture := commitStaging afterSwitch { incompatible with coveredPaths := ["src"] }
    let oldWork := dispatchNext (enqueueInputChange workQueue
      { project := runtimeScope.project
        processor := .implementationAnalysis
        generationPins := ["impl-1"]
        sectionHashes := [] })
    (compatible.bind RuntimeState.implementationPin = some "impl-2") ∧
    (commitStaging afterSwitch incompatible = none) ∧
    (freshCapture.bind RuntimeState.implementationSchemaBasis = some nextBasis) ∧
    freshCapture.any (fun state =>
      !(protectedStagingPins state []).contains "impl-1" &&
      (protectedStagingPins state [oldWork]).contains "impl-1") = true := by decide

end Anechoic.Programmatic
