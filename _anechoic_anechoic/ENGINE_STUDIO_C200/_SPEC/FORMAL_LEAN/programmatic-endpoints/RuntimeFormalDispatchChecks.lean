open Anechoic.Programmatic Anechoic.Programmatic.RuntimeFormalDispatch
open Anechoic.Programmatic.Endpoint (FormalKind pendingStagedAtomProjection projectionAfterModel
  admitsAtomProjection reserveAtomProjection settleAtomProjection suppliesCanonProjection)

private def ready_state : RuntimeState := (run shipped startupInput {} (bootstrapReady ++ [.beginFormal formalInput])).getD {}
private def queue : Queue := ⟨runtimeScope, [.model, .structureIdentity], none, 5, none⟩
private def request : Request := ⟨runtimeScope, .model⟩

private def published : Anechoic.Programmatic.Endpoint.AtomProjectionCommit :=
  ⟨⟨runtimeScope, "atom-projection", ready_state.anechoicPin.getD "", startupInput.manifest,
    startupInput.shippedModel, none⟩, .atomProjection, foregroundCommit.publication⟩

#guard (enqueue_discovered_triggers queue
    [⟨runtimeScope.project, .architecture⟩, ⟨runtimeScope.project, .model⟩]).any
    (fun result => result.pending == [.model, .structureIdentity, .architecture])

#guard (enqueue_discovered_triggers queue [⟨"foreign", .model⟩]).isNone

private def attempt_store : Anechoic.CanonAttempt.Store :=
  CanonAttemptFixtures.store runtimeScope startupInput.database

private def start (owner : Component) (issued : IssuedTrigger) :=
  let invocation := CanonAttemptFixtures.invocation issued.request.scope owner issued.attempt_id
  let basis := { invocation.basis with
    generationPins := [issued.projection.request.anechoicGeneration]
    formalInputs := invocation.basis.formalInputs.map
      (fun input => { input with manifest := issued.projection.request.manifest, work := issued.work }) }
  Anechoic.CanonAttempt.start attempt_store "trace" { invocation with basis }

private def handoff (owner : Component) (issued : IssuedTrigger) : Handoff :=
  match (start owner issued).result with
  | .ok receipt => .accepted receipt
  | .error _ => .unknown

private def terminal (owner : Component) (issued : IssuedTrigger) (outcome : Attempt) :=
  (start owner issued).result.toOption.bind fun attempt =>
    (Anechoic.CanonAttempt.settle attempt_store "trace" attempt outcome []).result.toOption

#guard
  let dispatched := _root_.dispatch_processor ready_state published queue handoff "trace" request
  match dispatched.result with
  | .ok issued => dispatched.queue.pending == [.structureIdentity] &&
      dispatched.queue.in_flight == some issued && issued.attempt_id == 5 && dispatched.queue.next_id == 6 &&
      dispatched.queue.start_commit == some (runtimeScope.instanceId ++ "/5/canon-start/native") &&
      (terminal .projectStructure issued .committed |>.bind
        (settle_owned_trigger startupInput dispatched.queue)).isNone &&
      (terminal .projectModel { issued with attempt_id := 6 } .committed |>.bind
        (settle_owned_trigger startupInput dispatched.queue)).isNone &&
      (terminal .projectModel issued (.unknown "lost") |>.bind
        (settle_owned_trigger startupInput dispatched.queue)).isNone &&
      (terminal .projectModel issued .committed |>.bind
        (settle_owned_trigger startupInput dispatched.queue)).any (·.in_flight.isNone)
  | _ => false

#guard
  let dispatched := _root_.dispatch_processor ready_state published queue (fun _ _ => .unknown) "trace" request
  match dispatched.result with
  | .error (.internal_error (.builder_dispatch_unknown 5) "trace") =>
    match (_root_.dispatch_processor ready_state published dispatched.queue (fun _ _ => .unknown) "trace" request).result with
    | .error (.invalid_input _) => dispatched.queue.in_flight.isSome && dispatched.queue.pending == [.structureIdentity]
    | _ => false
  | _ => false

