import FormalWorkHashes
import FormalAttemptHistory

namespace Anechoic.Programmatic

def FormalWork.expected (work : FormalWork) (input : FormalInput) : FormalBuild :=
  match work with
  | .model .. => .modelNext input
  | .structure modelPin _ => .structureNext input modelPin
  | .architecture modelPin structurePin _ => .architectureNext input modelPin structurePin

def FormalWork.selectsSection (work : FormalWork) (kind : ManifestKind) (part : Section) : Bool :=
  defaultSectionOwner kind part == some work.processor

def FormalWork.prerequisites : FormalWork → Option String × Option String
  | .model .. => (none, none)
  | .structure modelPin _ => (some modelPin, none)
  | .architecture modelPin structurePin _ => (some modelPin, some structurePin)

structure FormalProcessorJob where
  input : FormalInput
  invocation : Invocation
  work : FormalWork
  deriving DecidableEq, Repr

/-- The queue records the leaf invocation. The formal build records shared lineage and predecessor pins. -/
def fitsFormalDispatch (expected : FormalBuild) (queue : WorkQueue) (job : FormalProcessorJob) : Bool :=
  queue.scope == job.input.scope && queue.scope == job.invocation.scope &&
    queue.processor == job.work.processor && queue.inFlight == some job.invocation &&
    job.invocation.id > 0 && job.invocation.id <= 18446744073709551615 &&
    job.invocation.basis.processor == job.work.processor &&
    job.invocation.basis.project == job.input.scope.project &&
    job.invocation.basis.generationPins == [job.input.anechoicGeneration] &&
    job.invocation.basis.formalInputs == some ⟨job.input.manifest, job.work⟩ &&
    job.work.matchesDeclared job.input.hashes &&
    expected == job.work.expected job.input &&
    ([job.input.scope.project, job.input.scope.runtime, job.input.scope.instanceId,
      job.input.invocationId, job.input.manifest, job.input.anechoicGeneration] ++ job.work.pins).all
        (fun pin => !pin.isEmpty)

/-- Resolve the kind and owner from admitted staged and retained declarations, including removals. -/
def formalSectionError (job : FormalProcessorJob) (sectionKind : SectionKey → Option ManifestKind)
    (sectionOwner : SectionKey → Option Component) : Option String :=
  let basis := job.invocation.basis
  (basis.sectionHashes.map Prod.fst ++ basis.confirmedRemovals).findSome? fun key =>
    let owner := sectionOwner key
    if !owner.any belongsToProcessors then
      some "Formal input has no declared Processor owner"
    else if owner != some job.work.processor ||
        !(sectionKind key).any (fun kind => job.work.selectsSection kind key.part) then
      some "Formal section is outside the declared Processor scope"
    else none

inductive FormalTables where
  | model (compiledModel resolvedTemplates : String)
  | structure (componentIdentities seedIdentities : String)
  | architecture (boundaries contracts solutions toBe validation : String)
  deriving DecidableEq, Repr

def FormalTables.matches (tables : FormalTables) (work : FormalWork) : Bool :=
  match tables, work with
  | .model modelPin templates, .model .. => [modelPin, templates].all (fun pin => !pin.isEmpty)
  | .structure components seeds, .structure .. => [components, seeds].all (fun pin => !pin.isEmpty)
  | .architecture boundaries contracts solutions graph validation, .architecture .. =>
    [boundaries, contracts, solutions, graph, validation].all (fun pin => !pin.isEmpty)
  | _, _ => false

structure PreparedFormalOutput where
  pin : String
  tables : FormalTables
  deriving DecidableEq, Repr

/-- The DB Adapter supplies this observation for the transaction that wrote the tables and Last applied. -/
structure FormalProcessorSettlement where
  job : FormalProcessorJob
  output : Option PreparedFormalOutput
  tablesCommit : Option String
  sqlNow : String
  updates : List SectionDelta
  outcome : Attempt
  deriving DecidableEq, Repr

structure FormalProcessorCommit where
  receipt : FormalReceipt
  invocationId : Nat
  work : FormalWork
  tables : FormalTables
  tablesCommit : String
  publication : Publication
  deriving DecidableEq, Repr

