import anechoic_model
import project.compiled_model

namespace Anechoic.Programmatic.Model

open Anechoic.Programmatic.Endpoint.AtomPolicy

structure AtomStatusGroupManifest where
  status_property : String
  name : String
  members : AtomFamily → List Status

def atom_current_status_group : AtomStatusGroupManifest where
  status_property := "Header.State.Status"
  name := "Current"
  members
    | .spec => [.ready, .active]
    | .ticket => [.inQueue, .active]
    | .project_config => [.ready, .active]
    | .asset => []

def AtomStatusGroupManifest.contains (group : AtomStatusGroupManifest) (revision : Revision) : Bool :=
  (group.members revision.family).contains revision.status

def spec_atom_ids_unique_by_status (revisions : List Revision) : Bool :=
  let keys := (revisions.filter fun revision =>
    revision.family == .spec && atom_current_status_group.contains revision).map fun revision =>
      (revision.ref.atomId, revision.status)
  keys.eraseDups.length == keys.length

def other_current_atom_ids_unique (revisions : List Revision) : Bool :=
  let ids := (revisions.filter fun revision =>
    revision.family != .spec && atom_current_status_group.contains revision).map (·.ref.atomId)
  ids.eraseDups.length == ids.length

def atom_revision_refs_unique (revisions : List Revision) : Bool :=
  let refs := revisions.map (·.ref)
  refs.eraseDups.length == refs.length

end Anechoic.Programmatic.Model
