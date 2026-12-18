open Anechoic.Programmatic

#guard
  let checked := do
    let running ← run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput])
    let first ← (_root_.reload_project_manifest running manifestCommit).toOption
    let newest := { manifestCommit with
      previousManifest := manifestCommit.manifest
      manifest := "manifest-3"
      tablesCommit := "project-settings-3" }
    let last ← (_root_.reload_project_manifest first.state newest).toOption
    let finished ← run shipped startupInput last.state
      [.commitModel modelCommit, .commitStructure structureCommit, .commitArchitecture architectureCommit]
    let settled ← step shipped startupInput finished (.activateFormal exampleFormalBasis exampleActivation)
    let next := { formalInput with
      invocationId := "after-reload"
      manifest := newest.manifest
      hashes := { formalInput.hashes with architectureDeclarations := "new-contract" } }
    let next_stage := FormalBuild.architectureNext next modelCommit.output structureCommit.output
    return (
      first.state.config == running.config &&
      last.state.config == running.config &&
      last.state.committedManifest == some newest &&
      finished.config == running.config &&
      settled.activeBasis == some exampleFormalBasis &&
      (settled.config.map BootInput.manifest) == some newest.manifest &&
      (beginFormal settled next (some next.anechoicGeneration) (some next_stage)).isSome)
  checked == some true
