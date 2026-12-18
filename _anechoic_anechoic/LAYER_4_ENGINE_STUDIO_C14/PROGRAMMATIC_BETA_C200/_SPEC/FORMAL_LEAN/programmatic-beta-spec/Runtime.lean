import RuntimeReceipts

namespace Anechoic.Programmatic

inductive FormalBuild where
  | idle | modelNext (input : FormalInput)
  | structureNext (input : FormalInput) (model : String)
  | architectureNext (input : FormalInput) (model structurePin : String)
  | staged (basis : FormalBasis)
  deriving DecidableEq, Repr

def FormalBuild.input : FormalBuild → Option FormalInput
  | .idle => none
  | .modelNext input | .structureNext input _ | .architectureNext input _ _ => some input
  | .staged basis => some basis.input

inductive BootStage where
  | stopped | modelLoaded | databaseOpen | schemaReady | anechoicRunning | terminated
  deriving DecidableEq, Repr

structure CommittedStructureBasis where
  structure_pin : String
  model_pin : String
  identity_pin : String
  deriving DecidableEq, Repr

structure RuntimeState where
  stage : BootStage := .stopped
  stoppedScope : Option RuntimeScope := none
  config : Option BootInput := none
  bootstrapManifest : Option String := none
  databaseOpening : Option DatabaseOpening := none
  databaseProvision : Option DatabaseProvisionCommit := none
  watcher : Option WatcherAdmission := none
  anechoicPin : Option String := none
  startupModel : Option String := none
  startupStructure : Option CommittedStructureBasis := none
  publishedModel : Option String := none
  atomProjectionJob : Option Endpoint.AtomProjectionRequest := none
  publishedAtoms : Option String := none
  publishedAtomStage : Option String := none
  implementationPin : Option String := none
  implementationCursor : Option String := none
  implementationSchemaBasis : Option FormalBasis := none
  foregroundPin : Option String := none
  archivePin : Option String := none
  foreground : Option ForegroundReceipt := none
  formalBuild : FormalBuild := .idle
  formalBuildSuperseded : Bool := false
  formalJobs : List String := []
  activeBasis : Option FormalBasis := none
  activeManifest : Option String := none
  manifestPublication : Option ManifestCommit := none
  implementation : Option ImplementationStart := none
  deriving DecidableEq, Repr

def RuntimeState.matchesForeground (state : RuntimeState) (receipt : ForegroundReceipt) : Bool :=
  state.stage == .anechoicRunning && state.config.any (fun boot =>
    receipt.scope == boot.scope && receipt.publisher == .atomProjection &&
      receipt.frameworkVersion == boot.frameworkVersion && receipt.model == state.startupModel.getD boot.shippedModel &&
      state.bootstrapManifest == some receipt.manifest &&
      state.foregroundPin == some receipt.anechoicGeneration && !receipt.publication.isEmpty)

def RuntimeState.apiReady (state : RuntimeState) : Bool :=
  state.foreground.any state.matchesForeground

def RuntimeState.foregroundReadyFor (state : RuntimeState) (scope : RuntimeScope) : Bool :=
  state.apiReady && state.config.any (·.scope == scope)

def RuntimeState.archiveComplete (state : RuntimeState) : Bool := state.archivePin.isSome

def RuntimeState.implementationRunning (state : RuntimeState) : Bool := state.implementation.isSome

def RuntimeState.activeModel (state : RuntimeState) : Option String :=
  match state.activeBasis with
  | some basis => some basis.model
  | none => state.startupModel.orElse fun _ => state.config.map BootInput.shippedModel

/-- Atom projection follows C213's committed Model even if a later formal builder fails. -/
def RuntimeState.projectionModel (state : RuntimeState) : Option String :=
  state.publishedModel.orElse fun _ => state.activeModel

/-- Runtime uses this after the admitted leaf settles or queue reconciliation proves no leaf is in flight. -/
def RuntimeState.releaseSupersededFormal (state : RuntimeState) : RuntimeState :=
  if state.formalBuildSuperseded then
    { state with formalBuild := .idle, formalBuildSuperseded := false }
  else state

private def advanceFormal (state : RuntimeState) (next : FormalBuild) : RuntimeState :=
  if state.formalBuildSuperseded then state.releaseSupersededFormal
  else { state with formalBuild := next }

