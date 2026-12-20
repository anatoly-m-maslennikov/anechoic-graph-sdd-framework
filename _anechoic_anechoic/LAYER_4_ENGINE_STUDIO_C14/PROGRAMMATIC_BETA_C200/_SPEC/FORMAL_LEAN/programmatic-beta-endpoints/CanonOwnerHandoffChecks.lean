open Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (projectionAfterModel reserveAtomProjection settleAtomProjection pendingStagedAtomProjection)
open Anechoic.Programmatic.RuntimeFormalDispatch
open CanonStageFixtures

private def publish_model (input : FormalInput) : Option FormalReceipt := do
  let basis : ModelCompiler.BuildBasis := ⟨input.scope.project, input.hashes.modelManifests, "canonical"⟩
  let store := CanonAttemptFixtures.store input.scope startupInput.database
  let plan := Anechoic.CanonModelEndpoint.plan input.scope "7" basis input.hashes.templates
  let prior := CanonAttemptFixtures.invocation input.scope .projectModel 7
  let work := { prior with basis := { prior.basis with
    generationPins := [input.anechoicGeneration]
    formalInputs := some ⟨input.manifest, plan.work⟩ } }
  let started ← (Anechoic.CanonBuildRun.start plan store "trace" work).result.toOption
  let compile := fun _ =>
    ⟨⟨.publish ⟨basis.canonical_model_hash, ModelEngineFixtures.candidate.model_hash⟩, []⟩,
      ModelEngineFixtures.candidate⟩
  let hash := fun _ => String.ofList (List.replicate 64 'a')
  (Anechoic.CanonModelEndpoint.build_model input "7" basis input.hashes.templates started store "trace"
    hash compile (fun _ => ModelEngineFixtures.observe .committed)).runtime_commit

private def finish_builders (input : FormalInput) (model : String) (state : RuntimeState) :
    Option RuntimeState := do
  let invocation : Invocation StructureBuilder.Basis := ⟨input.scope, "8", ⟨model, input.hashes.componentIdentities⟩⟩
  let roster ← (StructureBuilder.compile_identities invocation.basis { identity_model with pin := model }
    CanonStageFixtures.roster []).toOption
  let structure_result ← run_builder (Stage1StructureSolution.compileStructure invocation) roster
    (target := startupInput.database) (input := input)
  let next ← structure_result.advance_runtime shipped startupInput state
  let .architectureNext _ current_model structure_pin := next.formalBuild | none
  let invocation : Invocation FormalSpecBuilder.Basis :=
    ⟨input.scope, "9", ⟨current_model, structure_pin, input.hashes.architectureDeclarations⟩⟩
  let reviewed : FormalSpecBuilder.SpecInput := ⟨structure_pin, roster, [], [], (fun _ _ => none), [], []⟩
  let declarations ← (FormalSpecBuilder.compile_declarations invocation.basis reviewed [] []).toOption
  let architecture_result ← run_builder (Stage1ArchitectureSolution.publishToBeGraph invocation) declarations
    (target := startupInput.database) (input := input)
  architecture_result.advance_runtime shipped startupInput next

#guard
  let checked : Option Bool := do
    let input := formalInput
    let runtime ← run shipped startupInput {} (bootstrapReady ++ [.beginFormal input])
    let first := { stagedForeground with
      phase := .continuous
      generation := "staged-2"
      previousGeneration := some stagedForeground.generation }
    let latest := { first with generation := "staged-3", previousGeneration := some first.generation }
    let waiting ← run shipped startupInput runtime [.commitStaging first, .commitStaging latest]
    let old : Anechoic.Programmatic.Endpoint.AtomProjectionCommit :=
      ⟨⟨input.scope, "initial", input.anechoicGeneration, input.manifest, shipped.bootstrapModel, none⟩,
        .atomProjection, foregroundCommit.publication⟩
    let model ← publish_model input
    let after_model ← step shipped startupInput waiting (.commitModel model)
    let some (.refresh refresh) := projectionAfterModel after_model old | none
    let reserved ← reserveAtomProjection after_model stagedForeground refresh
    let refreshed ← settleAtomProjection reserved refresh (.committed { old with request := refresh, generation := "refreshed" })
    let after_spec ← finish_builders input model.output refreshed
    let .staged linked := after_spec.formalBuild | none
    let active ← step shipped startupInput after_spec (.activateFormal linked exampleActivation)
    let catch_up := { refresh with jobId := "catch-up", anechoicGeneration := latest.generation }
    let catching_up ← reserveAtomProjection active latest catch_up
    let caught_up ← settleAtomProjection catching_up catch_up
      (.committed { old with request := catch_up, generation := "current-atoms" })
    let changed : Anechoic.Programmatic.Endpoint.FormalSectionRow :=
      { key := ⟨"AN-S-100", .formalClaim⟩, hash := "new", updatedAt := "now", atomVersion := 2 }
    let builders := RuntimeHashDiscovery.changed_builders
      ⟨input.scope, startupInput.database, [changed], [{ changed with hash := "prior" }]⟩
    let followup := builders.map (Anechoic.Programmatic.Endpoint.FormalTrigger.mk input.scope.project)
    let queued ← enqueue_discovered_triggers { scope := input.scope } followup
    let squashed ← enqueue_discovered_triggers queued followup
    pure (pendingStagedAtomProjection waiting == none && refresh.anechoicGeneration == input.anechoicGeneration &&
      linked.input == input && linked.model == model.output && active.activeBasis == some linked &&
      pendingStagedAtomProjection active == some latest.generation &&
      pendingStagedAtomProjection caught_up == none && caught_up.publishedAtomStage == some latest.generation &&
      squashed.pending == [.model])
  checked.getD false