inductive FormalProcessorOutcome where
  | committed (commit : FormalProcessorCommit)
  | refused (previous : Publication) (error : String)
  | unknown (error : String)
  deriving DecidableEq, Repr

private def FormalProcessorJob.receipt (job : FormalProcessorJob) (output : String) : FormalReceipt :=
  let (model, structurePin) := job.work.prerequisites
  ⟨job.input.scope, job.input.invocationId, job.input.manifest, job.input.anechoicGeneration,
   job.work.processor, output, model, structurePin⟩

private def formalPublication (sectionOwner : SectionKey → Option Component)
    (previous : Publication) (prepared : PreparedFormalOutput) (settled : FormalProcessorSettlement) :
    FormalProcessorOutcome :=
  let job := settled.job
  match settled.outcome, settled.tablesCommit with
  | .committed, some tablesCommit =>
    if settled.output != some prepared || tablesCommit.isEmpty then
      .refused previous "Formal transaction does not match prepared outputs"
    else
      match commitBuild sectionOwner previous job.invocation.basis (.ok prepared.pin) settled.sqlNow
          settled.updates .committed with
      | .committed published =>
        .committed ⟨job.receipt prepared.pin, job.invocation.id, job.work, prepared.tables, tablesCommit, published⟩
      | .refused prior error => .refused prior error
      | .unknown error => .unknown error
  | .committed, none => .refused previous "Formal commit receipt is missing"
  | .failed error, _ => .refused previous error
  | .unknown error, _ => .unknown error
  | .pending, _ => .refused previous "Formal invocation has not committed"

/-- The Runtime supplies the original admitted dispatch and its in-flight queue entry. -/
def settleFormalProcessor (expected : FormalBuild) (queue : WorkQueue) (job : FormalProcessorJob)
    (sectionKind : SectionKey → Option ManifestKind) (sectionOwner : SectionKey → Option Component)
    (previous : Publication) (prepared : Except String PreparedFormalOutput)
    (settled : FormalProcessorSettlement) : FormalProcessorOutcome :=
  if settled.job != job || !fitsFormalDispatch expected queue job then
    .refused previous "Formal invocation has an invalid basis"
  else if let some error := formalSectionError job sectionKind sectionOwner then
    .refused previous error
  else
    match prepared with
    | .error error => .refused previous error
    | .ok output =>
      if output.tables.matches job.work && !output.pin.isEmpty then
        formalPublication sectionOwner previous output settled
      else .refused previous "Formal output tables do not match the Processor contract"

/-- A Project Manifest reload retires obsolete pending work before dispatch.
    In-flight work and settled attempts retain their original pins and outcomes. -/
def retireObsoleteFormal (state : RuntimeState) (queue : WorkQueue) : WorkQueue :=
  match state.config with
  | some boot =>
    if boot.scope != queue.scope then queue else
      let obsolete := queue.pending.filter fun invocation =>
        invocation.basis.formalInputs.any (fun inputs => inputs.manifest != boot.manifest)
      { queue with
        pending := queue.pending.filter (fun invocation => !obsolete.contains invocation)
        acceptedInputChanges := queue.acceptedInputChanges.filter (fun basis =>
          !obsolete.any (fun invocation => invocation.basis == basis)) }
  | none => queue

/-- Reconcile a superseded Runtime slot using all three admitted formal queues.
    An in-flight leaf keeps its slot and staging pin until settlement. -/
def reconcileSupersededFormal (state : RuntimeState) (queues : List WorkQueue) :
    RuntimeState × List WorkQueue :=
  match state.config with
  | some boot =>
    let processors := queues.map WorkQueue.processor
    if queues.length == 3 && queues.all (fun queue => queue.scope == boot.scope) &&
        [Component.projectModel, .projectStructure, .architecture].all processors.contains then
      let queues := queues.map (retireObsoleteFormal state)
      (if queues.all (fun queue => queue.inFlight.isNone) then state.releaseSupersededFormal else state,
        queues)
    else (state, queues)
  | none => (state, queues)

/-- Automatic Runtime start uses the head admitted by formal discovery and retained
    for dispatch. A successful start moves that exact queue head in flight.
    Initial and explicit Runtime requests use the current generation. -/
