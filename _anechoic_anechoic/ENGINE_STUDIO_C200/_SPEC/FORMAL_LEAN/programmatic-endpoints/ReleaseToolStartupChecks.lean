import ReleaseToolStartup
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint.ReleaseToolStartup

private def inputs : Option ProjectToolInput := do
  let boot ← servingProject.config
  let publication ← servingProject.foreground
  pure ⟨⟨"/a", boot, "_anechoic_a", "a", "/private/a.duckdb"⟩, "/a/_anechoic_a", publication⟩

private def structureFor (input : ProjectToolInput) : StructureSettlement :=
  ⟨.projectStructure, input.foreground, input.project.boot.database, input.foreground.model, "structure", "commit"⟩

private def openingFor (input : ProjectToolInput) (owner : Component) (id : String) : OwnerReadOpening :=
  let scope := input.scope
  let database := input.project.boot.database
  let read : AccessScope := ⟨scope.project, scope.runtime, scope.instanceId, owner, "database", "startup"⟩
  let call : DatabaseCall := ⟨id, database, ⟨read, .dbAdapter, .dbRead⟩, .openConnection .ro⟩
  ⟨id, ⟨call, scope, owner, .component .dbAdapter, ⟨scope, .component owner, .dbAdapter, "open_read"⟩,
    ⟨scope, .component .dbAdapter, .dbServer, "open_database"⟩,
    ⟨⟨read, .dbAdapter, .dbRead, .ro⟩, database, [], []⟩, none⟩,
    ⟨call, ⟨id, database, scope.project, scope.runtime, scope.instanceId, owner, .ro⟩⟩⟩

private def lifecycleFor (input : ProjectToolInput) (receipt : StructureSettlement) : LifecycleVerification :=
  ⟨input.project.root, input.controlRoot, input.foreground, receipt.structurePin, openingFor input .atomLifecycle "C218"⟩

private def queryOpening (input : ProjectToolInput) : OwnerReadOpening :=
  openingFor input .workbench "C221"

#guard inputs.any fun input =>
  (bindTools input servingProject (some (structureFor input)) (some ∘ lifecycleFor input)
    (fun _ => some (queryOpening input))).any fun tools =>
    tools.query.scope == input.scope && tools.query.database == input.project.boot.database &&
    tools.query.dataPin == input.foreground.publication && tools.query.credentialRef == "C221"

#guard inputs.any fun input =>
  (bindTools input servingProject none (some ∘ lifecycleFor input)
    (fun _ => some (queryOpening input))).isNone

#guard inputs.any fun input =>
  (bindTools input servingProject (some { structureFor input with model := "old" })
    (some ∘ lifecycleFor input) (fun _ => some (queryOpening input))).isNone

#guard inputs.any fun input =>
  (bindTools input servingProject (some (structureFor input))
    (fun receipt => some { lifecycleFor input receipt with controlRoot := "/other" })
    (fun _ => some (queryOpening input))).isNone

#guard inputs.any fun input =>
  (bindTools input servingProject (some (structureFor input)) (some ∘ lifecycleFor input)
    (fun _ => some (openingFor input .atomLifecycle "C218"))).isNone

#guard inputs.any fun input =>
  (bindTools input servingProject (some (structureFor input)) (some ∘ lifecycleFor input)
    (fun _ => some (openingFor input .workbench "C218"))).isNone

#guard inputs.any fun input =>
  let query := queryOpening input
  let connection := query.receipt.connection
  ([{ query with receipt := { query.receipt with connection := { connection with mode := .rw } } },
    { query with receipt := { query.receipt with connection := { connection with instanceId := "other" } } }]).all fun invalid =>
    (bindTools input servingProject (some (structureFor input)) (some ∘ lifecycleFor input)
      (fun _ => some invalid)).isNone

end Anechoic.Programmatic.Endpoint.ReleaseToolStartup
