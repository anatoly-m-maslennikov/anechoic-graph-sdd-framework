import RuntimeChecks

namespace Anechoic.Programmatic

private def reloaded := bootstrapReady ++ formalCandidate ++ [.acceptManifest manifestCommit]
private def changedInputs : FormalActivationInputs :=
  { exampleActivation with hashes := { exampleActivation.hashes with architectureDeclarations := "changed" } }

example : run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput,
    .commitArchitecture architectureCommit]) = none := by decide

example : (run shipped startupInput {} reloaded).map
    (fun state => (state.formalBuild, state.config.map BootInput.manifest)) =
    some (.staged exampleFormalBasis, some formalInput.manifest) ∧
  (run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis exampleActivation])).map
    (fun state => (state.activeBasis, state.activeManifest, state.config.map BootInput.manifest, state.formalBuild)) =
    some (some exampleFormalBasis, some formalInput.manifest, some manifestCommit.manifest, .idle) := by decide

example : run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis
    { exampleActivation with manifest := manifestCommit.manifest }]) = none ∧
  run shipped startupInput {} (reloaded ++ [.activateFormal
    { exampleFormalBasis with architecturePin := "foreign" } exampleActivation]) = none ∧
  run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis
    { exampleActivation with scope := { runtimeScope with instanceId := "foreign" } }]) = none := by decide

example :
    let capture := { stagedForeground with
      phase := .continuous
      generation := "new-staging"
      previousGeneration := some stagedForeground.generation }
    let updated := reloaded ++ [.commitStaging capture]
    (run shipped startupInput {} (updated ++ [.activateFormal exampleFormalBasis exampleActivation])).bind
      RuntimeState.activeBasis = some exampleFormalBasis ∧
    run shipped startupInput {} (updated ++ [.activateFormal exampleFormalBasis
      { exampleActivation with generation := capture.generation }]) = none := by decide

example : run shipped startupInput {} (reloaded ++ [.activateFormal exampleFormalBasis changedInputs]) = none ∧
  run shipped startupInput {} (reloaded ++ [.discardStaleFormal exampleFormalBasis exampleActivation]) = none ∧
  (run shipped startupInput {} (reloaded ++ [.discardStaleFormal exampleFormalBasis changedInputs])).map
    (fun state => (state.formalBuild, state.activeModel, state.formalJobs)) =
    some (.idle, some "bootstrap", [formalInput.invocationId]) := by decide

end Anechoic.Programmatic
