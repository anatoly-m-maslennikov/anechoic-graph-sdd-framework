import ProjectDataCatalog
import CanonOwnedTables

/-! Draft AN-S-5354@3: pure admission of one owner's fixed Stage 1 DDL roster.
    `trustedCaller` and `issuedWriter` are authenticated inputs supplied outside
    the caller-controlled declaration payload; this module does not issue SQL. -/
namespace Anechoic.SchemaInstallation.Owned

open Anechoic.Programmatic.Endpoint (DataObject SchemaOwner stageOneStartupCatalog)
open Anechoic.Programmatic.Endpoint.CanonOwnedTables (builders)

/-- Exact component IDs; no shared Schema Setup owner or aliases. -/
def ownerForComponent : String → Option SchemaOwner
  | "C211" => some .anechoicLoader
  | "C217" => some .atomProcessor
  | "C213" => some .canon
  | _ => none

/-- Stage 1 is derived from the existing startup catalog, then narrowed to
    each component's fixed tables. Canon's other shared records are excluded. -/
def fixedNames : String → List String
  | "C211" => ["stg_atoms", "stg_ops_ingestion_issues_atoms", "stg_ops_load_attempts"]
  | "C217" => ["int_parsed_atoms", "int_parsed_atom_relations", "ops_parse_atom_issues"]
  | "C213" => ["mrt_model", "mrt_resolved_templates"]
  | _ => []

def requiredObjects (componentId : String) : List DataObject :=
  match ownerForComponent componentId with
  | none => []
  | some owner => stageOneStartupCatalog.filter fun object =>
      object.owner == owner && !object.isView && (fixedNames componentId).contains object.name

structure Declaration where
  object : DataObject
  declaredOwnerComponentId : String
  deriving DecidableEq

/-- Authenticated calling context, not a request-supplied claim. -/
structure TrustedCaller where
  componentId : String
  projectId : String
  issuedWriterId : String
  deriving DecidableEq

/-- Writer issuance provenance, not inferred from SQL text or schema name. -/
structure IssuedWriter where
  identity : String
  ownerComponentId : String
  projectId : String
  deriving DecidableEq

structure Request where
  ownerComponentId : String
  projectId : String
  writer : IssuedWriter
  declarations : List Declaration
  deriving DecidableEq

/-- Exact membership and cardinality plus independent qualified-name uniqueness.
    This is only admission: no DDL execution or commit settlement is modeled. -/
private def admitsRoster (expected : List DataObject) (trustedCaller : TrustedCaller) (request : Request) : Bool :=
  let actual := request.declarations.map (·.object)
  !expected.isEmpty &&
    trustedCaller.componentId == request.ownerComponentId &&
    trustedCaller.projectId == request.projectId &&
    !trustedCaller.issuedWriterId.isEmpty &&
    request.writer.identity == trustedCaller.issuedWriterId &&
    request.writer.ownerComponentId == request.ownerComponentId &&
    request.writer.projectId == request.projectId &&
    request.declarations.all (fun declaration =>
      declaration.declaredOwnerComponentId == request.ownerComponentId) &&
    actual.length == expected.length && expected.all actual.contains &&
    (actual.map DataObject.qualifiedName).eraseDups.length == actual.length

def admits (trustedCaller : TrustedCaller) (request : Request) : Bool :=
  admitsRoster (requiredObjects request.ownerComponentId) trustedCaller request

/-- `canon` here is the SQL namespace. The builder's exact component ID is
    independently checked against caller, issued writer, and every declaration. -/
def requiredRegularCanonObjects (componentId : String) : List DataObject :=
  match builders.find? (fun builder => builder.componentId == componentId) with
  | none => []
  | some builder => builder.tables.map fun table => ⟨.canon, (table.drop 6).toString, false⟩

def admitsRegularCanon (trustedCaller : TrustedCaller) (request : Request) : Bool :=
  admitsRoster (requiredRegularCanonObjects request.ownerComponentId) trustedCaller request

/-- Selected by the trusted image, not by declarations submitted in the request. -/
inductive CatalogMode where
  | startup | regularTables | regularTablesAndViews

def regularViews : String → List DataObject
  | "C215" => [⟨.canon, "v_checked_endpoint_spec", true⟩]
  | _ => []

def objectsFor (mode : CatalogMode) (owner : String) : List DataObject :=
  match mode with
  | .startup => requiredObjects owner
  | .regularTables => requiredRegularCanonObjects owner
  | .regularTablesAndViews =>
    let views := regularViews owner
    if views.isEmpty then [] else requiredRegularCanonObjects owner ++ views

def admitsFor (mode : CatalogMode) (trustedCaller : TrustedCaller) (request : Request) : Bool :=
  admitsRoster (objectsFor mode request.ownerComponentId) trustedCaller request

end Anechoic.SchemaInstallation.Owned
