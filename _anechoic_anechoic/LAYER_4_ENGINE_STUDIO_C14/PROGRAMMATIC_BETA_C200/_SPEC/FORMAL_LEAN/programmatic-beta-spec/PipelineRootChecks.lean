import HashChecks

namespace Anechoic.Programmatic

example : (manifest .sourceLoaders).contract = .delegation ∧
    (manifest .sourceLoaders).solution.delegates = [.anechoicLoader, .implementationLoader] ∧
    owner .stageAnechoic = .anechoicLoader ∧ owner .stageImplementation = .implementationLoader ∧
    owner .sharedWatcher = .engineRuntime ∧ owner .ownQueues = .engineRuntime := by decide

example : (manifest .processors).contract = .processorCommit ∧
    (manifest .processors).solution.delegates.length = 5 ∧
    ([.setupSchema, .manageRetention, .publishProjectManifest, .hashFormalSections] : List Work).all
      (permitsWork .processors) = true := by decide

example : (manifest .tools).contract = .delegation ∧
    (manifest .tools).solution.delegates = [.atomLifecycle, .componentLifecycle, .specBindLifecycle] ∧
    (children .tools).all (fun tool =>
      permitsCaller tool .fileRead && permitsCaller tool .fileEdit &&
        (permitsCaller tool .dbRead == (tool == .atomLifecycle)) &&
        !permitsCaller tool .dbWrite &&
        !permitsCaller tool .dbProvision) = true ∧
    triggersIndex .sharedWatcher = true ∧ triggersIndex .toolReply = false := by decide

def architectureKey : SectionKey := ⟨"AN-S-123", .contract⟩

def architectureRow : HashRow := ⟨architectureKey, "h-architecture", "current-t"⟩

def mixedOwner (key : SectionKey) : Option Component :=
  if key == architectureKey then some .architecture else sectionOwner key

def mixedPublication : Publication := { installed with applied := [oldHash, architectureRow] }

def mixedBasis : BuildBasis :=
  { newBasis with sectionHashes := newBasis.sectionHashes ++ [(architectureKey, architectureRow.hash)] }

example : commitBuild mixedOwner mixedPublication mixedBasis (.ok "new") "applied-t" [.apply newHash]
    .committed =
  .committed ⟨some mixedBasis, some "new",
    [{ newHash with updatedAt := "applied-t" }, architectureRow], some "project"⟩ := by decide

example : commitBuild mixedOwner mixedPublication mixedBasis (.ok "new") "applied-t"
    [.apply newHash, .apply { architectureRow with hash := "foreign-change" }] .committed =
  .refused mixedPublication "Build output or formal inputs are invalid" := by decide

example : commitBuild sectionOwner installed { newBasis with processor := .engineRuntime, sectionHashes := [] }
    (.ok "new") "applied-t" [] .committed =
  .refused installed "Only Processors publish build output" := by decide

example : commitBuild sectionOwner installed
    { newBasis with sectionHashes := [(claimKey, "h-claim")] } (.ok "new") "applied-t" [] .committed =
  .refused installed "Formal input has no declared Processor owner" := by decide

example : commitBuild (fun _ => some .tools) installed
    { newBasis with sectionHashes := [(claimKey, "h-claim")] } (.ok "new") "applied-t" [] .committed =
  .refused installed "Formal input has no declared Processor owner" := by decide

def architectureBasis : BuildBasis :=
  { newBasis with processor := .architecture, sectionHashes := [(architectureKey, "h-contract")] }

example : commitBuild mixedOwner
    { basis := none, outputPin := none, applied := [oldHash], project := some "project" }
    architectureBasis (.ok "new") "applied-t" [.apply ⟨architectureKey, "h-contract", "current-t"⟩] .committed =
  .committed ⟨some architectureBasis,
    some "new", [⟨architectureKey, "h-contract", "applied-t"⟩, oldHash], some "project"⟩ := by decide

example : compareHash .ignored (some ⟨claimKey, "previous", "applied-t"⟩) = .unchanged := by decide

example : commitBuild sectionOwner installed { newBasis with sectionHashes := [] }
    (.ok "new") "applied-t" [.remove key1] .committed =
  .refused installed "Build output or formal inputs are invalid" := by decide

example : commitBuild sectionOwner installed
    { newBasis with sectionHashes := [], confirmedRemovals := [key1] } (.ok "new") "applied-t" [] .committed =
  .refused installed "Build output or formal inputs are invalid" := by decide

example : commitBuild sectionOwner installed { newBasis with confirmedRemovals := [key1] }
    (.ok "new") "applied-t" [.apply newHash] .committed =
  .refused installed "Build output or formal inputs are invalid" := by decide

example : commitBuild sectionOwner installed newBasis (.ok "new") "applied-t"
    [.apply newHash, .apply newHash] .committed =
  .refused installed "Build output or formal inputs are invalid" := by decide

example : commitBuild sectionOwner installed oldBasis (.ok "new") "applied-t" [.apply oldHash] .committed =
  .committed ⟨some oldBasis, some "new", [{ oldHash with updatedAt := "applied-t" }], some "project"⟩ := by decide

example : (commitBuild sectionOwner installed { oldBasis with project := "another-project" }
    (.ok "new") "applied-t" [] .committed =
    .refused installed "Build output or formal inputs are invalid") ∧
  (commitBuild sectionOwner installed { oldBasis with processor := .architecture, sectionHashes := [] }
    (.ok "new") "applied-t" [] .committed =
    .refused installed "Build output or formal inputs are invalid") := by decide

example : commitBuild sectionOwner installed { oldBasis with sectionHashes := [] }
    (.ok "new") "applied-t" [.failed "The required input is unreadable"] .committed =
  .refused installed "The required input is unreadable" := by decide

example : prepareProcessorOutput (.ok "candidate") (fun _ => .ok ())
    (fun source => .ok (source ++ "-translated")) = .ok "candidate-translated" := by rfl

example : commitBuild sectionOwner installed newBasis
    (prepareProcessorOutput (.ok "candidate") (fun _ => .error "invalid output")
      (fun _ => .error "translation attempted")) "applied-t" [.apply newHash] .committed =
  .refused installed "invalid output" := by decide

end Anechoic.Programmatic