def beginQueuedFormal (state : RuntimeState) (input : FormalInput) (queue : WorkQueue)
    (witness : FormalStartWitness) : WorkQueue × Option RuntimeState :=
  let queue := retireObsoleteFormal state queue
  let started := do
    let next ← queue.pending.head?
    let inputs ← next.basis.formalInputs
    let boot ← state.config
    if queue.formalHistoryReady && confirmsFormalStart boot next witness && queue.inFlight.isNone && queue.scope == input.scope && next.scope == input.scope &&
        next.trigger == .inputChange && queueAdmits queue next.basis &&
        next.id > 0 && next.id <= 18446744073709551615 &&
        queue.acceptedInputChanges.contains next.basis &&
        inputs.manifest == input.manifest && inputs.work.matchesDeclared input.hashes &&
        next.basis.generationPins == [input.anechoicGeneration] &&
        (retainedGenerationPins queue).contains input.anechoicGeneration then
      beginFormal state input (some input.anechoicGeneration) (some (inputs.work.expected input))
    else none
  (if started.isSome then dispatchNext queue else queue, started)

private def discoverExample (generation hash : String) (kind : ManifestKind)
    (prior : Publication) (records : List AttemptRecord := []) (removals : List FormalRemoval := [])
    (extra : List FormalSource := []) (templates : String := "templates")
    (queue : WorkQueue := {
      scope := ⟨"project", "runtime", "instance"⟩
      processor := .projectModel
      formalHistoryReady := true })
    (sourceSet : String := "model-manifests") :
    Option WorkQueue :=
  let installed : InstalledFramework := ⟨"framework", "bootstrap", "schema", []⟩
  let staging : StagingReceipt :=
    ⟨queue.scope, .anechoic, "watcher", generation, none, ["atoms"], [], [], .continuous, none, none, none⟩
  let metadata : PreModelTemplateMetadata :=
    ⟨queue.scope, generation, "framework", "bootstrap", templates, "projection-" ++ generation⟩
  let primary : FormalSource := ⟨⟨"model", .formalClaim⟩, kind, true, true, hash⟩
  (discoverFormalWork installed staging metadata ⟨"manifest-1", .model sourceSet templates⟩ queue .inputChange id
    ("sql-" ++ generation) (.ok (primary :: extra)) removals prior records).toOption

example :
    let key : SectionKey := ⟨"model", .formalClaim⟩
    let previous : Publication := { project := some "project", applied := [⟨key, "applied", "old"⟩] }
    let ignored : FormalSource := ⟨⟨"standalone", .formalClaim⟩, .component, true, true, "edited"⟩
    (discoverExample "stg-2" "applied" .model previous [] [] [ignored]).map WorkQueue.pending = some [] ∧
    (discoverExample "stg-2" "edited" .component previous [] [⟨key, .model, "atoms/model"⟩]).map
      WorkQueue.pending = some [] ∧
    (discoverExample "stg-2" "applied" .model previous [] [⟨key, .component, "atoms/model"⟩]).map
      WorkQueue.pending = some [] := by decide

example :
    let key : SectionKey := ⟨"model", .formalClaim⟩
    let previous : Publication := { project := some "project", applied := [⟨key, "applied", "old"⟩] }
    let failed : BuildBasis :=
      ⟨"project", .projectModel, ["stg-1"], [(key, "failed")], [], some ⟨"manifest-1", .model "model-manifests" "templates"⟩⟩
    let ignored : FormalSource := ⟨⟨"standalone", .formalClaim⟩, .solution, true, true, "edited"⟩
    (discoverExample "stg-2" "failed" .model previous [⟨failed, .failed "invalid"⟩] [] [ignored]).map
      WorkQueue.pending = some [] ∧
    (discoverExample "stg-2" "failed" .model previous [⟨failed, .unknown "lost"⟩]).map
      WorkQueue.pending = some [] ∧
    (discoverExample "stg-2" "fixed" .model previous [⟨failed, .failed "invalid"⟩]).map
      (fun queue => queue.pending.map Invocation.basis) =
      some [{ failed with generationPins := ["stg-2"], sectionHashes := [(key, "fixed")] }] := by decide

