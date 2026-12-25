import Runtime
import Processing

namespace Anechoic.Programmatic

inductive InvocationTrigger where
  | inputChange | explicit
  deriving DecidableEq, Repr

structure Invocation where
  scope : RuntimeScope
  id : Nat
  basis : BuildBasis
  trigger : InvocationTrigger
  deriving DecidableEq, Repr

structure WorkQueue where
  scope : RuntimeScope
  processor : Component
  nextId : Nat := 1
  inFlight : Option Invocation := none
  pending : List Invocation := []
  acceptedInputChanges : List BuildBasis := []
  settled : List AttemptRecord := []
  formalHistoryReady : Bool := false
  deriving DecidableEq, Repr

def FormalWork.processor : FormalWork → Component
  | .model .. => .projectModel
  | .structure .. => .projectStructure
  | .architecture .. => .architecture

def FormalWork.pins : FormalWork → List String
  | .model manifests templates => [manifests, templates]
  | .structure modelPin identities => [modelPin, identities]
  | .architecture modelPin structurePin declarations => [modelPin, structurePin, declarations]

structure PreModelTemplateMetadata where
  scope : RuntimeScope
  anechoicGeneration : String
  frameworkVersion : String
  bootstrapModel : String
  /-- Semantic pin for the typed Template set, independent of projection or staging identity. -/
  stagedTemplates : String
  projection : String
  deriving DecidableEq, Repr

/-- This basis uses the installed Model and typed STG Template declarations before a Project Model exists. -/
def admitsTemplateProjection (installed : InstalledFramework) (scope : RuntimeScope) (generation : String)
    (metadata : PreModelTemplateMetadata) : Bool :=
  metadata.scope == scope && metadata.anechoicGeneration == generation &&
    metadata.frameworkVersion == installed.version && metadata.bootstrapModel == installed.bootstrapModel &&
    ([scope.project, scope.runtime, scope.instanceId, generation, metadata.frameworkVersion,
      metadata.bootstrapModel, metadata.stagedTemplates, metadata.projection]).all (fun pin => !pin.isEmpty)

def materializeCurrentSections (installed : InstalledFramework) (scope : RuntimeScope) (generation : String)
    (metadata : PreModelTemplateMetadata) (sqlHash : String → String) (sqlNow : String)
    (sections : Except String (List FormalSource)) : Except String (List HashRow) := do
  if !admitsTemplateProjection installed scope generation metadata || sqlNow.isEmpty then
    throw "Current hashes have an invalid Template projection or SQL timestamp"
  let sources ← sections
  let rows := sources.filterMap (hashSource sqlHash sqlNow)
  let keys := rows.map (·.key)
  if keys.eraseDups.length != keys.length then throw "Current hashes repeat a formal section"
  pure rows

/-- Templates are a semantic input to Model. Model and Structure output
    identities are semantic dependencies for the downstream Processors. -/
def FormalWork.dependencies : FormalWork → List String
  | .model _ templates => [templates]
  | .structure modelPin _ => [modelPin]
  | .architecture modelPin structurePin _ => [modelPin, structurePin]

def queueProcessor (processor : Component) : Bool :=
  [Component.processors, .projectModel, .projectStructure, .architecture,
   .implementationAnalysis, .atomProjection].contains processor

def queueAdmits (queue : WorkQueue) (basis : BuildBasis) : Bool :=
  queue.scope.project == basis.project && queue.processor == basis.processor &&
    queueProcessor queue.processor && !basis.generationPins.isEmpty &&
    basis.generationPins.all (fun pin => !pin.isEmpty) &&
    match basis.formalInputs with
    | some inputs => !inputs.manifest.isEmpty && inputs.work.processor == queue.processor &&
        basis.generationPins.length == 1 && inputs.work.pins.all (fun pin => !pin.isEmpty)
    | none => !([.projectModel, .projectStructure, .architecture].contains queue.processor)

private def enqueue (queue : WorkQueue) (basis : BuildBasis) (trigger : InvocationTrigger) : WorkQueue :=
  let invocation := Invocation.mk queue.scope queue.nextId basis trigger
  { queue with nextId := queue.nextId + 1, pending := queue.pending ++ [invocation] }

/-- The queued payload retains every physical pin. Input-change identity for formal
    work compares the typed required inputs plus the owned section and removal sets. -/
