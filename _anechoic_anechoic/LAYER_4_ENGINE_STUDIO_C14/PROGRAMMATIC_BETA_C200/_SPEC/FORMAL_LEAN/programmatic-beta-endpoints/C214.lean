import CanonBuilder
import EntryManifest
import PipelineDataFlow

namespace StructureBuilder

open FormalSpec.Api Anechoic.Programmatic.Endpoint

structure Basis where
  published_model : String
  identity_snapshot : String

open CanonBuilder

inductive IdentityKind where
  | project | component | endpoint
  deriving BEq

structure Identity where
  kind : IdentityKind
  parent : Option String
  carrier_parent : Option String
  body : Lean.Json

structure Candidate where
  private mk ::
  identities : Selection Identity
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

private def check_identity (entries : List (Declaration Identity))
    (entry : Declaration Identity) : Declaration Identity :=
  { entry with
    checked := entry.checked >>= fun identity => do
      unless identity.carrier_parent.all (fun parent => identity.parent == some parent) do
        throw "Carrier and Formal Identity parents differ"
      let parentKind := identity.parent.bind (checked_kind entries)
      let allowed := match identity.kind with
        | .project => identity.parent.isNone
        | .component => identity.parent.isNone || parentKind == some .component
        | .endpoint => parentKind == some .component
      unless allowed && reaches_root entries identity.parent entries.length do
        throw "Identity parent is invalid or cyclic"
      return identity
    requires := entry.requires ++ (entry.checked.toOption.bind Identity.parent).toList }

def compile_identities (entries : List (Declaration Identity)) (applied : List (String × String)) : Candidate :=
  let checked := select_declarations (entries.map (check_identity entries))
  let projects := checked.rows.filter (fun row => row.2.kind == .project)
  if projects.length == 1 then ⟨checked, applied⟩
  else
    let excluded := entries.filterMap fun entry =>
      if checked.rows.any (fun row => row.1 == entry.id) then
        some (⟨entry.id, entry.source, "No single usable Project Identity"⟩ : RejectedDeclaration)
      else none
    ⟨⟨[], checked.rejected ++ excluded⟩, applied⟩

def Candidate.warnings (candidate : Candidate) : List Warning :=
  candidate.identities.rejected.map RejectedDeclaration.warning

def access : Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := canonInputs .projectStructure
  db.rw := canonOutputs .projectStructure ++ canonRecords

end StructureBuilder