example :
    let scope : RuntimeScope := ⟨"project", "new-runtime", "new-instance"⟩
    let queue : WorkQueue := { scope := scope, processor := .projectModel }
    let boot : BootInput :=
      ⟨scope, "framework", "settings", "manifest-1", "bootstrap", ["atoms"], [],
        ⟨"db", "store"⟩, "open", .existing, []⟩
    let key : SectionKey := ⟨"model", .formalClaim⟩
    let basis : BuildBasis := ⟨"project", .projectModel, ["stg-1"], [(key, "failed")], [],
      some ⟨"manifest-1", .model "model-manifests" "templates"⟩⟩
    let previous : Publication := { project := some "project", applied := [⟨key, "applied", "t0"⟩] }
    let history : FormalAttemptHistory := ⟨scope, boot.database, .projectModel, [⟨basis, .unknown "lost"⟩]⟩
    let discover restored hash := (discoverExample "stg-2" hash .model previous [] [] [] "templates"
      restored).map (·.pending.length)
    discover queue "failed" = none ∧
    ((restoreFormalHistory boot queue (.ok history)).toOption.bind (discover · "failed")) = some 0 ∧
    ((restoreFormalHistory boot queue (.ok history)).toOption.bind (discover · "changed")) = some 1 ∧
    ((restoreFormalHistory boot queue (.ok { history with records := [] })).toOption.bind
      (discover · "failed")) = some 1 ∧
    (restoreFormalHistory boot queue (.error "history unavailable")).toOption.isNone ∧
    (restoreFormalHistory boot queue (.ok { history with database := ⟨"other", "store"⟩ })).toOption.isNone :=
      by decide

example :
    let key : SectionKey := ⟨"model", .formalClaim⟩
    let previous : Publication := { project := some "project", applied := [⟨key, "applied", "old"⟩] }
    let updated := discoverExample "stg-1" "changed" .model previous
    (updated.bind fun queue =>
      (discoverExample "stg-2" "changed" .model previous [] [] [] "templates" queue "physical-prose-edit").map
        (fun result => result.pending.map (·.basis.generationPins))) = some [["stg-1"]] ∧
    (updated.bind fun queue =>
      (discoverExample "stg-3" "applied" .model previous [] [] [] "templates" (dispatchNext queue)).map
        retainedGenerationPins) = some ["stg-1", "stg-3"] := by decide

example :
    let key : SectionKey := ⟨"model", .formalClaim⟩
    let other : SectionKey := ⟨"removed", .identity⟩
    let old : BuildBasis :=
      ⟨"project", .projectModel, ["stg-1"], [(key, "applied")], [], some ⟨"manifest-1", .model "model-manifests" "templates"⟩⟩
    let previous : Publication :=
      ⟨some old, some "output", [⟨key, "applied", "old"⟩, ⟨other, "removed-before", "old"⟩], some "project"⟩
    (discoverExample "stg-2" "applied" .model previous [] [⟨other, .model, "atoms/model"⟩]).map
      (fun queue => queue.pending.map (·.basis.confirmedRemovals)) = some [[other]] ∧
    discoverExample "stg-2" "applied" .model previous [] [⟨other, .model, "outside/model"⟩] =
      none ∧
    (discoverExample "stg-2" "applied" .model previous [] [] [] "new-templates").map
      (fun queue => queue.pending.map (fun invocation => invocation.basis.formalInputs.map (·.work))) =
      some [some (.model "model-manifests" "new-templates")] := by decide