#guard
  let got := _root_.dispatch_processor ready_state published queue
    (fun _ issued => handoff .architecture issued) "trace" request
  match got.result with
  | .error (.internal_error (.builder_dispatch_unknown 5) "trace") => got.queue.in_flight.isSome
  | _ => false

#guard
  let got := _root_.dispatch_processor ready_state published queue (fun _ _ => .refused_before_start) "trace" request
  match got.result with
  | .error (.internal_error (.builder_dispatch_refused 5) "trace") =>
    got.queue.in_flight.isNone && got.queue.pending == [.structureIdentity] && got.queue.next_id == 6
  | _ => false

#guard
  let got := _root_.dispatch_processor ready_state published queue (fun _ _ => .unknown) "trace"
    { request with kind := .structureIdentity }
  match got.result with
  | .error (.invalid_input _) => got.queue.in_flight.isNone && got.queue.pending == queue.pending
  | _ => false

#guard
  let stale := { published with request := { published.request with model := "foreign-model" } }
  let got := _root_.dispatch_processor ready_state stale queue handoff "trace" request
  match got.result with
  | .error (.invalid_input _) => got.queue.in_flight.isNone && got.queue.pending == queue.pending
  | _ => false

#guard
  let result := _root_.dispatch_processor ready_state published queue
    (fun owner issued => handoff owner { issued with work := .model "foreign" "templates" }) "trace" request
  match result.result with
  | .error (.internal_error (.builder_dispatch_unknown 5) _) => result.queue.in_flight.isSome
  | _ => false

private def settle_dispatched (reply : DispatchReply) (owner : Component) (outcome : Attempt) : Option Queue := do
  let issued ← reply.result.toOption
  let receipt ← terminal owner issued outcome
  settle_owned_trigger startupInput reply.queue receipt

private def model_only :=
  _root_.dispatch_processor ready_state published { queue with pending := [.model] } handoff "trace" request

