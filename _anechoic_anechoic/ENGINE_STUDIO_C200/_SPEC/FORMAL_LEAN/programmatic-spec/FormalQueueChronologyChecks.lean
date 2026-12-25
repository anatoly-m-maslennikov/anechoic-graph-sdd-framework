import FormalProcessorReceipts

namespace Anechoic.Programmatic

private def projectScope : RuntimeScope := ⟨"project", "runtime", "instance"⟩
private def modelKey : SectionKey := ⟨"model", .formalClaim⟩
private def inputs : FormalQueuedInputs := ⟨"manifest", .model "model-set" "templates"⟩
private def basis (value : String) : BuildBasis :=
  ⟨"project", .projectModel, ["stg-1"], [(modelKey, value)], [], some inputs⟩
private def queue : WorkQueue := { scope := projectScope, processor := .projectModel, formalHistoryReady := true }
private def discover (state : WorkQueue) (old : Publication) (sources : List FormalSource)
    (removal : List FormalRemoval := []) (generation : String := "stg-2") : Option WorkQueue :=
  let installed : InstalledFramework := ⟨"framework", "bootstrap", "schema", []⟩
  let staging : StagingReceipt :=
    ⟨projectScope, .anechoic, "watcher", generation, none, ["atoms"], [], [], .continuous, none, none, none⟩
  let metadata : PreModelTemplateMetadata :=
    ⟨projectScope, generation, "framework", "bootstrap", "templates", "projection"⟩
  (discoverFormalWork installed staging metadata inputs state .inputChange id "now" (.ok sources) removal old).toOption

example :
    let adding := { queue with inFlight := some ⟨projectScope, 1, basis "A", .inputChange⟩, nextId := 2 }
    (discover adding {} [] [⟨modelKey, .model, "atoms/model"⟩]).map
      (fun current => current.pending.map (·.basis.confirmedRemovals)) = some [[modelKey]] ∧
    (discover adding {} [] []).map WorkQueue.pending = some [] := by decide

example :
    let settled := { queue with
      acceptedInputChanges := [basis "A"]
      settled := [⟨basis "B", .committed⟩, ⟨basis "A", .committed⟩]
      nextId := 3 }
    let published : Publication :=
      ⟨some (basis "B"), some "tables", [⟨modelKey, "B", "older"⟩], some "project"⟩
    let restored : FormalSource := ⟨modelKey, .model, true, true, "A"⟩
    (discover settled published [restored]).map (fun result => result.pending.map (·.basis.sectionHashes)) =
      some [[(modelKey, "A")]] := by decide

example :
    let scope : RuntimeScope := ⟨"project", "runtime", "instance"⟩
    let installed : InstalledFramework := ⟨"framework", "bootstrap", "schema", []⟩
    let metadata : PreModelTemplateMetadata := ⟨scope, "stg", "framework", "bootstrap", "templates", "projection"⟩
    let key : SectionKey := ⟨"AN-S-1", .formalClaim⟩
    materializeCurrentSections installed scope "stg" metadata id "current-now"
      (.ok [⟨key, .component, true, true, "ignored"⟩,
        ⟨key, .endpoint, true, true, "also ignored"⟩,
        ⟨key, .model, true, true, "model claim"⟩]) =
      .ok [⟨key, "model claim", "current-now"⟩] ∧
    admitsTemplateProjection installed scope "stg" { metadata with anechoicGeneration := "other-stg" } =
      false := ⟨rfl, rfl⟩

example :
    let original := ⟨projectScope, 1, basis "A", .inputChange⟩
    let running := { queue with inFlight := some original, nextId := 2 }
    let event := fun hash => FormalSource.mk modelKey .model true true hash
    let newer := do
      let second ← discover running {} [event "B"]
      let third ← discover second {} [event "C"] [] "stg-3"
      discover third {} [event "C"] [] "stg-4"
    let boot : BootInput :=
      ⟨projectScope, "framework", "settings", inputs.manifest, "bootstrap", ["atoms"], [],
        ⟨"db", "store"⟩, "open", .existing, []⟩
    let state : RuntimeState :=
      { stage := .anechoicRunning, config := some boot, publishedAtomStage := some "stg-4" }
    let input : FormalInput :=
      ⟨projectScope, "follow-up", boot.manifest, "stg-4", ⟨"model-set", "templates", "identities", "declarations"⟩⟩
    let dispatched := do
      let queued ← newer
      let idle ← settleInvocation queued original .committed
      let next ← idle.pending.head?
      let witness : FormalStartWitness := ⟨next, .projectModel, boot.database, "started"⟩
      let (after_start, runtime) := beginQueuedFormal state input idle witness
      return (queued.inFlight == some original && queued.pending.length == 1 &&
        next.basis.sectionHashes == [(modelKey, "C")] && next.basis.generationPins == ["stg-4"] &&
        after_start.inFlight == some next && after_start.pending.isEmpty &&
        runtime.any (·.formalBuild == .modelNext input))
    dispatched = some true := by decide

end Anechoic.Programmatic