def BuildBasis.sameInput (left right : BuildBasis) : Bool :=
  if left.formalInputs.isSome && right.formalInputs.isSome then
    left.project == right.project && left.processor == right.processor &&
      left.formalInputs.map (·.work.dependencies) == right.formalInputs.map (·.work.dependencies) &&
      left.sectionHashes.all right.sectionHashes.contains &&
      right.sectionHashes.all left.sectionHashes.contains &&
      left.confirmedRemovals.all right.confirmedRemovals.contains &&
      right.confirmedRemovals.all left.confirmedRemovals.contains
  else left == right

def recoverPending (hasDelta : Bool) (basis : BuildBasis) (record : Option AttemptRecord) : Bool :=
  hasDelta && match record with
  | some prior => !prior.basis.sameInput basis || prior.outcome == .pending
  | none => true

def enqueueInputChange (queue : WorkQueue) (basis : BuildBasis) : WorkQueue :=
  if basis.formalInputs.isNone && queueAdmits queue basis && !queue.acceptedInputChanges.contains basis then
    { enqueue queue basis .inputChange with acceptedInputChanges := basis :: queue.acceptedInputChanges }
  else queue

def enqueueExplicit (queue : WorkQueue) (basis : BuildBasis) : WorkQueue :=
  if basis.formalInputs.isNone && queueAdmits queue basis then enqueue queue basis .explicit else queue

def recoverInputChange (queue : WorkQueue) (hasDelta : Bool) (basis : BuildBasis)
    (records : List AttemptRecord) : WorkQueue :=
  if recoverPending hasDelta basis (records.find? fun record => record.basis == basis) then
    enqueueInputChange queue basis
  else queue

/-- The typed projection confirms removal from a valid revision at this covered path.
    A missing Current row cannot supply this observation. -/
structure FormalRemoval where
  key : SectionKey
  retainedKind : ManifestKind
  revisionPath : String
  deriving DecidableEq, Repr

/-- The Runtime supplies the admitted staging receipt. Its typed projection returns
    staged sources and any removals confirmed by valid revisions in that receipt. -/
def discoverFormalWork (installed : InstalledFramework) (staging : StagingReceipt)
    (metadata : PreModelTemplateMetadata) (inputs : FormalQueuedInputs) (queue : WorkQueue)
    (trigger : InvocationTrigger) (sqlHash : String → String) (sqlNow : String)
    (sources : Except String (List FormalSource)) (removals : List FormalRemoval)
    (previous : Publication) (records : List AttemptRecord := []) : Except String WorkQueue := do
  let work := inputs.work
  if trigger == .inputChange && !queue.formalHistoryReady then
    throw "Processor attempt history is unavailable"
  if staging.loader != .anechoic || staging.scope != queue.scope ||
      !previous.project.all (· == queue.scope.project) ||
      (previous.project.isNone && !previous.applied.isEmpty) ||
      !previous.basis.all (fun basis => basis.project == queue.scope.project &&
        basis.processor == work.processor) ||
      !(match work with | .model _ templates => templates == metadata.stagedTemplates | _ => true) then
    throw "Formal discovery input is outside the admitted scope"
  let sources ← sources
  let owned := sources.filter fun source =>
    defaultSectionOwner source.kind source.key.part == some work.processor
  let current ← materializeCurrentSections installed queue.scope staging.generation metadata sqlHash sqlNow
    (.ok owned)
  let applied := previous.applied
  let outstanding := (queue.pending.getLast?.orElse fun () => queue.inFlight).map Invocation.basis
  let covered := removals.filter fun removal =>
    defaultSectionOwner removal.retainedKind removal.key.part == some work.processor &&
      (applied.any (fun row => row.key == removal.key) ||
        outstanding.any (fun basis => basis.sectionHashes.any (fun row => row.1 == removal.key))) &&
      !sources.any (fun source => source.key == removal.key)
  let removalKeys := covered.map (·.key)
  let priorKeys := applied.map (·.key)
  if covered.any (fun removal => removal.revisionPath.isEmpty ||
      !withinRoots staging.coveredPaths removal.revisionPath) ||
      removalKeys.eraseDups.length != removalKeys.length ||
      priorKeys.eraseDups.length != priorKeys.length then
    throw "Formal discovery has invalid removal or Last applied evidence"
  let basis : BuildBasis :=
    ⟨queue.scope.project, work.processor, [staging.generation],
      current.map (fun row => (row.key, row.hash)), removalKeys, some inputs⟩
  if !queueAdmits queue basis || current.any (fun row => row.key.atomId.isEmpty || row.hash.isEmpty) ||
      removalKeys.any (fun key => key.atomId.isEmpty) then throw "Formal discovery has an invalid basis"
  if trigger == .explicit then return enqueue queue basis trigger
  if let some waiting := queue.pending.find? (·.trigger == .inputChange) then
    if waiting.basis.sameInput basis then
      let pending := queue.pending.map fun invocation =>
        if invocation.id == waiting.id then { invocation with basis := basis } else invocation
      let accepted := queue.acceptedInputChanges.map fun prior =>
        if prior == waiting.basis then basis else prior
      return { queue with pending := pending, acceptedInputChanges := accepted }
  let priorWork := (previous.basis.bind BuildBasis.formalInputs).map (·.work)
  let hasDelta := !removalKeys.isEmpty || priorWork.any (fun prior => prior.dependencies != work.dependencies) ||
    current.any (fun row => !applied.any (fun old => old.key == row.key && old.hash == row.hash))
  let changedFrom := fun (prior : BuildBasis) =>
    prior.formalInputs.map (·.work.dependencies) != some work.dependencies ||
      basis.sectionHashes.any (fun input => !prior.sectionHashes.contains input) ||
      removalKeys.any (fun key => !prior.confirmedRemovals.contains key)
  let latest := outstanding.orElse fun () =>
    ((queue.settled ++ records).find? fun record =>
      record.basis.project == basis.project && record.basis.processor == basis.processor &&
        record.basis.formalInputs.isSome && record.outcome != .pending).map AttemptRecord.basis
  if (hasDelta || outstanding.any changedFrom) && latest.all changedFrom then
    let pending := queue.pending.filter (·.trigger != .inputChange)
    return { enqueue { queue with pending := pending } basis .inputChange with
      acceptedInputChanges := basis :: queue.acceptedInputChanges }
  return queue