inductive RuntimeEvent where
  | loadBootstrap (boot : BootInput)
  | provisionDb (grant : DatabaseGrant) (receipt : DatabaseProvisionCommit)
  | openDb (grant : DatabaseGrant) (receipt : DatabaseOpening)
  | installSchema (receipt : SchemaCommit)
  | startAnechoic (watcherId : String)
  | commitStaging (receipt : StagingReceipt)
  | commitForeground (receipt : ForegroundReceipt)
  /-- The initial or explicitly admitted request. Automatic work uses the queue admission. -/
  | beginFormal (input : FormalInput)
  | commitModel (receipt : FormalReceipt)
  | commitStructure (receipt : FormalReceipt)
  | commitArchitecture (receipt : FormalReceipt)
  | activateFormal (basis : FormalBasis) (observed : FormalActivationInputs)
  | discardStaleFormal (basis : FormalBasis) (observed : FormalActivationInputs)
  | rejectFormal (input : FormalInput) (error : String)
  | startImplementation (receipt : ImplementationStart)
  | activateManifest (receipt : ManifestCommit)
  | stopProject (scope : RuntimeScope)
  deriving DecidableEq, Repr

def validEnvelope (envelope : ResourceEnvelope) : Bool :=
  !envelope.scope.isEmpty && !envelope.members.isEmpty &&
    envelope.members.eraseDups.length == envelope.members.length &&
    envelope.ramBytes > 0 && envelope.diskBytes > 0 && envelope.cpuMilliCores > 0

def validBoot (installed : InstalledFramework) (boot : BootInput) : Bool :=
  let scopes := boot.resourceEnvelopes.map ResourceEnvelope.scope
  let members := boot.resourceEnvelopes.flatMap ResourceEnvelope.members
  boot.frameworkVersion == installed.version && boot.shippedModel == installed.bootstrapModel &&
    ([boot.scope.project, boot.scope.runtime, boot.scope.instanceId, boot.frameworkVersion,
      boot.settings, boot.manifest, boot.shippedModel, boot.database.name, boot.database.storageId,
      boot.dbInvocationId, installed.schemaVersion] ++ boot.anechoicRoots ++
      boot.implementationRoots).all (fun value => !value.isEmpty) && !boot.anechoicRoots.isEmpty &&
    boot.resourceEnvelopes.all validEnvelope && scopes.eraseDups.length == scopes.length &&
    members.eraseDups.length == members.length

/-- Adapter-issued paths and roots use the same canonical representation. -/
def withinRoots (roots : List String) (path : String) : Bool :=
  roots.any fun root =>
    let rootPrefix := if root == "/" then root else root ++ "/"
    path == root || rootPrefix.toList.isPrefixOf path.toList

def validStaging (watcher : WatcherAdmission) (receipt : StagingReceipt) : Bool :=
  let roots := watcher.roots receipt.loader
  receipt.scope == watcher.scope && receipt.watcher == watcher.id &&
    !receipt.generation.isEmpty && receipt.previousGeneration != some receipt.generation &&
    (receipt.coveredPaths ++ receipt.effects.flatMap ChangeEffect.paths).all (withinRoots roots)

def attachWatcher (state : RuntimeState) (scope : RuntimeScope) (loader : Loader)
    (roots : List String) : Option String := do
  let watcher ← state.watcher
  if scope == watcher.scope && roots.all (watcher.roots loader).contains then some watcher.id
  else none

