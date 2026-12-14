import FormalProcessorReceipts

namespace Anechoic.Programmatic

def stageInput : FormalInput := ⟨⟨"project", "runtime", "instance"⟩, "formal-build-1", "manifest-1", "stg-1",
    ⟨"manifests", "templates", "identities", "declarations"⟩⟩

def stageJob (id : Nat) (work : FormalWork) (sections : List (SectionKey × String) := []) : FormalProcessorJob :=
  ⟨stageInput, ⟨stageInput.scope, id, ⟨"project", work.processor, ["stg-1"], sections, [], some ⟨stageInput.manifest, work⟩⟩, .inputChange⟩, work⟩

def stageQueue (job : FormalProcessorJob) : WorkQueue :=
  { scope := job.input.scope, processor := job.work.processor, inFlight := some job.invocation }

def modelKey : SectionKey := ⟨"AN-S-model", .formalClaim⟩

def stageModelJob : FormalProcessorJob := stageJob 1 (.model "manifests" "templates") [(modelKey, "model-hash")]

def stageStructureJob : FormalProcessorJob := stageJob 2 (.structure "model-bundle" "identities")

def stageArchitectureJob : FormalProcessorJob := stageJob 3 (.architecture "model-bundle" "structure-bundle" "declarations")

def sourceKindForModel (key : SectionKey) : Option ManifestKind :=
  if key == modelKey then some .model else none

def sourceOwnerForModel (key : SectionKey) : Option Component :=
  if key == modelKey then some .projectModel else none

def stageModelOutput : PreparedFormalOutput :=
  ⟨"model-bundle", .model "compiled-model" "resolved-templates"⟩

def stageCommit (job : FormalProcessorJob) (output : PreparedFormalOutput)
    (updates : List SectionDelta := []) : FormalProcessorSettlement :=
  ⟨job, some output, some "sql-txn", "sql-now", updates, .committed⟩

def committedStage (expected : FormalBuild) (job : FormalProcessorJob) (output : PreparedFormalOutput)
    (updates : List SectionDelta := []) : Option FormalProcessorCommit :=
  match settleFormalProcessor expected (stageQueue job) job sourceKindForModel sourceOwnerForModel {}
      (.ok output) (stageCommit job output updates) with
  | .committed result => some result
  | _ => none

def modelCommit : Option FormalProcessorCommit :=
  committedStage (.modelNext stageInput) stageModelJob stageModelOutput
    [.apply ⟨modelKey, "model-hash", "current-now"⟩]

example : modelCommit.map (fun commit => (commit.receipt.invocationId, commit.invocationId,
    commit.publication.applied, commit.tables)) =
  some ("formal-build-1", 1, [⟨modelKey, "model-hash", "sql-now"⟩],
    .model "compiled-model" "resolved-templates") := by decide

def stagePipeline : Option RuntimeState := do
  let installed : InstalledFramework := ⟨"framework", "bootstrap", "schema", []⟩
  let admitted : BootInput :=
    { scope := stageInput.scope, frameworkVersion := installed.version, settings := "settings",
      manifest := stageInput.manifest, shippedModel := installed.bootstrapModel, anechoicRoots := ["src"],
      implementationRoots := [], database := ⟨"db", "storage"⟩, dbInvocationId := "open" }
  let model ← modelCommit
  let prior : FormalBasis := ⟨stageInput, "old-model", "old-structure", "old-architecture"⟩
  let state ← step installed admitted
    { formalBuild := .modelNext stageInput, activeBasis := some prior } (.commitModel model.receipt)
  let structureCommit ← committedStage state.formalBuild stageStructureJob
    ⟨"structure-bundle", .structure "project" "components" "endpoints"⟩
  let state ← step installed admitted state (.commitStructure structureCommit.receipt)
  let architecture ← committedStage state.formalBuild stageArchitectureJob
    ⟨"architecture-bundle", .architecture "formal-spec"⟩
  step installed admitted state (.commitArchitecture architecture.receipt)

example : stagePipeline.map (fun state => (state.formalBuild, state.activeBasis)) =
    some (.staged ⟨stageInput, "model-bundle", "structure-bundle", "architecture-bundle"⟩,
      some ⟨stageInput, "old-model", "old-structure", "old-architecture"⟩) := by decide

example : fitsFormalDispatch (.structureNext stageInput "other-model")
    (stageQueue stageStructureJob) stageStructureJob = false := by decide

example : fitsFormalDispatch (.structureNext stageInput "model-bundle")
    (stageQueue stageModelJob) stageStructureJob = false := by decide

example : fitsFormalDispatch (.modelNext { stageInput with invocationId := "other-build" })
    (stageQueue stageModelJob) stageModelJob = false := by decide

example : (fitsFormalDispatch (.modelNext stageInput)
      { stageQueue stageModelJob with scope := ⟨"project", "foreign-runtime", "instance"⟩ }
      stageModelJob = false) ∧
    (fitsFormalDispatch (.modelNext stageInput) (stageQueue stageModelJob)
      { stageModelJob with work := .model "manifests" "forged-templates" } = false) ∧
    (fitsFormalDispatch (.structureNext stageInput "model-bundle") (stageQueue stageStructureJob)
      { stageStructureJob with work := .structure "model-bundle" "forged-identities" } = false) ∧
    (fitsFormalDispatch (.architectureNext stageInput "model-bundle" "structure-bundle")
      (stageQueue stageArchitectureJob)
      { stageArchitectureJob with work := .architecture "model-bundle" "structure-bundle" "other" } = false) :=
  by decide

example : (formalSectionError (stageJob 3 (.structure "model-bundle" "identities")
      [(⟨"AN-S-component", .contract⟩, "contract-hash")]) (fun _ => some .component)
      (fun _ => some .projectStructure) = some "Formal section is outside the declared Processor scope") ∧
    (formalSectionError stageModelJob sourceKindForModel (fun _ => none) =
      some "Formal input has no declared Processor owner") := by decide

example : (stageArchitectureJob.work.selectsSection .endpoint .contract = true) ∧
    (stageArchitectureJob.work.selectsSection .endpoint .identity = false) ∧
    (stageStructureJob.work.selectsSection .endpoint .identity = true) ∧
    (stageStructureJob.work.selectsSection .project .identity = true) ∧
    (stageArchitectureJob.work.selectsSection .solution .solution = true) ∧
    (stageArchitectureJob.work.selectsSection .component .solution = false) ∧
    (stageArchitectureJob.work.selectsSection .otherAtom .boundaries = false) ∧
    (stageStructureJob.work.selectsSection .seed .identity = false) ∧
    (stageStructureJob.work.selectsSection .component .contract = false) := by decide

example : committedStage (.modelNext stageInput) stageModelJob
    ⟨"model-bundle", .model "compiled-model" ""⟩ [.apply ⟨modelKey, "model-hash", "current-now"⟩] =
  none := by decide

example : settleFormalProcessor (.modelNext stageInput) (stageQueue stageModelJob) stageModelJob
    sourceKindForModel sourceOwnerForModel {} (.error "unreadable Model source")
    (stageCommit stageModelJob stageModelOutput) = .refused {} "unreadable Model source" := by decide

example : settleFormalProcessor (.modelNext stageInput) (stageQueue stageModelJob) stageModelJob
    sourceKindForModel sourceOwnerForModel {} (.ok stageModelOutput)
    { stageCommit stageModelJob stageModelOutput with outcome := .unknown "connection lost" } =
  .unknown "connection lost" := by decide

end Anechoic.Programmatic