def dispatchNext (queue : WorkQueue) : WorkQueue :=
  match queue.inFlight, queue.pending with
  | none, next :: tail => { queue with inFlight := some next, pending := tail }
  | _, _ => queue

def dispatchInvocation (queue : WorkQueue) (invocation : Invocation) : Option WorkQueue :=
  if queue.inFlight.isNone && queue.pending.head? == some invocation then some (dispatchNext queue)
  else none

def settleInvocation (queue : WorkQueue) (invocation : Invocation) (outcome : Attempt) :
    Option WorkQueue :=
  let terminal := match outcome with
    | .committed => true
    | .failed error | .unknown error => !error.isEmpty
    | .pending => false
  if queue.inFlight == some invocation && terminal then
    some { queue with inFlight := none, settled := ⟨invocation.basis, outcome⟩ :: queue.settled }
  else none

def retainedGenerationPins (queue : WorkQueue) : List String :=
  ((queue.inFlight.toList ++ queue.pending).flatMap (fun invocation => invocation.basis.generationPins)).eraseDups

def protectedStagingPins (runtime : RuntimeState) (queues : List WorkQueue) : List String :=
  let startup := if runtime.apiReady then [] else runtime.foregroundPin.toList
  let current := runtime.anechoicPin.toList ++ runtime.implementationPin.toList
  let projection := runtime.publishedAtomStage.toList ++
    (runtime.atomProjectionJob.map (·.anechoicGeneration)).toList
  let build := (runtime.formalBuild.input.map FormalInput.anechoicGeneration).toList
  let active := (runtime.activeBasis.map (fun basis => basis.input.anechoicGeneration)).toList
  let initialCapture := if runtime.implementationPin.isSome then [] else
    (runtime.implementation.map (fun start => start.basis.input.anechoicGeneration)).toList
  let pending := (queues.filter fun queue =>
    (runtime.config.map BootInput.scope) == some queue.scope).flatMap fun queue =>
      retainedGenerationPins queue ++ queue.settled.flatMap (fun attempt =>
        match attempt.outcome with
        | .unknown _ => attempt.basis.generationPins
        | _ => [])
  (startup ++ current ++ projection ++ build ++ active ++ initialCapture ++ pending).eraseDups

/-- Check the current pins when settling cleanup. Runtime and Processors synchronize
    staging removal with changes to these pins. -/
def permitsStagingCleanup (runtime : RuntimeState) (queues : List WorkQueue)
    (retained removed : List String) : Bool :=
  let pinned := protectedStagingPins runtime queues
  runtime.config.isSome && pinned.all retained.contains && removed.all (fun pin => !pinned.contains pin)

end Anechoic.Programmatic