def commitStaging (state : RuntimeState) (receipt : StagingReceipt) : Option RuntimeState := do
  let watcher ← state.watcher
  if !validStaging watcher receipt then none
  else
    match receipt.loader with
    | .anechoic =>
      if state.stage != .anechoicRunning || receipt.previousGeneration != state.anechoicPin ||
          receipt.schemaBasis.isSome then none
      else
        match receipt.phase with
        | .foreground =>
          if state.foregroundPin.isSome then none
          else some { state with anechoicPin := some receipt.generation, foregroundPin := some receipt.generation }
        | .archiveComplete =>
          if state.archivePin.isSome then none
          else some { state with anechoicPin := some receipt.generation, archivePin := some receipt.generation }
        | .continuous => some { state with anechoicPin := some receipt.generation }
    | .implementation =>
      let start ← state.implementation
      let coveredThrough ← receipt.coveredThrough
      let expectedCursor := state.implementationCursor.getD start.coverageCursor
      let continuesSchema := state.implementationPin.isSome && state.implementationSchemaBasis == receipt.schemaBasis
      if receipt.previousGeneration == state.implementationPin &&
          receipt.schemaBasis == state.activeBasis && receipt.phase == .continuous &&
          receipt.coveredSince == some expectedCursor && !coveredThrough.isEmpty &&
          (continuesSchema || watcher.implementationRoots.all receipt.coveredPaths.contains) then
        some { state with
          implementationPin := some receipt.generation
          implementationCursor := some coveredThrough
          implementationSchemaBasis := receipt.schemaBasis }
      else none

def commitForeground (state : RuntimeState) (receipt : ForegroundReceipt) : Option RuntimeState :=
  if state.foreground.isNone && state.matchesForeground receipt then
    some { state with
      foreground := some receipt
      publishedAtoms := some receipt.publication
      publishedAtomStage := some receipt.anechoicGeneration }
  else none

/-- Builders start on the committed Atom publication. Queue admission may choose a compatible starting stage. -/
def beginFormal (state : RuntimeState) (input : FormalInput)
    (admittedQueuedGeneration : Option String := none) (start : Option FormalBuild := none) :
    Option RuntimeState := do
  let boot ← state.config
  let build := start.getD (.modelNext input)
  let active := state.activeBasis.filter (fun basis => basis.input.scope == input.scope &&
    state.activeManifest == some input.manifest &&
    basis.input.hashes.modelManifests == input.hashes.modelManifests &&
    basis.input.hashes.templates == input.hashes.templates)
  let compatible := match build with
    | .modelNext _ => true
    | .structureNext _ model => admittedQueuedGeneration.isSome &&
      (active.any (·.model == model) || (state.activeBasis.isNone && state.projectionModel == some model))
    | .architectureNext _ model structurePin => admittedQueuedGeneration.isSome &&
        (active.any (fun basis => basis.model == model && basis.structurePin == structurePin &&
          basis.input.hashes.componentIdentities == input.hashes.componentIdentities) ||
        (state.activeBasis.isNone && state.projectionModel == some model &&
          state.startupStructure.any (fun prior =>
            prior.structure_pin == structurePin && prior.model_pin == model &&
            prior.identity_pin == input.hashes.componentIdentities)))
    | .idle | .staged _ => false
  if state.stage == .anechoicRunning && state.formalBuild == .idle &&
      state.atomProjectionJob.isNone && input.scope == boot.scope &&
      input.manifest == boot.manifest && state.publishedAtomStage == some input.anechoicGeneration &&
      admittedQueuedGeneration.all (· == input.anechoicGeneration) &&
      !input.anechoicGeneration.isEmpty && input.hashes.valid &&
      !input.invocationId.isEmpty && !state.formalJobs.contains input.invocationId &&
      build.input == some input && compatible then
    some { state with
      formalBuild := build
      formalBuildSuperseded := false
      formalJobs := input.invocationId :: state.formalJobs }
  else none

def activateManifest (state : RuntimeState) (receipt : ManifestCommit) : Option RuntimeState := do
  let boot ← state.config
  if state.stage == .anechoicRunning && receipt.scope == boot.scope &&
      receipt.publisher == .processors && receipt.previousManifest == boot.manifest &&
      !receipt.manifest.isEmpty && receipt.manifest != boot.manifest && !receipt.tablesCommit.isEmpty &&
      state.anechoicPin == some receipt.anechoicGeneration then
    some { state with
      config := some { boot with manifest := receipt.manifest }
      manifestPublication := some receipt
      formalBuildSuperseded := match state.formalBuild with
        | .idle | .staged _ => false
        | _ => true }
  else none