example :
    let scope : RuntimeScope := ⟨"project", "runtime", "instance"⟩
    let queue : WorkQueue := { scope := scope, processor := .projectModel, formalHistoryReady := true }
    let oldBasis : BuildBasis :=
      ⟨"project", .projectModel, ["old-stg"], [(⟨"model", .identity⟩, "hash")], [],
        some ⟨"old-manifest", .model "manifests" "templates"⟩⟩
    let freshBasis : BuildBasis :=
      { oldBasis with
        generationPins := ["fresh-stg"]
        formalInputs := some ⟨"manifest-2", .model "manifests" "templates"⟩ }
    let running : Invocation := ⟨scope, 1, oldBasis, .explicit⟩
    let obsolete : Invocation := ⟨scope, 2, oldBasis, .inputChange⟩
    let fresh : Invocation := ⟨scope, 3, freshBasis, .inputChange⟩
    let pending := { queue with pending := [obsolete, fresh], acceptedInputChanges := [freshBasis, oldBasis] }
    let boot : BootInput :=
      { scope := scope, frameworkVersion := "framework", settings := "settings", manifest := "manifest-2",
        shippedModel := "bootstrap", anechoicRoots := ["atoms"], implementationRoots := [],
        database := ⟨"db", "store"⟩, dbInvocationId := "open" }
    let state : RuntimeState :=
      { stage := .anechoicRunning, config := some boot, anechoicPin := some "later-prose-stg" }
    let input : FormalInput := ⟨scope, "build", boot.manifest, "fresh-stg", ⟨"manifests", "templates", "identities", "declarations"⟩⟩
    let witness : FormalStartWitness := ⟨fresh, freshBasis.processor, boot.database, "attempt"⟩
    let (ready, started) := beginQueuedFormal state input pending witness
    let active : FormalBasis := ⟨{ input with anechoicGeneration := "old-active-stg" },
      "current-model", "current-structure", "current-architecture"⟩
    let readyState := { state with activeBasis := some active, activeManifest := some boot.manifest }
    let structureBasis : BuildBasis := { freshBasis with
      processor := .projectStructure
      formalInputs := some ⟨boot.manifest, .structure "current-model" "identities"⟩ }
    let architectureBasis : BuildBasis := { freshBasis with
      processor := .architecture
      formalInputs := some ⟨boot.manifest, .architecture "current-model" "current-structure" "declarations"⟩ }
    let forBasis := fun (basis : BuildBasis) =>
      { queue with
        processor := basis.processor
        pending := [{ fresh with basis := basis }]
        acceptedInputChanges := [basis] }
    let witnessFor := fun (basis : BuildBasis) =>
      { witness with invocation := { fresh with basis := basis }, owner := basis.processor }
    let superseded := { readyState with
      formalBuild := .architectureNext { input with manifest := "old-manifest" }
        "current-model" "current-structure"
      formalBuildSuperseded := true }
    let formalQueues :=
      [pending, { queue with processor := .projectStructure }, { queue with processor := .architecture }]
    let blockedQueues := { pending with inFlight := some running } :: formalQueues.drop 1
    enqueueInputChange queue oldBasis = queue ∧
    enqueueInputChange queue { oldBasis with formalInputs := none } = queue ∧
    enqueueExplicit queue oldBasis = queue ∧
    ready.pending = [] ∧ ready.inFlight = some fresh ∧ ready.acceptedInputChanges = [freshBasis] ∧
    started.map RuntimeState.formalBuild = some (.modelNext input) ∧
    (beginQueuedFormal state input { pending with inFlight := some running } witness).2 = none ∧
    (beginQueuedFormal state input pending { witness with commit := "" }).2 = none ∧
    retainedGenerationPins (retireObsoleteFormal state { pending with inFlight := some running }) =
      ["old-stg", "fresh-stg"] ∧
    ((beginQueuedFormal readyState input (forBasis structureBasis) (witnessFor structureBasis)).2).map RuntimeState.formalBuild =
      some (.structureNext input "current-model") ∧
    ((beginQueuedFormal readyState input (forBasis architectureBasis) (witnessFor architectureBasis)).2).map RuntimeState.formalBuild =
      some (.architectureNext input "current-model" "current-structure") ∧
    (beginQueuedFormal { readyState with activeBasis := some { active with structurePin := "different" } }
      input (forBasis architectureBasis) (witnessFor architectureBasis)).2 = none ∧
    (reconcileSupersededFormal superseded formalQueues).1.formalBuild = .idle ∧
    ((reconcileSupersededFormal superseded formalQueues).2.head?).map WorkQueue.pending = some [fresh] ∧
    (reconcileSupersededFormal superseded blockedQueues).1 = superseded ∧
    (reconcileSupersededFormal superseded [pending]).1 = superseded := by decide

end Anechoic.Programmatic
