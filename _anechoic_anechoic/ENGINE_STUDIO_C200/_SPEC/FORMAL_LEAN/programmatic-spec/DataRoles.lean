import DatabaseAuthority

namespace Anechoic.Programmatic

inductive DataRole where
  | anechoicStage | implementationStage | anechoicParseIssues | implementationParseIssues
  | schema | manifestTables | currentHashes | lastApplied (owner : Component)
  | modelTemplates | structureIdentity | architecture | implementationAnalysis | atomProjection
  | processorDiagnostics (owner : Component) | workbenchState
  deriving DecidableEq, Repr

inductive DataAction where
  | read | publish | maintain | installSchema
  deriving DecidableEq, Repr

def sourceOwner : DataRole → Component
  | .anechoicStage | .anechoicParseIssues => .anechoicLoader
  | .implementationStage | .implementationParseIssues => .implementationLoader
  | .schema | .manifestTables | .currentHashes => .processors
  | .lastApplied owner | .processorDiagnostics owner => owner
  | .modelTemplates => .projectModel
  | .structureIdentity => .projectStructure
  | .architecture => .architecture
  | .implementationAnalysis => .implementationAnalysis
  | .atomProjection => .atomProjection
  | .workbenchState => .workbench

def canMaintain : DataRole → Bool
  | .anechoicStage | .implementationStage | .anechoicParseIssues | .implementationParseIssues
  | .schema | .processorDiagnostics _ => true
  | _ => false

def roleAdmitsWrite (caller : Component) (action : DataAction) (role : DataRole) : Bool :=
  match action with
  | .read => false
  | .installSchema => caller == .processors
  | .maintain => caller == sourceOwner role && canMaintain role
  | .publish => caller == sourceOwner role &&
    (match role with
    | .lastApplied owner | .processorDiagnostics owner =>
      owner == .processors || parent owner == some .processors
    | _ => true)

structure OwnedDbObject where
  id : String
  role : DataRole
  queryable : Bool
  deriving DecidableEq, Repr

structure DataRoleCatalog where
  database : DatabaseTarget
  identity : String
  objects : List OwnedDbObject
  deriving DecidableEq, Repr

def roleAdmitsRead (caller : Component) (object : OwnedDbObject) : Bool :=
  match caller with
  | .atomLifecycle => [DataRole.structureIdentity, .modelTemplates, .atomProjection].contains object.role
  | .apiBackend => object.queryable
  | .workbench => object.queryable || object.role == .workbenchState
  | _ => true

def lifecycleReadObjects (operation : String) : List String :=
  match operation with
  | "lifecycle_catalog" => ["main.int_lifecycle_generation", "main.mrt_project_structure"]
  | "lifecycle_atom_path" => ["main.int_lifecycle_generation", "main.atoms", "main.native_references"]
  | _ => []

def admitsLifecycleReadGrant (grant : DatabaseGrant) (action : DataAction) : Bool :=
  grant.authority.scope.caller != .atomLifecycle ||
    let objects := lifecycleReadObjects grant.authority.scope.operation
    action == .read && grant.authority.mode == .ro &&
      !objects.isEmpty && grant.readable.eraseDups.length == objects.length &&
      grant.readable.all objects.contains

/-- The Project catalog gives each effective DB object one admitted role. -/
def roleScopedGrant (grant : DatabaseGrant) (catalog : DataRoleCatalog) (action : DataAction) : Bool :=
  let caller := grant.authority.scope.caller
  let ids := catalog.objects.map OwnedDbObject.id
  let find := fun id => catalog.objects.find? (·.id == id)
  catalog.database == grant.database && !catalog.identity.isEmpty &&
  !ids.contains "" && ids.eraseDups.length == ids.length &&
  admitsLifecycleReadGrant grant action &&
  (match action with
   | .read => grant.authority.action == .dbRead && grant.writable.isEmpty
   | .publish => grant.authority.action == .dbWrite &&
       !["prepare_schema", "cleanup_staging", "apply_retention"].contains grant.authority.scope.operation
   | .maintain => grant.authority.action == .dbWrite &&
       ["cleanup_staging", "apply_retention"].contains grant.authority.scope.operation
   | .installSchema => grant.authority.action == .dbWrite && caller == .processors &&
       grant.authority.scope.operation == "prepare_schema" &&
       !ids.isEmpty && grant.writable.eraseDups.length == ids.length) &&
  grant.readable.all (fun id => (find id).any (roleAdmitsRead caller)) &&
  grant.writable.all (fun id => (find id).any (roleAdmitsWrite caller action ∘ (·.role)))

/-- Role policy constrains the DB engine's generic observation.
    Only the table owner may publish or delete rows. Schema installation is DDL. -/
def fitsRoleInspection (action : DataAction) (inspection : SqlInspection) : Bool :=
  inspection.footprints.all fun footprint =>
    match action with
    | .read => footprint.kind == .readOnly
    | .publish => [SqlKind.readOnly, .write, .schemaDefinition, .rowDelete].contains footprint.kind
    | .maintain => [SqlKind.readOnly, .rowDelete].contains footprint.kind
    | .installSchema => footprint.kind == .schemaDefinition

theorem rowWriteRequiresOwner (caller : Component) (role : DataRole) (action : DataAction)
    (rowWrite : action = .publish ∨ action = .maintain)
    (admitted : roleAdmitsWrite caller action role = true) : caller = sourceOwner role := by
  rcases rowWrite with rfl | rfl <;>
    simp only [roleAdmitsWrite, Bool.and_eq_true, beq_iff_eq] at admitted <;>
    exact admitted.1

theorem uniqueRolePublisher (left right : Component) (role : DataRole)
    (a : roleAdmitsWrite left .publish role = true)
    (b : roleAdmitsWrite right .publish role = true) : left = right := by
  simp only [roleAdmitsWrite, Bool.and_eq_true, beq_iff_eq] at a b
  exact a.1.trans b.1.symm

/-- Authentication resolves this issuance record for the serving Runtime. The
    certificate pins the whole resource grant and the exact active catalog. -/
structure DatabaseRoleIssuance where
  grant : DatabaseGrant
  catalog : DataRoleCatalog
  action : DataAction
  deriving DecidableEq, Repr

def verifiesRoleIssuance (catalog : DataRoleCatalog) (grant : DatabaseGrant)
    (issued : DatabaseRoleIssuance) : Bool :=
  issued.grant == grant && issued.catalog == catalog && roleScopedGrant grant catalog issued.action

example : roleAdmitsWrite .anechoicLoader .publish .implementationStage = false := by decide
example : roleAdmitsWrite .anechoicLoader .maintain .anechoicParseIssues = true ∧
    roleAdmitsWrite .processors .maintain .anechoicParseIssues = false ∧
    roleAdmitsWrite .implementationLoader .maintain .anechoicParseIssues = false := by decide
example : roleAdmitsWrite .architecture .publish (.lastApplied .projectModel) = false := by decide
example : roleAdmitsWrite .workbench .publish .workbenchState = true := by decide
example : roleAdmitsWrite .workbench .publish .atomProjection = false := by decide

end Anechoic.Programmatic