#guard
  let finished := do
    let queued ← settle_dispatched model_only .projectModel .committed
    let model_receipt := { modelCommit with output := published.request.model }
    let after_model ← step shipped startupInput ready_state (.commitModel model_receipt)
    let structure_reply := _root_.dispatch_processor after_model published
      queued handoff "trace" { request with kind := .structureIdentity }
    let after_structure ← settle_dispatched structure_reply .projectStructure .committed
    let structure_state ← step shipped startupInput after_model
      (.commitStructure { structureCommit with model := some published.request.model })
    let architecture := _root_.dispatch_processor structure_state published
      after_structure handoff "trace" { request with kind := .architecture }
    let newer_stage := { stagedForeground with
      generation := "latest-stage", phase := .continuous,
      previousGeneration := some stagedForeground.generation, effects := [.changed "atoms/model.md"] }
    let editing ← step shipped startupInput structure_state (.commitStaging newer_stage)
    let settled ← settle_dispatched architecture .architecture .committed
    let first_arch := { architectureCommit with model := some published.request.model }
    let first_finished ← step shipped startupInput editing (.commitArchitecture first_arch)
    let .staged first_basis := first_finished.formalBuild | none
    let idle ← step shipped startupInput first_finished (.activateFormal first_basis exampleActivation)
    let latest_request := { published.request with
      jobId := "latest-projection", anechoicGeneration := newer_stage.generation }
    let latest := { published with request := latest_request, generation := "latest-atoms" }
    let reserved ← Anechoic.Programmatic.Endpoint.reserveAtomProjection idle newer_stage latest_request
    let available ← Anechoic.Programmatic.Endpoint.settleAtomProjection reserved latest_request (.committed latest)
    let followup := { formalInput with
      invocationId := "follow-up", anechoicGeneration := newer_stage.generation,
      hashes := { formalInput.hashes with modelManifests := "latest-model-inputs", templates := "latest-templates" } }
    let pending ← enqueue_discovered_triggers settled
      [⟨runtimeScope.project, .model⟩, ⟨runtimeScope.project, .model⟩]
    let running ← beginFormal available followup (some newer_stage.generation)
    let issued := _root_.dispatch_processor running latest pending handoff "trace" request
    let started ← issued.result.toOption
    let received := { model_receipt with
      invocationId := followup.invocationId,
      anechoicGeneration := followup.anechoicGeneration }
    let committed ← step shipped startupInput running (.commitModel received)
    let after_followup ← settle_dispatched issued .projectModel .committed
    let next_structure := _root_.dispatch_processor committed latest
      after_followup handoff "trace" { request with kind := .structureIdentity }
    let next_structure_queue ← settle_dispatched next_structure .projectStructure .committed
    let followup_receipt := fun publisher output model structurePin =>
      FormalReceipt.mk followup.scope followup.invocationId followup.manifest followup.anechoicGeneration
        publisher output model structurePin
    let latest_structure ← step shipped startupInput committed
      (.commitStructure (followup_receipt .projectStructure "latest-structure" (some latest.request.model) none))
    let next_architecture := _root_.dispatch_processor latest_structure latest
      next_structure_queue handoff "trace" { request with kind := .architecture }
    let final_queue ← settle_dispatched next_architecture .architecture .committed
    let final_state ← step shipped startupInput latest_structure
      (.commitArchitecture (followup_receipt .architecture "latest-architecture"
        (some latest.request.model) (some "latest-structure")))
    let .staged latest_basis := final_state.formalBuild | none
    pure (settled.pending.isEmpty && pending.pending == [.model] && started.projection == latest &&
      started.work == .model followup.hashes.modelManifests followup.hashes.templates &&
      issued.queue.pending.isEmpty && after_followup.pending == [.structureIdentity, .architecture] &&
      latest_basis.input == followup && latest_basis.architecturePin == "latest-architecture" &&
      final_queue.pending.isEmpty && final_queue.in_flight.isNone)
  finished == some true

#guard (settle_dispatched model_only .projectModel (.failed "compile failed")).any
  (fun result => result.pending.isEmpty && result.in_flight.isNone)

#guard (settle_dispatched model_only .projectModel (.unknown "reply lost")).isNone

#guard
  let identity_only := do
    let identity_row : Anechoic.Programmatic.Endpoint.FormalSectionRow :=
      { key := ⟨"AN-S-100", .identity⟩, hash := "changed", updatedAt := "time", atomVersion := 2 }
    let hashes : Anechoic.Programmatic.RuntimeHashDiscovery.HashSnapshot :=
      ⟨runtimeScope, startupInput.database, [identity_row], [{ identity_row with hash := "old" }]⟩
    let staged := { stagedForeground with
      generation := "anechoic-2"
      previousGeneration := some stagedForeground.generation
      phase := .continuous
      effects := [.changed "atoms/identity.md"] }
    let input := { formalInput with
      invocationId := "identity-only"
      anechoicGeneration := staged.generation
      hashes := { formalInput.hashes with componentIdentities := "identities-2" } }
    let projection : Anechoic.Programmatic.Endpoint.AtomProjectionCommit :=
      ⟨⟨runtimeScope, "projection-2", staged.generation, input.manifest, modelCommit.output, none⟩,
        .atomProjection, "data-2"⟩
    let active ← run shipped startupInput {} (bootstrapReady ++ formalCandidate ++
      [.activateFormal exampleFormalBasis exampleActivation, .commitStaging staged])
    let reserved ← Anechoic.Programmatic.Endpoint.reserveAtomProjection active staged projection.request
    let projected ← Anechoic.Programmatic.Endpoint.settleAtomProjection reserved projection.request (.committed projection)
    let state ← beginFormal projected input (some staged.generation) (some (.structureNext input modelCommit.output))
    let triggers := Anechoic.Programmatic.RuntimeHashDiscovery.changed_builders hashes
    let pending ← enqueue_discovered_triggers { scope := runtimeScope }
      (triggers.map (Anechoic.Programmatic.Endpoint.FormalTrigger.mk runtimeScope.project))
    let reply := _root_.dispatch_processor state projection pending handoff "trace" ⟨runtimeScope, .structureIdentity⟩
    let queued ← settle_dispatched reply .projectStructure .committed
    let already_queued := { reply with queue := { reply.queue with pending := [.architecture] } }
    let deduplicated ← settle_dispatched already_queued .projectStructure .committed
    let failed ← settle_dispatched reply .projectStructure (.failed "compile failed")
    let committed ← step shipped startupInput state (.commitStructure { structureCommit with
      invocationId := input.invocationId, anechoicGeneration := staged.generation, output := "structure-2" })
    let follow := _root_.dispatch_processor committed projection queued handoff "trace" ⟨runtimeScope, .architecture⟩
    return triggers == [.structureIdentity] && reply.queue.pending.isEmpty &&
      queued.pending == [.architecture] && queued.in_flight.isNone &&
      deduplicated.pending == [.architecture] && failed.pending.isEmpty &&
      (settle_dispatched reply .projectStructure (.unknown "reply lost")).isNone &&
      follow.result.toOption.any (·.work == .architecture modelCommit.output "structure-2" input.hashes.architectureDeclarations)
  identity_only == some true

