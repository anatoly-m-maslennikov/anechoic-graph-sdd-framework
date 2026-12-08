import RuntimeChecks

namespace Anechoic.Programmatic

private def reloaded := bootstrapReady ++ formalCandidate ++ [.activateManifest manifestCommit]
private def newInputs : FormalActivationInputs := { exampleActivation with manifest := manifestCommit.manifest }
private def changedInputs : FormalActivationInputs :=
  { newInputs with hashes := { newInputs.hashes with architectureDeclarations := "changed" } }

example : run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput,
    .commitArchitecture architectureCommit]) = none := by decide

example : (run shipped startupInput {} reloaded).map RuntimeState.formalBuild =
    some (.staged exampleFormalBasis) ∧
  (run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis newInputs,
    .startImplementation implementationStart])).map (fun state =>
      (state.activeBasis, state.activeManifest, state.formalJobs, state.implementationRunning)) =
    some (some exampleFormalBasis, some "manifest-2", [formalInput.invocationId], true) := by decide

example : run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis exampleActivation]) = none ∧
  run shipped startupInput {} (reloaded ++ [.activateFormal
    { exampleFormalBasis with architecturePin := "foreign" } newInputs]) = none ∧
  run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis
    { newInputs with scope := { runtimeScope with instanceId := "foreign" } }]) = none := by decide

example :
    let capture := { stagedForeground with
      phase := .continuous
      generation := "new-staging"
      previousGeneration := some stagedForeground.generation }
    let updated := reloaded ++ [.commitStaging capture]
    run shipped startupInput {} (updated ++ [.activateFormal exampleFormalBasis newInputs]) = none ∧
    (run shipped startupInput {} (updated ++ [.activateFormal exampleFormalBasis
      { newInputs with generation := capture.generation }])).bind RuntimeState.activeBasis =
      some exampleFormalBasis := by decide

example : run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis changedInputs]) = none ∧
  run shipped startupInput {} (reloaded ++ [.discardStaleFormal exampleFormalBasis newInputs]) = none ∧
  (run shipped startupInput {} (reloaded ++ [.discardStaleFormal exampleFormalBasis changedInputs])).map
    (fun state => (state.formalBuild, state.activeModel, state.formalJobs)) =
    some (.idle, some "bootstrap", [formalInput.invocationId]) := by decide

end Anechoic.Programmatic