/-- Admission selects the expected boot package and canonical source roots. -/
def step (installed : InstalledFramework) (admitted : BootInput) (state : RuntimeState) (event : RuntimeEvent) :
    Option RuntimeState :=
  match event with
  | .loadBootstrap boot =>
    if state.stage == .stopped && boot == admitted && validBoot installed boot then
      some { state with stage := .modelLoaded, config := some boot, bootstrapManifest := some boot.manifest }
    else none
  | .provisionDb grant receipt => do
    let boot ← state.config
    let expected ← boot.provisioningCall
    if state.stage == .modelLoaded && state.databaseProvision.isNone &&
        receipt.invocation == expected && receipt.database == expected.database &&
        admitsDatabase grant expected then
      some { state with databaseProvision := some receipt }
    else none
  | .openDb grant receipt => do
    let boot ← state.config
    let expected := boot.openingCall
    let provisionSettled := boot.startupDatabase == .existing || state.databaseProvision.isSome
    if state.stage == .modelLoaded && provisionSettled &&
        admitsDatabase grant expected && verifiesOpening expected receipt then
      some { state with stage := .databaseOpen, databaseOpening := some receipt }
    else none
  | .installSchema receipt => do
    let boot ← state.config
    let opened ← state.databaseOpening
    if state.stage == .databaseOpen && verifiesSchemaCommit installed boot opened receipt then
      some { state with stage := .schemaReady }
    else none
  | .startAnechoic watcherId => do
    let boot ← state.config
    if state.stage == .schemaReady && !watcherId.isEmpty then
      some { state with
        stage := .anechoicRunning
        watcher := some ⟨boot.scope, watcherId, boot.anechoicRoots, boot.implementationRoots⟩ }
    else none
  | .commitStaging receipt => commitStaging state receipt
  | .commitForeground receipt => commitForeground state receipt
  | .beginFormal input => beginFormal state input
  | .commitModel receipt =>
    match state.formalBuild with
    | .modelNext input =>
      if receipt.matches input .projectModel none none then
        some (advanceFormal { state with publishedModel := some receipt.output } (.structureNext input receipt.output))
      else none
    | _ => none
  | .commitStructure receipt =>
    match state.formalBuild with
    | .structureNext input model =>
      if receipt.matches input .projectStructure (some model) none then
        some (advanceFormal state (.architectureNext input model receipt.output))
      else none
    | _ => none
  | .commitArchitecture receipt =>
    match state.formalBuild with
    | .architectureNext input model structurePin =>
      if receipt.matches input .architecture (some model) (some structurePin) then
        some (advanceFormal state (.staged ⟨input, model, structurePin, receipt.output⟩))
      else none
    | _ => none
  | .activateFormal expected observed | .discardStaleFormal expected observed => do
    let boot ← state.config
    let .staged basis := state.formalBuild | none
    if expected != basis || state.formalBuildSuperseded || !state.apiReady ||
        observed.scope != boot.scope || observed.scope != basis.input.scope ||
        observed.manifest != boot.manifest || state.atomProjectionJob.isSome ||
        state.publishedAtomStage != some observed.generation ||
        !observed.hashes.valid then none
    else match event with
      | .activateFormal .. =>
        if observed.hashes == basis.input.hashes then
          some { state with
            activeBasis := some basis
            activeManifest := some observed.manifest
            formalBuild := .idle }
        else none
      | _ =>
        if observed.hashes != basis.input.hashes then some { state with formalBuild := .idle }
        else none
  | .rejectFormal input error =>
    if state.formalBuild.input == some input && !error.isEmpty then
      some { state with formalBuild := .idle, formalBuildSuperseded := false }
    else none
  | .startImplementation receipt => do
    let watcher ← state.watcher
    if receipt.scope == watcher.scope && receipt.watcher == watcher.id &&
        state.activeBasis == some receipt.basis && !state.implementationRunning &&
        state.config.map BootInput.manifest == state.activeManifest && state.activeManifest.isSome &&
        !receipt.coverageCursor.isEmpty then
      some { state with implementation := some receipt }
    else none
  | .activateManifest receipt => activateManifest state receipt
  | .stopProject scope =>
    if state.config.map BootInput.scope == some scope then some { stage := .terminated, stoppedScope := some scope }
    else none

def run (installed : InstalledFramework) (admitted : BootInput) (state : RuntimeState)
    (events : List RuntimeEvent) : Option RuntimeState :=
  events.foldlM (step installed admitted) state

end Anechoic.Programmatic