#guard
  let finished := do
    let second := { stagedForeground with
      phase := .continuous
      generation := "anechoic-2"
      previousGeneration := some stagedForeground.generation }
    let newest := { second with generation := "anechoic-3", previousGeneration := some second.generation }
    let staged ← step shipped startupInput ready_state (.commitStaging second)
    let staged ← step shipped startupInput staged (.commitStaging newest)
    let projected_model := "updated-model-and-templates"
    let next := { published.request with
      jobId := "next", anechoicGeneration := newest.generation, model := projected_model }
    let after_model ← step shipped startupInput staged (.commitModel { modelCommit with output := projected_model })
    let some (.refresh refresh) := projectionAfterModel after_model published | none
    let refreshed := { published with request := refresh, generation := "refreshed-atoms" }
    let refreshing ← reserveAtomProjection after_model stagedForeground refresh
    let before_structure ← settleAtomProjection refreshing refresh (.committed refreshed)
    let after_structure ← step shipped startupInput before_structure
      (.commitStructure { structureCommit with model := some projected_model })
    let after_spec ← step shipped startupInput after_structure
      (.commitArchitecture { architectureCommit with model := some projected_model })
    let .staged basis := after_spec.formalBuild | none
    let active ← step shipped startupInput after_spec
      (.activateFormal basis ⟨runtimeScope, formalInput.manifest, formalInput.anechoicGeneration, formalInput.hashes⟩)
    let catching_up ← reserveAtomProjection active newest next
    let caught_up ← settleAtomProjection catching_up next (.committed {
      published with request := next, generation := "caught-up-atoms" })
    return (([staged, after_model, before_structure, after_structure, after_spec].all fun state =>
        (pendingStagedAtomProjection state).isNone && !admitsAtomProjection state newest next) &&
      refresh.anechoicGeneration == stagedForeground.generation &&
      !admitsAtomProjection after_model newest refresh &&
      !suppliesCanonProjection after_model published &&
      suppliesCanonProjection before_structure refreshed &&
      suppliesCanonProjection after_structure refreshed &&
      basis.input.anechoicGeneration == stagedForeground.generation &&
      active.activeBasis == some basis &&
      pendingStagedAtomProjection active == some newest.generation &&
      !admitsAtomProjection active second { next with anechoicGeneration := second.generation } &&
      (pendingStagedAtomProjection catching_up).isNone &&
      (pendingStagedAtomProjection caught_up).isNone)
  finished == some true
