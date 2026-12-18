import CanonBuilder
import EntryManifest
import PipelineDataFlow

namespace StructureBuilder

open FormalSpec.Api Anechoic.Programmatic.Endpoint

structure Basis where
  published_model : String
  identity_snapshot : String

open CanonBuilder
open Lean (Json)

inductive IdentityKind where
  | project | component | endpoint
  deriving BEq, DecidableEq

structure Identity where
  kind : IdentityKind
  parent : Option String
  carrier_parent : Option String
  body : Lean.Json

structure IdentityModel where
  pin : String
  admits_template : IdentityKind → Bool
  validate_parameters : Json → Except String Unit

def Identity.name? (identity : Identity) : Option String :=
  (identity.body.getObjValAs? String "name").toOption

def valid_identity_id (stem identifier : String) : Bool :=
  let suffix := (identifier.drop stem.length).toString
  identifier.startsWith stem && !suffix.isEmpty &&
    suffix.toList.all (fun char => '0' ≤ char && char ≤ '9')

private def check_body (model : IdentityModel) (identifier : String) (identity : Identity) :
    Except String Unit := do
  unless model.admits_template identity.kind do throw "Model does not admit the Identity Template"
  let fields ← identity.body.getObj?
  let expected := match identity.kind with
    | .project => ["id", "name", "parameters"]
    | .component => ["id", "name", "parent", "parameters"]
    | .endpoint => ["id", "name", "owner"]
  unless fields.toList.all (fun field => expected.contains field.1) do throw "Unexpected Identity field"
  unless (identity.body.getObjValAs? String "id").toOption == some identifier &&
      valid_identity_id (if identity.kind == .endpoint then "EP" else "C") identifier &&
      identity.name?.any (fun name => !name.trimAscii.isEmpty) do
    throw "Invalid Identity ID or name"
  if identity.kind != .project then
    let field := if identity.kind == .component then "parent" else "owner"
    unless identity.parent.isSome && (identity.body.getObjValAs? String field).toOption == identity.parent do
      throw "Identity parent or owner does not match"
  if identity.kind == .component || (identity.body.getObjVal? "parameters").isOk then
    model.validate_parameters (← identity.body.getObjVal? "parameters")

structure Candidate where
  private mk ::
  basis : Basis
  identities : Selection Identity
  sources : List (String × String)
  applied_hashes : List (String × String)

private def checked_kind (entries : List (Declaration Identity)) (id : String) : Option IdentityKind := do
  let entry ← entries.find? (·.id == id)
  let identity ← entry.checked.toOption
  return identity.kind

private def reaches_root (entries : List (Declaration Identity)) (parent : Option String) : Nat → Bool
  | 0 => parent.isNone
  | fuel + 1 => match parent with
    | none => true
    | some id =>
      (entries.find? (·.id == id)).any fun entry =>
        entry.checked.toOption.any fun identity => reaches_root entries identity.parent fuel

private def check_identity (model : IdentityModel) (entry : Declaration Identity) : Declaration Identity :=
  { entry with
    checked := entry.checked >>= fun identity => do
      unless !entry.source.trimAscii.isEmpty do throw "Missing Identity source"
      check_body model entry.id identity
      unless identity.carrier_parent.all (fun parent => identity.parent == some parent) do
        throw "Carrier and Formal Identity parents differ"
      if identity.kind == .project && identity.parent.isSome then throw "Project Identity has a parent"
      return identity
    requires := entry.requires ++ (entry.checked.toOption.bind Identity.parent).toList }

def compile_identities (basis : Basis) (model : IdentityModel) (entries : List (Declaration Identity))
    (applied : List (String × String)) : Except BuildFailure Candidate := do
  unless !model.pin.isEmpty && model.pin == basis.published_model do throw .compile_failed
  let checked := entries.map (check_identity model)
  let projects := checked.filter (fun entry => entry.checked.toOption.any (·.kind == .project))
  let project_ids := projects.map (·.id)
  let components := checked.filter fun entry =>
    entry.checked.toOption.any (·.kind == .component) && !project_ids.contains entry.id
  let parents := projects ++ components
  let mut candidates : List (Declaration Identity) := []
  let mut rejected : List RejectedDeclaration := []
  for entry in checked do
    match entry.checked with
    | .error issue => rejected := rejected ++ [⟨entry.id, entry.source, issue⟩]
    | .ok identity =>
      let duplicate := identity.kind != .project && (project_ids.contains entry.id ||
        candidates.any (fun existing => existing.id == entry.id ||
          existing.checked.toOption.any fun prior => identity.kind == .endpoint && prior.kind == .endpoint &&
            identity.parent == prior.parent && identity.name? == prior.name?))
      let parent_kind := identity.parent.bind (checked_kind parents)
      if duplicate then
        rejected := rejected ++ [⟨entry.id, entry.source, "Repeated Identity ID or Endpoint name"⟩]
      else if identity.kind != .project &&
          (!(parent_kind == some .project || parent_kind == some .component) ||
            !reaches_root parents identity.parent parents.length) then
        rejected := rejected ++ [⟨entry.id, entry.source, "Identity parent is invalid or cyclic"⟩]
      else candidates := candidates ++ [entry]
  let admitted := select_declarations candidates
  let checked := { admitted with rejected := rejected ++ admitted.rejected }
  let selected :=
    if projects.length == 1 then checked
    else
      let excluded := entries.filterMap fun entry =>
        if checked.rows.any (fun row => row.1 == entry.id) then
          some (⟨entry.id, entry.source, "No single usable Project Identity"⟩ : RejectedDeclaration)
        else none
      let missing := if projects.isEmpty then [⟨"", "project_manifest", "No usable Project Identity"⟩] else []
      ⟨[], checked.rejected ++ excluded ++ missing⟩
  let sources := candidates.filterMap fun entry =>
    if selected.rows.any (·.1 == entry.id) then some (entry.id, entry.source) else none
  return ⟨basis, selected, sources, applied⟩

def Candidate.warnings (candidate : Candidate) : List Warning :=
  candidate.identities.rejected.map RejectedDeclaration.warning

def access : Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := canonInputs .projectStructure
  db.rw := canonOutputs .projectStructure ++ canonRecords

def solution_type (_contract : IpcContract access) : Type 1 :=
  (invocation : Invocation Basis) → BuildSolution invocation Candidate

end StructureBuilder
