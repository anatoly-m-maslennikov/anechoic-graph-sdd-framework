import anechoic_project_model
import relation_catalog
import Std.Time.Format

namespace Anechoic.Model

open Anechoic.RelationModel

-- Model Manifest
def anechoic_model : Model where
  name := "Anechoic Canonical Model"
  address := "Model"

def model_qualified_name_validation : Validation .model (List Lean.Name) where
  check := fun names =>
    let initial : Lean.NameSet × Option Lean.Name := ({}, none)
    let (_, duplicate) := names.foldl (fun (seen, duplicate) name =>
      if seen.contains name then (seen, duplicate.or (some name))
      else (seen.insert name, duplicate)) initial
    duplicate.map (fun name => s!"Duplicate qualified Model name {name}")

#guard (model_qualified_name_validation.check [`Graph.Node, `Carrier.Node]).isNone
#guard (model_qualified_name_validation.check [`Graph.Node, `Graph.Node]).isSome

def anechoic_project_model : ProjectModel "Anechoic" anechoic_model where
  inherits := anechoic_model

theorem anechoic_project_model_name :
    anechoic_project_model.name = "Anechoic Model" := rfl

def anechoic_project : Project anechoic_model where
  project_name := "Anechoic"
  project_model := some anechoic_project_model

theorem anechoic_project_name :
    anechoic_project.name = "Anechoic Project" := rfl

theorem anechoic_project_uses_its_project_model :
    anechoic_project.effective_model_name = anechoic_project_model.name := rfl

-- Actor Manifest
def actor_parent : ModelRelationFact :=
  ⟨"Actor", is_contained_by, anechoic_model.address⟩

-- Operator Manifest
def operator_parent : ModelRelationFact :=
  ⟨"Actor//Operator", is_narrower_than, actor_parent.source⟩

-- AI Agent Manifest
def ai_agent_parent : ModelRelationFact :=
  ⟨"Actor//AI Agent", is_narrower_than, actor_parent.source⟩

-- Carrier Manifest
def carrier_parent : ModelRelationFact :=
  ⟨"Carrier", is_contained_by, anechoic_model.address⟩

-- Filesystem Manifest
def filesystem_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem", is_contained_by, "Carrier"⟩

-- File Manifest
def file_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/File", is_contained_by, "Carrier/Filesystem"⟩

-- Folder Manifest
def folder_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/Folder", is_contained_by, "Carrier/Filesystem"⟩

-- Database Manifest
def database_parent : ModelRelationFact :=
  ⟨"Carrier/Database", is_contained_by, "Carrier"⟩

-- Database Record Manifest
def database_record_parent : ModelRelationFact :=
  ⟨"Carrier/Database/Database Record", is_contained_by, "Carrier/Database"⟩

-- Anechoic Lean eDSL Manifest
def anechoic_lean_edsl_parent : ModelRelationFact :=
  ⟨"Model/Anechoic Lean eDSL", is_contained_by, anechoic_model.address⟩

def order_sibling_properties (siblings : List PropertyManifest) : Except String (List PropertyManifest) := do
  if siblings.isEmpty then return []
  let [first] := siblings.filter (·.after.isNone)
    | throw "a sibling group must have exactly one first Property"
  let mut current := first
  let mut ordered := [first]
  for _ in [:siblings.length - 1] do
    let [next] := siblings.filter (fun property => property.after == some current.ref)
      | throw s!"expected exactly one right-after successor for {current.ref.path}"
    ordered := next :: ordered
    current := next
  return ordered.reverse

def order_property_catalog (properties : List PropertyManifest) : Except String (List PropertyManifest) := do
  let subjects := (properties.map (·.subject)).eraseDups
  let groups ← subjects.mapM fun subject =>
    order_sibling_properties (properties.filter (·.subject == subject))
  return groups.flatten

-- Graph Manifest
def graph : Graph where
  name := "Graph"

def graph_parent : ModelRelationFact :=
  ⟨graph.name, is_contained_by, anechoic_model.address⟩

-- Relation Manifest
def relation_parent : ModelRelationFact :=
  ⟨relation_classifier, is_contained_by, "Graph"⟩

-- Node Manifest
def node_parent : ModelRelationFact :=
  ⟨"Graph/Node", is_contained_by, graph.name⟩

def node_manifest_import_issue (base : String) (placement : Option (String × String))
    (actual extra_imports : List String) : Option String := do
  let required := base :: (placement.toList.flatMap fun (parent, relation) => [parent, relation])
  if placement.isNone && !extra_imports.isEmpty then
    return "the canonical root imports only the eDSL"
  if !(decide extra_imports.Nodup) then
    return "duplicate additional import"
  if let some dependency := extra_imports.find? required.contains then
    return s!"additional import repeats required dependency {dependency}"
  if let some dependency := required.find? (fun provider => !actual.contains provider) then
    return s!"missing required dependency {dependency}"
  if let some dependency := extra_imports.find? (fun provider => !actual.contains provider) then
    return s!"unused additional import {dependency}"
  if let some dependency := actual.find? (fun provider =>
      !required.contains provider && !extra_imports.contains provider) then
    return s!"undeclared additional dependency {dependency}"
  none

def artifact : Node where
  ref := ⟨node_parent.source ++ "//Artifact"⟩
  properties := []
  authority := "SSOT"

def artifact_parent : ModelRelationFact :=
  ⟨artifact.ref.name, is_narrower_than, node_parent.source⟩

def git_object_id_format : PatternManifest Nat where
  name := "Git object ID length"
  rules := [40, 64]

def is_git_object_id (value : String) : Bool :=
  git_object_id_format.rules.contains value.length &&
    value.toList.all (fun character => "0123456789abcdef".toList.contains character)

def git_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//Git Artifact"⟩
  properties := []
  authority := "SSOT"

def git_artifact_parent : ModelRelationFact :=
  ⟨git_artifact.ref.name, is_narrower_than, artifact.ref.name⟩

def git_repository : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Repository"⟩
  properties := ["Location"]
  authority := "SSOT"

def git_repository_parent : ModelRelationFact :=
  ⟨git_repository.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Repository»

def location : PropertyManifest where
  property := ⟨"Location"⟩
  subject := .owned (.node git_repository.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Repository»

def git_commit : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Commit"⟩
  properties := ["Object ID", "Tree ID", "Parent IDs", "Author", "Committer", "Authored At", "Committed At", "Message"]
  authority := "SSOT"

def git_commit_parent : ModelRelationFact :=
  ⟨git_commit.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def object_id : PropertyManifest where
  property := ⟨"Object ID"⟩
  subject := .owned (.node git_commit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def tree_id : PropertyManifest where
  property := ⟨"Tree ID"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Object ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def parent_ids : PropertyManifest where
  property := ⟨"Parent IDs"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Tree ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := ⟨0, none⟩
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def author : PropertyManifest where
  property := ⟨"Author"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Parent IDs"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committer : PropertyManifest where
  property := ⟨"Committer"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Author"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def authored_at : PropertyManifest where
  property := ⟨"Authored At"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Committer"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committed_at : PropertyManifest where
  property := ⟨"Committed At"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Authored At"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def message : PropertyManifest where
  property := ⟨"Message"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Committed At"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»

def git_branch : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Branch"⟩
  properties := ["Repository Location", "Ref Name", "Commit ID"]
  authority := "SSOT"

def git_branch_parent : ModelRelationFact :=
  ⟨git_branch.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_branch.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Branch»

namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Branch»

namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Branch»

def git_tag : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Tag"⟩
  properties := ["Repository Location", "Ref Name", "Target Object ID", "Tag Object ID"]
  authority := "SSOT"

def git_tag_parent : ModelRelationFact :=
  ⟨git_tag.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_tag.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Tag»

namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Tag»

namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def target_object_id : PropertyManifest where
  property := ⟨"Target Object ID"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Tag»

namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def tag_object_id : PropertyManifest where
  property := ⟨"Tag Object ID"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Target Object ID"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Tag»

def git_worktree : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Worktree"⟩
  properties := ["Repository Location", "Path", "Head Ref", "Head Commit ID"]
  authority := "SSOT"

def git_worktree_parent : ModelRelationFact :=
  ⟨git_worktree.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_worktree.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_ref : PropertyManifest where
  property := ⟨"Head Ref"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Path"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Head Ref"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»

def git_index : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Index"⟩
  properties := ["Repository Location", "Worktree Path", "Entry Paths"]
  authority := "SSOT"

def git_index_parent : ModelRelationFact :=
  ⟨git_index.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_index.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»

namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def worktree_path : PropertyManifest where
  property := ⟨"Worktree Path"⟩
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»

namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def entry_paths : PropertyManifest where
  property := ⟨"Entry Paths"⟩
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Worktree Path"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := ⟨0, none⟩, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»

def git_stash : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Stash"⟩
  properties := ["Repository Location", "Selector", "Commit ID", "Message"]
  authority := "SSOT"

def git_stash_parent : ModelRelationFact :=
  ⟨git_stash.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_stash.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def selector : PropertyManifest where
  property := ⟨"Selector"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Selector"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def message : PropertyManifest where
  property := ⟨"Message"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»

def git_reflog : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Reflog"⟩
  properties := ["Repository Location", "Ref Name", "Worktree Path"]
  authority := "SSOT"

def git_reflog_parent : ModelRelationFact :=
  ⟨git_reflog.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_reflog.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»

namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_reflog.ref)
  after := some ⟨some git_reflog.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»

namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def worktree_path : PropertyManifest where
  property := ⟨"Worktree Path"⟩
  subject := .owned (.node git_reflog.ref)
  after := some ⟨some git_reflog.ref, ["Ref Name"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»

def git_remote_tracking_ref : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Remote-tracking Ref"⟩
  properties := ["Repository Location", "Remote Name", "Ref Name", "Commit ID"]
  authority := "SSOT"

def git_remote_tracking_ref_parent : ModelRelationFact :=
  ⟨git_remote_tracking_ref.ref.name, is_narrower_than, git_artifact.ref.name⟩

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def remote_name : PropertyManifest where
  property := ⟨"Remote Name"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Remote Name"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def github_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//GitHub Artifact"⟩
  properties := []
  authority := "SSOT"

def github_artifact_parent : ModelRelationFact :=
  ⟨github_artifact.ref.name, is_narrower_than, artifact.ref.name⟩

def github_pull_request : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Pull Request"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Draft", "Base Branch", "Head Branch", "Head Repository ID", "Head Commit ID", "Merged At"]
  authority := "SSOT"

def github_pull_request_parent : ModelRelationFact :=
  ⟨github_pull_request.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_pull_request.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def number : PropertyManifest where
  property := ⟨"Number"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Title"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["open", "closed"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def draft : PropertyManifest where
  property := ⟨"Draft"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["State"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def base_branch : PropertyManifest where
  property := ⟨"Base Branch"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_branch : PropertyManifest where
  property := ⟨"Head Branch"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Base Branch"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_repository_id : PropertyManifest where
  property := ⟨"Head Repository ID"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Branch"]⟩
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def merged_at : PropertyManifest where
  property := ⟨"Merged At"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Commit ID"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def github_review : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Review"⟩
  properties := ["ID", "Repository ID", "Pull Request Number", "State", "Commit ID", "Body"]
  authority := "SSOT"

def github_review_parent : ModelRelationFact :=
  ⟨github_review.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_review.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def pull_request_number : PropertyManifest where
  property := ⟨"Pull Request Number"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Pull Request Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["State"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def github_comment : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Comment"⟩
  properties := ["ID", "Repository ID", "Kind", "Subject Number", "Body"]
  authority := "SSOT"

def github_comment_parent : ModelRelationFact :=
  ⟨github_comment.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_comment.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def kind : PropertyManifest where
  property := ⟨"Kind"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Conversation", "Review"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def subject_number : PropertyManifest where
  property := ⟨"Subject Number"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Kind"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Subject Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def github_check_run : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Check Run"⟩
  properties := ["ID", "Repository ID", "Commit ID", "Name", "Status", "Conclusion"]
  authority := "SSOT"

def github_check_run_parent : ModelRelationFact :=
  ⟨github_check_run.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_check_run.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Commit ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def status : PropertyManifest where
  property := ⟨"Status"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def conclusion : PropertyManifest where
  property := ⟨"Conclusion"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Status"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def github_issue : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Issue"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Body"]
  authority := "SSOT"

def github_issue_parent : ModelRelationFact :=
  ⟨github_issue.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_issue.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def number : PropertyManifest where
  property := ⟨"Number"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Title"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["open", "closed"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["State"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def github_release : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release"⟩
  properties := ["ID", "Repository ID", "Tag Name", "Title", "Draft", "Prerelease", "Published At"]
  authority := "SSOT"

def github_release_parent : ModelRelationFact :=
  ⟨github_release.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_release.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def tag_name : PropertyManifest where
  property := ⟨"Tag Name"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Tag Name"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def draft : PropertyManifest where
  property := ⟨"Draft"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Title"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def prerelease : PropertyManifest where
  property := ⟨"Prerelease"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def published_at : PropertyManifest where
  property := ⟨"Published At"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Prerelease"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def github_release_asset : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release Asset"⟩
  properties := ["ID", "Repository ID", "Release ID", "Name", "Size Bytes", "Download URL"]
  authority := "SSOT"

def github_release_asset_parent : ModelRelationFact :=
  ⟨github_release_asset.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_release_asset.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def release_id : PropertyManifest where
  property := ⟨"Release ID"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Release ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def size_bytes : PropertyManifest where
  property := ⟨"Size Bytes"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := Nat, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def download_url : PropertyManifest where
  property := ⟨"Download URL"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Size Bytes"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def github_workflow_run : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Workflow Run"⟩
  properties := ["ID", "Repository ID", "Commit ID", "Workflow ID", "Attempt", "Status", "Conclusion"]
  authority := "SSOT"

def github_workflow_run_parent : ModelRelationFact :=
  ⟨github_workflow_run.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_workflow_run.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def workflow_id : PropertyManifest where
  property := ⟨"Workflow ID"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Commit ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def attempt : PropertyManifest where
  property := ⟨"Attempt"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Workflow ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def status : PropertyManifest where
  property := ⟨"Status"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Attempt"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def conclusion : PropertyManifest where
  property := ⟨"Conclusion"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Status"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def github_workflow_artifact : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Workflow Artifact"⟩
  properties := ["ID", "Repository ID", "Workflow Run ID", "Name", "Size Bytes", "Expired"]
  authority := "SSOT"

def github_workflow_artifact_parent : ModelRelationFact :=
  ⟨github_workflow_artifact.ref.name, is_narrower_than, github_artifact.ref.name⟩

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def workflow_run_id : PropertyManifest where
  property := ⟨"Workflow Run ID"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Workflow Run ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def size_bytes : PropertyManifest where
  property := ⟨"Size Bytes"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := Nat, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def expired : PropertyManifest where
  property := ⟨"Expired"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Size Bytes"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def ssot_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//SSOT"⟩
  properties := []
  authority := "SSOT"

def ssot_artifact_parent : ModelRelationFact :=
  ⟨ssot_artifact.ref.name, is_narrower_than, artifact.ref.name⟩

def executable_file : Node where
  ref := ⟨file_parent.source ++ "//Executable File"⟩
  properties := []
  authority := "SSOT"

def executable_file_parent : ModelRelationFact :=
  ⟨executable_file.ref.name, is_narrower_than, file_parent.source⟩

def source_code_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Source Code File"⟩
  properties := []
  authority := "SSOT"

def source_code_file_parent : ModelRelationFact :=
  ⟨source_code_file.ref.name, is_narrower_than, executable_file.ref.name⟩

def python_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//Python Source File"⟩
  properties := []
  authority := "SSOT"

def python_source_file_parent : ModelRelationFact :=
  ⟨python_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩

def typescript_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//TypeScript Source File"⟩
  properties := []
  authority := "SSOT"

def typescript_source_file_parent : ModelRelationFact :=
  ⟨typescript_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩

def javascript_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//JavaScript Source File"⟩
  properties := []
  authority := "SSOT"

def javascript_source_file_parent : ModelRelationFact :=
  ⟨javascript_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩

def rust_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//Rust Source File"⟩
  properties := []
  authority := "SSOT"

def rust_source_file_parent : ModelRelationFact :=
  ⟨rust_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩

def source_code_file_suffixes : PatternManifest (String × NodeRef) where
  name := "Source Code File suffix hints"
  rules := [
    (".py", python_source_file.ref),
    (".ts", typescript_source_file.ref),
    (".js", javascript_source_file.ref),
    (".rs", rust_source_file.ref)
  ]

def source_code_file_type_hint (suffix : String) : Option NodeRef :=
  (source_code_file_suffixes.rules.find? (fun entry => entry.1 == suffix.toLower)).map Prod.snd

def is_source_code_file_type (file_type : NodeRef) : Bool :=
  file_type == source_code_file.ref || source_code_file_suffixes.rules.any (fun entry => entry.2 == file_type)

def compiled_binary_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Compiled Binary File"⟩
  properties := []
  authority := "SSOT"

def compiled_binary_file_parent : ModelRelationFact :=
  ⟨compiled_binary_file.ref.name, is_narrower_than, executable_file.ref.name⟩

def compiled_binary_file_suffixes : PatternManifest String where
  name := "Compiled Binary File suffix hints"
  rules := [
    ".a", ".beam", ".class", ".dex", ".dll", ".dylib", ".elc", ".elf", ".exe", ".ko",
    ".lib", ".node", ".o", ".obj", ".pyc", ".pyd", ".pyo", ".rlib", ".so", ".wasm"
  ]

def has_compiled_binary_file_suffix_hint (suffix : String) : Bool :=
  compiled_binary_file_suffixes.rules.contains suffix.toLower

def ephemeral : Node where
  ref := ⟨node_parent.source ++ "//Ephemeral"⟩
  properties := []
  authority := "SSOT"

def ephemeral_parent : ModelRelationFact :=
  ⟨ephemeral.ref.name, is_narrower_than, node_parent.source⟩

def session_context : Node where
  ref := ⟨ephemeral.ref.name ++ "//Session Context"⟩
  properties := ["Session ID", "Project Folder", "LLM Provider", "Harness", "Created At", "Last Updated"]
  authority := "SSOT"

def session_context_parent : ModelRelationFact :=
  ⟨session_context.ref.name, is_narrower_than, ephemeral.ref.name⟩

def recorded : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Recorded"⟩
  properties := []
  authority := "SSOT"

def recorded_parent : ModelRelationFact :=
  ⟨recorded.ref.name, is_narrower_than, ssot_artifact.ref.name⟩

def event_record : Node where
  ref := ⟨recorded.ref.name ++ "//Event Record"⟩
  properties := ["ID", "Happened At", "Inserted At"]
  authority := "SSOT"

def event_record_parent : ModelRelationFact :=
  ⟨event_record.ref.name, is_narrower_than, recorded.ref.name⟩

def asset_file : Node where
  ref := ⟨file_parent.source ++ "//Asset File"⟩
  properties := []
  authority := "SSOT"

def asset_file_parent : ModelRelationFact :=
  ⟨asset_file.ref.name, is_narrower_than, file_parent.source⟩

def markdown : Node where
  ref := ⟨asset_file.ref.name ++ "//Markdown"⟩
  properties := []
  authority := "SSOT"

def markdown_parent : ModelRelationFact :=
  ⟨markdown.ref.name, is_narrower_than, asset_file.ref.name⟩

def markdown_yaml_front_matter : Node where
  ref := ⟨markdown.ref.name ++ "//Markdown with YAML Front Matter"⟩
  properties := []
  authority := "SSOT"

def markdown_yaml_front_matter_parent : ModelRelationFact :=
  ⟨markdown_yaml_front_matter.ref.name, is_narrower_than, markdown.ref.name⟩

def plain_markdown : Node where
  ref := ⟨markdown.ref.name ++ "//Plain Markdown"⟩
  properties := []
  authority := "SSOT"

def plain_markdown_parent : ModelRelationFact :=
  ⟨plain_markdown.ref.name, is_narrower_than, markdown.ref.name⟩

def yaml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//YAML"⟩
  properties := []
  authority := "SSOT"

def yaml_file_parent : ModelRelationFact :=
  ⟨yaml_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def toml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TOML"⟩
  properties := []
  authority := "SSOT"

def toml_file_parent : ModelRelationFact :=
  ⟨toml_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def json_file : Node where
  ref := ⟨asset_file.ref.name ++ "//JSON"⟩
  properties := []
  authority := "SSOT"

def json_file_parent : ModelRelationFact :=
  ⟨json_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def ndjson_file : Node where
  ref := ⟨asset_file.ref.name ++ "//NDJSON"⟩
  properties := []
  authority := "SSOT"

def ndjson_file_parent : ModelRelationFact :=
  ⟨ndjson_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def plain_text_file : Node where
  ref := ⟨asset_file.ref.name ++ "//Plain Text"⟩
  properties := []
  authority := "SSOT"

def plain_text_file_parent : ModelRelationFact :=
  ⟨plain_text_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def csv_file : Node where
  ref := ⟨asset_file.ref.name ++ "//CSV"⟩
  properties := []
  authority := "SSOT"

def csv_file_parent : ModelRelationFact :=
  ⟨csv_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def tsv_file : Node where
  ref := ⟨asset_file.ref.name ++ "//TSV"⟩
  properties := []
  authority := "SSOT"

def tsv_file_parent : ModelRelationFact :=
  ⟨tsv_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def xml_file : Node where
  ref := ⟨asset_file.ref.name ++ "//XML"⟩
  properties := []
  authority := "SSOT"

def xml_file_parent : ModelRelationFact :=
  ⟨xml_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def png_file : Node where
  ref := ⟨asset_file.ref.name ++ "//PNG"⟩
  properties := []
  authority := "SSOT"

def png_file_parent : ModelRelationFact :=
  ⟨png_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def jpeg_file : Node where
  ref := ⟨asset_file.ref.name ++ "//JPEG"⟩
  properties := []
  authority := "SSOT"

def jpeg_file_parent : ModelRelationFact :=
  ⟨jpeg_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def gif_file : Node where
  ref := ⟨asset_file.ref.name ++ "//GIF"⟩
  properties := []
  authority := "SSOT"

def gif_file_parent : ModelRelationFact :=
  ⟨gif_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def svg_file : Node where
  ref := ⟨asset_file.ref.name ++ "//SVG"⟩
  properties := []
  authority := "SSOT"

def svg_file_parent : ModelRelationFact :=
  ⟨svg_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def pdf_file : Node where
  ref := ⟨asset_file.ref.name ++ "//PDF"⟩
  properties := []
  authority := "SSOT"

def pdf_file_parent : ModelRelationFact :=
  ⟨pdf_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def zip_file : Node where
  ref := ⟨asset_file.ref.name ++ "//ZIP"⟩
  properties := []
  authority := "SSOT"

def zip_file_parent : ModelRelationFact :=
  ⟨zip_file.ref.name, is_narrower_than, asset_file.ref.name⟩

def asset_file_suffixes : PatternManifest (String × NodeRef) where
  name := "Asset File suffix hints"
  rules := [
    (".csv", csv_file.ref),
    (".gif", gif_file.ref),
    (".jpeg", jpeg_file.ref),
    (".jpg", jpeg_file.ref),
    (".json", json_file.ref),
    (".jsonl", ndjson_file.ref),
    (".markdown", markdown.ref),
    (".md", markdown.ref),
    (".ndjson", ndjson_file.ref),
    (".pdf", pdf_file.ref),
    (".png", png_file.ref),
    (".svg", svg_file.ref),
    (".toml", toml_file.ref),
    (".tsv", tsv_file.ref),
    (".txt", plain_text_file.ref),
    (".xml", xml_file.ref),
    (".yaml", yaml_file.ref),
    (".yml", yaml_file.ref),
    (".zip", zip_file.ref)
  ]

def asset_file_type_hint (suffix : String) : Option NodeRef :=
  (asset_file_suffixes.rules.find? (fun entry => entry.1 == suffix.toLower)).map Prod.snd

def event_record_storage : PatternManifest (NodeRef × String × String) where
  name := "Event Record storage"
  rules := [(event_record.ref, database_record_parent.source, "events_records")]

namespace «Graph/Node//Ephemeral//Session Context»

def session_id : PropertyManifest where
  property := ⟨"Session ID"⟩
  subject := .owned (.node session_context.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»

namespace «Graph/Node//Ephemeral//Session Context»

def project_folder : PropertyManifest where
  property := ⟨"Project Folder"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Session ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»

namespace «Graph/Node//Ephemeral//Session Context»

def llm_provider : PropertyManifest where
  property := ⟨"LLM Provider"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Project Folder"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»

namespace «Graph/Node//Ephemeral//Session Context»

def harness : PropertyManifest where
  property := ⟨"Harness"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["LLM Provider"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»

namespace «Graph/Node//Ephemeral//Session Context»

def created_at : PropertyManifest where
  property := ⟨"Created At"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Harness"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Ephemeral//Session Context»

namespace «Graph/Node//Ephemeral//Session Context»

def last_updated : PropertyManifest where
  property := ⟨"Last Updated"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Created At"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Ephemeral//Session Context»

namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node event_record.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»

namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def happened_at : PropertyManifest where
  property := ⟨"Happened At"⟩
  subject := .owned (.node event_record.ref)
  after := some ⟨some event_record.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»

namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def inserted_at : PropertyManifest where
  property := ⟨"Inserted At"⟩
  subject := .owned (.node event_record.ref)
  after := some ⟨some event_record.ref, ["Happened At"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def realization : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Realization"⟩
  properties := []
  authority := "SSOT"

def realization_parent : ModelRelationFact :=
  ⟨realization.ref.name, is_narrower_than, ssot_artifact.ref.name⟩

def content_artifacts : Node where
  ref := ⟨realization.ref.name ++ "/Content Artifacts"⟩
  properties := []
  authority := "SSOT"

def content_artifacts_parent : ModelRelationFact :=
  ⟨content_artifacts.ref.name, is_contained_by, realization.ref.name⟩

def realization_structure : Node where
  ref := ⟨realization.ref.name ++ "/Structure"⟩
  properties := []
  authority := "SSOT"

def realization_structure_parent : ModelRelationFact :=
  ⟨realization_structure.ref.name, is_contained_by, realization.ref.name⟩

def module_node : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Module"⟩
  properties := ["Language"]
  authority := "SSOT"

def module_parent : ModelRelationFact :=
  ⟨module_node.ref.name, is_contained_by, content_artifacts.ref.name⟩

def programmatic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Programmatic Module"⟩
  properties := []
  authority := "SSOT"

def programmatic_module_parent : ModelRelationFact :=
  ⟨programmatic_module.ref.name, is_narrower_than, module_node.ref.name⟩

def tests_module : Node where
  ref := ⟨module_node.ref.name ++ "//Tests Module"⟩
  properties := []
  authority := "SSOT"

def tests_module_parent : ModelRelationFact :=
  ⟨tests_module.ref.name, is_narrower_than, module_node.ref.name⟩

def agentic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Agentic Module"⟩
  properties := []
  authority := "SSOT"

def agentic_module_parent : ModelRelationFact :=
  ⟨agentic_module.ref.name, is_narrower_than, module_node.ref.name⟩

def asset : Node where
  ref := ⟨module_node.ref.name ++ "//Asset"⟩
  properties := []
  authority := "SSOT"

def asset_parent : ModelRelationFact :=
  ⟨asset.ref.name, is_narrower_than, module_node.ref.name⟩

def prompt : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Prompt"⟩
  properties := []
  authority := "SSOT"

def prompt_parent : ModelRelationFact :=
  ⟨prompt.ref.name, is_contained_by, content_artifacts.ref.name⟩

def package : Node where
  ref := ⟨realization_structure.ref.name ++ "/Package"⟩
  properties := []
  authority := "SSOT"

def package_parent : ModelRelationFact :=
  ⟨package.ref.name, is_contained_by, realization_structure.ref.name⟩

def unit : Node where
  ref := ⟨module_node.ref.name ++ "/Unit"⟩
  properties := ["Form"]
  authority := "SSOT"

def unit_parent : ModelRelationFact :=
  ⟨unit.ref.name, is_contained_by, module_node.ref.name⟩

def asset_package : Node where
  ref := ⟨package.ref.name ++ "//Asset Package"⟩
  properties := []
  authority := "SSOT"

def asset_package_parent : ModelRelationFact :=
  ⟨asset_package.ref.name, is_narrower_than, package.ref.name⟩

def project_realization : Node where
  ref := ⟨package.ref.name ++ "//Project Realization"⟩
  properties := []
  authority := "SSOT"

def project_realization_parent : ModelRelationFact :=
  ⟨project_realization.ref.name, is_narrower_than, package.ref.name⟩

def agentic_package : Node where
  ref := ⟨package.ref.name ++ "//Agentic Package"⟩
  properties := []
  authority := "SSOT"

def agentic_package_parent : ModelRelationFact :=
  ⟨agentic_package.ref.name, is_narrower_than, package.ref.name⟩

def programmatic_package : Node where
  ref := ⟨package.ref.name ++ "//Programmatic Package"⟩
  properties := []
  authority := "SSOT"

def programmatic_package_parent : ModelRelationFact :=
  ⟨programmatic_package.ref.name, is_narrower_than, package.ref.name⟩

def tests_package : Node where
  ref := ⟨package.ref.name ++ "//Tests Package"⟩
  properties := []
  authority := "SSOT"

def tests_package_parent : ModelRelationFact :=
  ⟨tests_package.ref.name, is_narrower_than, package.ref.name⟩

def component_package : Node where
  ref := ⟨programmatic_package.ref.name ++ "//Component Package"⟩
  properties := []
  authority := "SSOT"

def component_package_parent : ModelRelationFact :=
  ⟨component_package.ref.name, is_narrower_than, programmatic_package.ref.name⟩

def realization_classification : PatternManifest (String × NodeRef × NodeRef) where
  name := "Realization Classification"
  rules := [
    ("__tests", tests_package.ref, tests_module.ref),
    ("__agentic", agentic_package.ref, agentic_module.ref)
  ]

def classify_package (folder_names : List String) (executable_file_count : Nat) : NodeRef :=
  match realization_classification.rules.find? (fun (suffix, _, _) =>
    folder_names.any (·.endsWith suffix)) with
  | some (_, package_type, _) => package_type
  | none => if executable_file_count > 0 then programmatic_package.ref else asset_package.ref

def is_binary_package (package_id : String) (file_owners_and_types : List (String × NodeRef)) : Bool :=
  file_owners_and_types.any fun (direct_owner_id, file_type) =>
    direct_owner_id == package_id && decide (file_type = compiled_binary_file.ref)

def classify_module (folder_names : List String) (executable_file_count : Nat) (file_type : NodeRef) : NodeRef :=
  let package_type := classify_package folder_names executable_file_count
  if executable_file_count = 0 ∧ package_type = agentic_package.ref then agentic_module.ref
  else if file_type == executable_file.ref || file_type == compiled_binary_file.ref || is_source_code_file_type file_type then
    match realization_classification.rules.find? (fun (_, marked_package, _) =>
      decide (package_type = marked_package)) with
    | some (_, _, module_type) => module_type
    | none => programmatic_module.ref
  else asset.ref

namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.node module_node.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

def form : PropertyManifest where
  property := ⟨"Form"⟩
  subject := .owned (.node unit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["class", "function", "method"])
  }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

-- Component Manifest
def component : Node where
  ref := ⟨"Component"⟩
  properties := ["ID", "Name", "Parent", "Parameters", "Relations"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩

-- Component Properties
namespace Component

def parent : PropertyManifest where
  property := ⟨"Parent"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Name"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => value.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component

namespace Component

def parameters : PropertyManifest where
  property := ⟨"Parameters"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parent"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Component

namespace Component

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parameters"]⟩
  value := { cardinality := exactly 0 }

end Component

namespace Component

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component

namespace Component

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node component.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component

namespace Component.Parameters

def ordering : PropertyManifest where
  property := ⟨"Ordering"⟩
  subject := .owned (.property Component.parameters.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Ordered", "Unordered"])
  }

end Component.Parameters

namespace Component.Parameters

def layer : PropertyManifest where
  property := ⟨"Layer"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Ordering")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Component.Parameters

namespace Component.Parameters

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Runtime Role")
  value := { format := String, cardinality := ⟨1, none⟩, authority := some "SSOT" }

end Component.Parameters

theorem component_language_accepts_any_string (language : String) :
    Component.Parameters.language.value.allows language := True.intro

namespace Component.Parameters

def execution : PropertyManifest where
  property := ⟨"Execution"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Layer")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["In-Process", "Process"])
  }

end Component.Parameters

namespace Component.Parameters

def runtime_role : PropertyManifest where
  property := ⟨"Runtime Role"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Execution")
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Root Runtime"])
  }

end Component.Parameters

def component_runtime_role_constraint : InstanceConstraint (String × Option String) where
  name := "Root Runtime runs in its own process"
  properties := [Component.Parameters.execution, Component.Parameters.runtime_role]
  holds := fun (execution, role) => role.isSome → execution = "Process"

def component_layer_admitted (ordering : String) (layer : Option Int) : Bool :=
  (ordering == "Ordered" && layer.isSome) || (ordering == "Unordered" && layer.isNone)

def component_layer_constraint : InstanceConstraint (String × Option Int) where
  name := "Component Layer by Ordering"
  properties := [Component.Parameters.ordering, Component.Parameters.layer]
  holds := fun (ordering, layer) => component_layer_admitted ordering layer = true

#guard (component_layer_admitted "Ordered" (some 1))
#guard (component_layer_admitted "Unordered" none)
#guard !(component_layer_admitted "Ordered" none)
#guard !(component_layer_admitted "Unordered" (some 1))
#guard !(component_layer_admitted "Other" (some 1))

-- API Endpoint
def api_endpoint_parent : ModelRelationFact :=
  ⟨"API Endpoint", is_narrower_than, component.ref.name⟩

-- Property Manifest
def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩

-- Atom Manifest
def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content", "Derived"]
  authority := "SSOT"

def atom_parent : ModelRelationFact :=
  ⟨atom.ref.name, is_narrower_than, node_parent.source⟩

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Atom ID"]⟩

def atom_revision : Node where
  ref := ⟨atom.ref.name ++ "//Atom Revision"⟩
  properties := []
  authority := "SSOT"

def atom_revision_parent : ModelRelationFact :=
  ⟨atom_revision.ref.name, is_narrower_than, atom.ref.name⟩

structure AtomRootProperty where
  label : String
  occurrences : Cardinality
  values : Cardinality
  derived : Bool := false

def atom_root_property (property : PropertyManifest) : AtomRootProperty :=
  ⟨property.property.name, property.cardinality, property.value.cardinality,
    property.value.authority == some "Derived"⟩

def atom_validation : Validation .model (List String × List AtomRootProperty) where
  check := fun (labels, root_properties) =>
    let required := ["Header", "Content"]
    let (derived, authored) := root_properties.partition (·.derived)
    let derived_labels := derived.map (·.label)
    Validation.require
      (labels.isPerm (required ++ derived_labels) && (authored.map (·.label)).isPerm required &&
        (derived_labels == [] || derived_labels == ["Derived"]))
      "Atom roots must be authored Header and Content, with optional Derived" <|>
    Validation.require
      (root_properties.all fun property => property.occurrences == exactly 1)
      "Atom root Properties must each occur exactly once" <|>
    Validation.require
      (root_properties.all fun property => property.values == exactly 0)
      "Atom root Properties must hold zero direct values"

-- Atom.Header Manifest
namespace Atom

def header : PropertyManifest where
  property := ⟨"Header"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom

-- Atom.Content Manifest
namespace Atom

def content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Header"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom

-- Atom.Header.Atom ID Manifest
namespace Atom.Header

def id : PropertyManifest where
  property := ⟨"Atom ID"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Atom Family")
  cardinality := exactly 1
  value := { format := String, authority := some "SSOT", cardinality := exactly 1 }

end Atom.Header

-- Atom.Header.State Manifest
namespace Atom.Header

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Relations")
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header

-- Atom Family Format Manifest
inductive AtomFamily where
  | spec | ticket | project_config
  deriving DecidableEq, Repr

def AtomFamily.marker : AtomFamily → String
  | .spec => "SPEC"
  | .ticket => "TKT"
  | .project_config => "PROJECT_CONFIG"

-- Atom.Header.Atom Family Manifest
namespace Atom.Header

def family : PropertyManifest where
  property := ⟨"Atom Family"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  value := {
    format := AtomFamily
    cardinality := exactly 1
    rule := some (.closed_list [.spec, .ticket, .project_config])
    authority := some "SSOT"
  }

end Atom.Header

-- Atom Template Model Manifest
structure AtomTemplate where
  name : String
  scope : TemplateScope
  parent : NodeRef
  token : String
  aliases : List String := []
  default : Bool := false
  allows_omission : Bool := false

def AtomTemplate.ref (template : AtomTemplate) : NodeRef :=
  ⟨template.parent.name ++ "//" ++ template.name⟩

def AtomTemplate.accepts (template : AtomTemplate) (token : String) : Bool :=
  token == template.token || template.aliases.contains token

def template_in_branch (template : Option NodeRef) (ancestor : NodeRef) : Bool :=
  template.any fun ref => ref == ancestor || ref.name.startsWith (ancestor.name ++ "//")

example : (⟨"Example", .project, ⟨"Family"⟩, "example", ["EXAMPLE"], false, false⟩ : AtomTemplate).accepts
    "EXAMPLE" = true := rfl

-- Specification Atom Manifest
def spec_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", is_narrower_than, atom.ref.name⟩

def spec_atom_family : NodeRef × AtomFamily :=
  (⟨spec_atom_parent.source⟩, .spec)

-- Specification Manifest Group Manifest
def spec_manifest_parent : ModelRelationFact :=
  ⟨spec_atom_parent.source ++ "//Manifest", is_narrower_than, spec_atom_parent.source⟩

def structure_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Structure Manifest", is_narrower_than, spec_manifest_parent.source⟩

def model_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Model Manifest", is_narrower_than, spec_manifest_parent.source⟩

def entity_manifest_parent : ModelRelationFact :=
  ⟨model_manifest_parent.source ++ "//Entity Manifest", is_narrower_than, model_manifest_parent.source⟩

def property_pattern_manifest_parent : ModelRelationFact :=
  ⟨entity_manifest_parent.source ++ "//Property Pattern Manifest", is_narrower_than, entity_manifest_parent.source⟩

def property_manifest_template_parent : ModelRelationFact :=
  ⟨property_pattern_manifest_parent.source ++ "//Property Manifest", is_narrower_than, property_pattern_manifest_parent.source⟩

def derived_property_manifest_parent : ModelRelationFact :=
  ⟨property_manifest_template_parent.source ++ "//Derived Property Manifest", is_narrower_than,
    property_manifest_template_parent.source⟩

def property_manifest_template_id (property : PropertyManifest) : String :=
  if property.value.authority == some "Derived" then "derived_property_manifest"
  else "property_manifest"

def derived_relation_manifest_parent : ModelRelationFact :=
  let parent := entity_manifest_parent.source ++ "//Relation Manifest"
  ⟨parent ++ "//Derived Relation Manifest", is_narrower_than, parent⟩

def relation_manifest_template_id (relation : Relation) : String :=
  if relation.authority == "Derived" then "derived_relation_manifest"
  else "relation_manifest"

-- Decision Template Manifest
def decision_template : AtomTemplate where
  name := "Decision"
  scope := .project
  parent := spec_atom_family.1
  token := "DECISION"
  aliases := ["decision"]
  default := true

def decision_template_parent : ModelRelationFact :=
  ⟨decision_template.ref.name, is_narrower_than, decision_template.parent.name⟩

-- Component Manifest Template Manifest
def component_manifest_template : AtomTemplate where
  name := "Component Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "component_manifest"

def component_manifest_template_parent : ModelRelationFact :=
  ⟨component_manifest_template.ref.name, is_narrower_than, component_manifest_template.parent.name⟩

def project_manifest_template : AtomTemplate where
  name := "Project Manifest"
  scope := .project
  parent := component_manifest_template.ref
  token := "project_manifest"

def project_manifest_template_parent : ModelRelationFact :=
  ⟨project_manifest_template.ref.name, is_narrower_than, project_manifest_template.parent.name⟩

-- Endpoint Manifest Template
def endpoint_manifest_template : AtomTemplate where
  name := "Endpoint Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "endpoint_manifest"

def endpoint_manifest_template_parent : ModelRelationFact :=
  ⟨endpoint_manifest_template.ref.name, is_narrower_than, endpoint_manifest_template.parent.name⟩

-- Solution Template Manifest
def solution_template : AtomTemplate where
  name := "Solution"
  scope := .project
  parent := spec_atom_family.1
  token := "solution"

def solution_template_parent : ModelRelationFact :=
  ⟨solution_template.ref.name, is_narrower_than, solution_template.parent.name⟩

-- Policy Template Manifest
def policy_template : AtomTemplate where
  name := "Policy"
  scope := .project
  parent := spec_atom_family.1
  token := "policy"

def policy_template_parent : ModelRelationFact :=
  ⟨policy_template.ref.name, is_narrower_than, policy_template.parent.name⟩

-- Specification Template catalog
#guard spec_manifest_parent.target == spec_atom_family.1.name
#guard decision_template.accepts "DECISION"
#guard component_manifest_template.accepts "component_manifest"
#guard endpoint_manifest_template.accepts "endpoint_manifest"
#guard solution_template.accepts "solution"
#guard policy_template.accepts "policy"
#guard !policy_template.accepts "POLICY"

-- Ticket Atom Manifest
def ticket_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket", is_narrower_than, atom.ref.name⟩

def ticket_atom_family : NodeRef × AtomFamily :=
  (⟨ticket_atom_parent.source⟩, .ticket)

-- Ticket Issue Group Manifest
def issue_template : AtomTemplate where
  name := "Issue"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "issue"

def ticket_issue_parent : ModelRelationFact :=
  ⟨issue_template.ref.name, is_narrower_than, issue_template.parent.name⟩

-- Ticket Asset Group Manifest
def ticket_asset_parent : ModelRelationFact :=
  ⟨ticket_atom_parent.source ++ "//Asset", is_narrower_than, ticket_atom_parent.source⟩

-- Task Template Manifest
def task_template : AtomTemplate where
  name := "Task"
  scope := .ticket
  parent := ticket_atom_family.1
  token := "task"

def task_template_parent : ModelRelationFact :=
  ⟨task_template.ref.name, is_narrower_than, task_template.parent.name⟩

-- Ticket Filename Code Manifest
def ticket_filename_code_at (address : String) : Option String :=
  [(task_template.ref.name, "T"), (ticket_asset_parent.source, "A"), (ticket_issue_parent.source, "I")].findSome?
    fun (branch, code) =>
      if address == branch || address.startsWith (branch ++ "//") then some code else none

def ticket_filename_code (template : AtomTemplate) : Option String :=
  if template.scope == .ticket then ticket_filename_code_at template.ref.name else none

-- Epic Template Manifest
def epic_template : AtomTemplate where
  name := "Epic"
  scope := .ticket
  parent := task_template.ref
  token := "epic"

def epic_template_parent : ModelRelationFact :=
  ⟨epic_template.ref.name, is_narrower_than, epic_template.parent.name⟩

-- Question Template Manifest
def question_template : AtomTemplate where
  name := "Question"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "question"

def question_template_parent : ModelRelationFact :=
  ⟨question_template.ref.name, is_narrower_than, question_template.parent.name⟩

-- Bug Template Manifest
def bug_template : AtomTemplate where
  name := "Bug"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "bug"

def bug_template_parent : ModelRelationFact :=
  ⟨bug_template.ref.name, is_narrower_than, bug_template.parent.name⟩

-- Problem Template Manifest
def problem_template : AtomTemplate where
  name := "Problem"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "problem"
  aliases := ["PROBLEM"]

def problem_template_parent : ModelRelationFact :=
  ⟨problem_template.ref.name, is_narrower_than, problem_template.parent.name⟩

-- Opportunity Template Manifest
def opportunity_template : AtomTemplate where
  name := "Opportunity"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "opportunity"
  aliases := ["Opportunity"]

def opportunity_template_parent : ModelRelationFact :=
  ⟨opportunity_template.ref.name, is_narrower_than, opportunity_template.parent.name⟩

-- Risk Template Manifest
def risk_template : AtomTemplate where
  name := "Risk"
  scope := .ticket
  parent := ⟨ticket_issue_parent.source⟩
  token := "risk"

def risk_template_parent : ModelRelationFact :=
  ⟨risk_template.ref.name, is_narrower_than, risk_template.parent.name⟩

-- Ticket Template checks
#guard ticket_issue_parent.target == ticket_atom_family.1.name
#guard task_template.accepts "task"
#guard epic_template.accepts "epic"
#guard question_template.accepts "question"
#guard bug_template.accepts "bug"
#guard problem_template.accepts "problem"
#guard opportunity_template.accepts "opportunity"
#guard risk_template.accepts "risk"

-- Project Config Atom Manifest
def project_config_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", is_narrower_than, atom.ref.name⟩

def project_config_atom_family : NodeRef × AtomFamily :=
  (⟨project_config_atom_parent.source⟩, .project_config)

def axiom_template : AtomTemplate where
  name := "Axiom"
  scope := .project
  parent := spec_atom_family.1
  token := "axiom"
  allows_omission := true

def axiom_template_parent : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_narrower_than, axiom_template.parent.name⟩

def axiom_template_ownership : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_contained_by, anechoic_project_model.address⟩

#guard axiom_template.accepts "axiom"

def entry_manifest_template : AtomTemplate where
  name := "Entry Manifest"
  scope := .project
  parent := ⟨spec_manifest_parent.source⟩
  token := "entry_manifest"
  allows_omission := true

def entry_manifest_template_parent : ModelRelationFact :=
  ⟨entry_manifest_template.ref.name, is_narrower_than, entry_manifest_template.parent.name⟩

#guard entry_manifest_template.accepts "entry_manifest"

def work_report_template : AtomTemplate where
  name := "Work Report"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "work_report"

def work_report_template_parent : ModelRelationFact :=
  ⟨work_report_template.ref.name, is_narrower_than, work_report_template.parent.name⟩

#guard work_report_template.accepts "work_report"

-- Analysis Report Template Manifest
def analysis_report_template : AtomTemplate where
  name := "Analysis Report"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "analysis_report"

def analysis_report_template_parent : ModelRelationFact :=
  ⟨analysis_report_template.ref.name, is_narrower_than, analysis_report_template.parent.name⟩

-- Spec Proposal Template Manifest
def spec_proposal_template : AtomTemplate where
  name := "Spec Proposal"
  scope := .ticket
  parent := ⟨ticket_asset_parent.source⟩
  token := "spec_proposal"

def spec_proposal_template_parent : ModelRelationFact :=
  ⟨spec_proposal_template.ref.name, is_narrower_than, spec_proposal_template.parent.name⟩

def workflow_template : AtomTemplate where
  name := "Workflow"
  scope := .project_config
  parent := project_config_atom_family.1
  token := "workflow"

def workflow_template_parent : ModelRelationFact :=
  ⟨workflow_template.ref.name, is_narrower_than, workflow_template.parent.name⟩

#guard workflow_template.accepts "workflow"

namespace Atom

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Content"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom

namespace Atom.Header

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Concern")
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Header

namespace Atom.Header.Derived

def ref_id : PropertyManifest where
  property := ⟨"Ref ID"⟩
  subject := .owned (.property Atom.Header.derived.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Derived

namespace Atom.Derived

def carrier : PropertyManifest where
  property := ⟨"Carrier"⟩
  subject := .owned (.property Atom.derived.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Derived

namespace Atom.Derived.Carrier

def file : PropertyManifest where
  property := ⟨"File"⟩
  subject := .owned (.property Atom.Derived.carrier.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Derived.Carrier

namespace Atom.Derived.Carrier.File

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Derived.Carrier.file.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Derived.Carrier.File

namespace Atom.Derived.Carrier.File

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.property Atom.Derived.Carrier.file.ref)
  after := some (Atom.Derived.Carrier.file.ref.child "Path")
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Derived.Carrier.File

-- Atom.Header.Concern Manifest
namespace Atom.Header

def concern : PropertyManifest where
  property := ⟨"Concern"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Atom ID")
  value := { cardinality := exactly 0 }

end Atom.Header

-- Atom.Header.Concern.Subject Manifest
namespace Atom.Header.Concern

def subject : PropertyManifest where
  property := ⟨"Subject"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern

-- Atom.Header.Concern.Path Manifest
namespace Atom.Header.Concern

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Subject")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern

-- Atom.Header.Concern.Relation Manifest
namespace Atom.Header.Concern

def relation : PropertyManifest where
  property := ⟨"Relation"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Path")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern

-- Header.Relations
namespace Atom.Header

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Context")
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header

-- Atom Relation Property Pattern Manifest
def atom_relation_source_path : String :=
  "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"

def atom_relation_endpoint_type (path : String) : Bool :=
  path == atom.ref.name || path == atom_relation_source_path ||
    path.startsWith (atom_relation_source_path ++ "//")

def atom_relation_pattern : PropertyPattern where
  owner := Atom.Header.relations.ref
  names := (relation_catalog.filter fun relation =>
    relation.endpoints.any fun pair =>
      pair.source.level != .model_entities &&
        (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any atom_relation_endpoint_type)).map (·.name)

def atom_relation_property (relation : Relation) (targets : Cardinality) : PropertyManifest where
  property := ⟨relation.name⟩
  subject := atom_relation_pattern.owner
  value := { format := String, cardinality := targets, authority := some relation.authority }

-- Atom.Header.Context Manifest
namespace Atom.Header

def context : PropertyManifest where
  property := ⟨"Context"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Derived")
  value := { cardinality := exactly 0 }

end Atom.Header

-- Atom.Header.Context.Template Manifest
namespace Atom.Header.Context

def template : PropertyManifest where
  property := ⟨"Template"⟩
  subject := .owned (.property Atom.Header.context.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context

namespace Atom.Header.Context

def specification : PropertyManifest where
  property := ⟨"Specification"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Template")
  value := { cardinality := exactly 0 }

end Atom.Header.Context

namespace Atom.Header.Context

def ticket : PropertyManifest where
  property := ⟨"Ticket"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Specification")
  value := { cardinality := exactly 0 }

end Atom.Header.Context

namespace Atom.Header.Context

def asset : PropertyManifest where
  property := ⟨"Asset"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Ticket")
  value := { cardinality := exactly 0 }

end Atom.Header.Context

namespace Atom.Header.Context

def project_config : PropertyManifest where
  property := ⟨"Project Config"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Asset")
  value := { cardinality := exactly 0 }

end Atom.Header.Context

namespace Atom.Header.Context.Specification

def tier : PropertyManifest where
  property := ⟨"Tier"⟩
  subject := .owned (.property Atom.Header.Context.specification.ref)
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Specification

namespace Atom.Header.Context.Specification

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Context.specification.ref)
  after := some (Atom.Header.Context.specification.ref.child "Tier")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Specification

namespace Atom.Header.Context.«Project Config»

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Context.project_config.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.«Project Config»

namespace Atom.Header.Context.Ticket

def label : PropertyManifest where
  property := ⟨"Label"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Ticket

namespace Atom.Header.Context.Ticket

def priority : PropertyManifest where
  property := ⟨"Priority"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  after := some (Atom.Header.Context.ticket.ref.child "Label")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Ticket

namespace Atom.Header.Context.Ticket

def target : PropertyManifest where
  property := ⟨"Target"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  after := some (Atom.Header.Context.ticket.ref.child "Priority")
  value := { cardinality := exactly 0 }

end Atom.Header.Context.Ticket

namespace Atom.Header.Context.Ticket.Target

def component : PropertyManifest where
  property := ⟨"Component"⟩
  subject := .owned (.property Atom.Header.Context.Ticket.target.ref)
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (value.startsWith "C" && value.length > 1 &&
        (value.drop 1).toString.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Context.Ticket.Target

namespace Atom.Header.Context.Ticket.Target

def endpoint : PropertyManifest where
  property := ⟨"Endpoint"⟩
  subject := .owned (.property Atom.Header.Context.Ticket.target.ref)
  after := some (Atom.Header.Context.Ticket.target.ref.child "Component")
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (value.startsWith "EP" && value.length > 2 &&
        (value.drop 2).toString.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Context.Ticket.Target

def atom_context_roles : List PropertyManifest :=
  [Atom.Header.Context.specification, Atom.Header.Context.ticket, Atom.Header.Context.asset,
   Atom.Header.Context.project_config]

def atom_context_role (family : AtomFamily) (is_asset : Bool) : PropertyManifest :=
  match family with
  | .spec => Atom.Header.Context.specification
  | .ticket => if is_asset then Atom.Header.Context.asset else Atom.Header.Context.ticket
  | .project_config => Atom.Header.Context.project_config

def atom_context_roles_admitted (family : AtomFamily) (is_asset : Bool) (groups : List PropertyRef) : Bool :=
  groups.all (fun group => group == (atom_context_role family is_asset).ref)

def atom_context_role_constraint : InstanceConstraint (AtomFamily × Bool × List PropertyRef) where
  name := "Use only the Atom role's Context"
  properties := [Atom.Header.family, Atom.Header.Context.template,
    Atom.Header.Context.specification, Atom.Header.Context.ticket, Atom.Header.Context.asset,
    Atom.Header.Context.project_config]
  holds := fun (family, is_asset, groups) => atom_context_roles_admitted family is_asset groups = true

def ticket_target_admitted (present component_present endpoint_present : Bool) : Bool :=
  !present || component_present || endpoint_present

def ticket_target_constraint : InstanceConstraint (Bool × Bool × Bool) where
  name := "Target requires a Component ID or Endpoint ID"
  properties := [Atom.Header.Context.Ticket.target, Atom.Header.Context.Ticket.Target.component,
    Atom.Header.Context.Ticket.Target.endpoint]
  holds := fun (present, component_present, endpoint_present) =>
    ticket_target_admitted present component_present endpoint_present = true

-- Atom.Content.Summary Manifest
namespace Atom.Content

def summary : PropertyManifest where
  property := ⟨"Summary"⟩
  subject := .owned (.property Atom.content.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Content

-- Atom.Header.State.Status Manifest
namespace Atom.Header.State

def status : PropertyManifest where
  property := ⟨"Status"⟩
  subject := .owned (.property Atom.Header.state.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, rule := some .open_list }

end Atom.Header.State

-- Atom Status Instance Manifest
namespace Atom.Header.State

structure Status where
  value : status.value.format

end Atom.Header.State

-- Status Group Manifest
-- AN-S-2125@13
namespace Atom.Header.State

inductive StatusGroup where
  | current | draft | archived | future
  deriving DecidableEq

end Atom.Header.State

-- Base Status Values Manifest
-- AN-S-2125@13
def base_atom_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("draft", .draft), ("archived", .archived)]

def reserved_custom_ticket_statuses : List String :=
  ["draft", "ready", "active", "archived", "in_progress", "complete"]

-- Specification Status Values Manifest
-- AN-S-4913@7
def specification_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("ready", .future), ("active", .current)]

-- Ticket Status Values Manifest
-- AN-S-4914@6
def ticket_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("in_queue", .current), ("in_work", .current), ("done", .current),
   ("canceled", .current), ("resolved", .current)]

-- Project Config Status Values Manifest
-- AN-S-4915@4
def project_config_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("active", .current)]

-- Atom.Header.State.Version Manifest
namespace Atom.Header.State

def version : PropertyManifest where
  property := ⟨"Version"⟩
  subject := .owned (.property Atom.Header.state.ref)
  after := some (Atom.Header.state.ref.child "Status")
  cardinality := exactly 1
  value := {
    format := Nat
    authority := some "SSOT"
    cardinality := exactly 1
    rule := some (.predicate (fun version => 1 ≤ version) (fun _ => inferInstance) (some 1))
  }

end Atom.Header.State



-- Atom Status Instance Constraint Manifest
def atom_status_groups (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List (String × Atom.Header.State.StatusGroup) :=
  base_atom_status_groups ++
    (match family with
     | .spec => specification_status_groups
     | .ticket =>
         custom_ticket_statuses.foldl (fun groups status =>
           if reserved_custom_ticket_statuses.contains status || groups.any (fun entry => entry.1 == status) then
             groups
           else groups ++ [(status, .current)]) ticket_status_groups
     | .project_config => project_config_status_groups)

def allowed_atom_statuses (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List String :=
  (atom_status_groups family custom_ticket_statuses).map Prod.fst

def current_ticket_statuses (custom_ticket_statuses : List String := []) : List String :=
  ((atom_status_groups .ticket custom_ticket_statuses).filter (fun entry => entry.2 == .current)).map Prod.fst

def atom_status_constraint (custom_ticket_statuses : List String := []) :
    InstanceConstraint (AtomFamily × String) where
  name := "Atom Status by Family"
  properties := [Atom.Header.family, Atom.Header.State.status]
  holds := fun (family, status) => status ∈ allowed_atom_statuses family custom_ticket_statuses

def spec_revision_lifecycle : LifecycleManifest where
  subject := spec_atom_family.1.name
  statuses := allowed_atom_statuses .spec
  initial_status := "draft"
  transitions := [
    ⟨"draft", "ready", .promote, true⟩,
    ⟨"ready", "active", .promote, false⟩,
    ⟨"draft", "active", .promote, true⟩,
    ⟨"active", "archived", .change_status, false⟩,
    ⟨"draft", "archived", .change_status, true⟩
  ]

inductive TicketRevisionKind where
  | task | issue | asset
  deriving DecidableEq

inductive ArchiveDescendant where
  | task (status : String) (children : List ArchiveDescendant)
  | other (children : List ArchiveDescendant)

def descendant_tasks_finished : List ArchiveDescendant → Bool
  | [] => true
  | .task status children :: siblings =>
    (status == "done" || status == "canceled" || status == "archived") &&
      descendant_tasks_finished children && descendant_tasks_finished siblings
  | .other children :: siblings => descendant_tasks_finished children && descendant_tasks_finished siblings

def check_ticket_direct_archive (kind : TicketRevisionKind) (destination : String)
    (descendants : Option (List ArchiveDescendant)) : Except String Unit := do
  if kind == .task && destination == "archived" then
    let some children := descendants | throw "Task Archive requires the complete descendant tree"
    unless descendant_tasks_finished children do
      throw "Task Archive requires every live descendant Task to be Done or Canceled"

def ticket_revision_lifecycle_for (custom_ticket_statuses : List String) : LifecycleManifest where
  subject := ticket_atom_family.1.name
  statuses := allowed_atom_statuses .ticket custom_ticket_statuses
  initial_status := "draft"
  default_promotion_status := some "in_queue"
  transitions :=
    let current := current_ticket_statuses custom_ticket_statuses
    (current.map fun target => ⟨"draft", target, .promote, false⟩) ++
      (current.flatMap fun source =>
        (current.filter (· != source)).map fun target => ⟨source, target, .change_status, false⟩) ++
      (("draft" :: current).map fun source => ⟨source, "archived", .change_status, false⟩)

def ticket_revision_lifecycle : LifecycleManifest :=
  ticket_revision_lifecycle_for []

def atom_revision_editable (group : Atom.Header.State.StatusGroup) (is_asset : Bool) : Bool :=
  group == .draft || (is_asset && group == .current)

def ticket_revision_status_applicable (kind : TicketRevisionKind) (status : String) : Bool :=
  match kind with
  | .task => status != "resolved"
  | .issue => status != "done"
  | .asset => true

def ticket_revision_kind (template : AtomTemplate) : Option TicketRevisionKind :=
  match ticket_filename_code template with
  | some "T" => some .task
  | some "I" => some .issue
  | some "A" => some .asset
  | _ => none

def ticket_template_status_applicable (template : Option AtomTemplate) (status : String) : Bool :=
  (status != "done" && status != "resolved") ||
    (template.bind ticket_revision_kind).any (fun kind => ticket_revision_status_applicable kind status)

def find_lifecycle_transition (lifecycle : LifecycleManifest) (from_status : String)
    (to_status : Option String) : Option LifecycleTransition := do
  let target ← to_status.or lifecycle.default_promotion_status
  lifecycle.transitions.find? (fun edge => edge.from_status == from_status &&
    edge.to_status == target && (to_status.isSome || edge.effect == .promote))

def find_ticket_lifecycle_transition (kind : TicketRevisionKind) (from_status : String)
    (to_status : Option String) (custom_ticket_statuses : List String := [])
    (descendants : Option (List ArchiveDescendant) := none) : Option LifecycleTransition := do
  let edge ← find_lifecycle_transition (ticket_revision_lifecycle_for custom_ticket_statuses) from_status to_status
  guard (ticket_revision_status_applicable kind edge.from_status &&
    ticket_revision_status_applicable kind edge.to_status)
  (check_ticket_direct_archive kind edge.to_status descendants).toOption
  return edge

-- Atom Template Instance Constraint Manifest
def abstract_atom_kinds : List ModelRelationFact :=
  [spec_manifest_parent, structure_manifest_parent, model_manifest_parent, entity_manifest_parent,
    ticket_atom_parent, ticket_asset_parent]

def spec_templates : List AtomTemplate :=
  [decision_template, component_manifest_template, project_manifest_template, endpoint_manifest_template,
    solution_template, policy_template, axiom_template, entry_manifest_template]

def ticket_templates : List AtomTemplate :=
  [task_template, epic_template, issue_template, question_template, bug_template, problem_template,
    opportunity_template, risk_template, work_report_template, analysis_report_template,
    spec_proposal_template]

def default_spec_template : AtomTemplate := decision_template

def AtomFamily.template_scope : AtomFamily → TemplateScope
  | .spec => .project
  | .ticket => .ticket
  | .project_config => .project_config

def atom_templates (family : AtomFamily) (model_config_templates : List AtomTemplate := []) :
    List AtomTemplate :=
  match family with
  | .spec => spec_templates
  | .ticket => ticket_templates
  | .project_config => model_config_templates

def default_atom_template (family : AtomFamily) (model_config_templates : List AtomTemplate := []) :
    Option AtomTemplate :=
  match family with
  | .spec => some default_spec_template
  | .ticket => none
  | .project_config => model_config_templates.find? (·.default)

def atom_template_catalog_valid (family : AtomFamily) (model_config_templates : List AtomTemplate := []) : Bool :=
  let templates := atom_templates family model_config_templates
  (templates.filter (·.default)).map AtomTemplate.ref ==
      ((default_atom_template family model_config_templates).toList.map AtomTemplate.ref) &&
    (templates.map AtomTemplate.ref).Nodup &&
    (templates.flatMap (fun template => template.token :: template.aliases)).Nodup &&
    templates.all (fun template => template.scope == family.template_scope &&
      !template.name.trimAscii.isEmpty && !template.token.trimAscii.isEmpty &&
      template.aliases.all (fun token => !token.trimAscii.isEmpty))

def atom_template_admitted (family : AtomFamily) (template : Option String)
    (model_config_templates : List AtomTemplate := []) : Bool :=
  match template with
  | some token => (atom_templates family model_config_templates).any (·.accepts token)
  | none => family == .project_config || (default_atom_template family model_config_templates).isSome

def atom_template_constraint (model_config_templates : List AtomTemplate := []) :
    InstanceConstraint (AtomFamily × Option String) where
  name := "Atom Template by Family"
  properties := [Atom.Header.family, Atom.Header.Context.template]
  holds := fun (family, template) => atom_template_admitted family template model_config_templates = true

-- Ticket Navigation Label Instance Constraint Manifest
def ticket_navigation_label_admitted (family : AtomFamily) (template label : Option String) : Bool :=
  match label with
  | none => true
  | some _ =>
    family == .ticket && template.any fun token =>
      ticket_templates.any fun selected =>
        selected.accepts token && (ticket_filename_code selected).any (fun code => code == "T" || code == "I")

def ticket_navigation_label_constraint : InstanceConstraint (AtomFamily × Option String × Option String) where
  name := "Navigation Label by Ticket Template"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.Context.Ticket.label]
  holds := fun (family, template, label) => ticket_navigation_label_admitted family template label = true

-- Atom Revision Identity Population Constraint Manifest

theorem tier_property_shape :
    Atom.Header.Context.Specification.tier.value.format = Int ∧
    Atom.Header.Context.Specification.tier.value.cardinality = exactly 1 := ⟨rfl, rfl⟩


theorem viewpoint_property_shape :
    Atom.Header.Context.Specification.viewpoint.value.format = String ∧
    Atom.Header.Context.Specification.viewpoint.value.cardinality = exactly 1 := ⟨rfl, rfl⟩

-- Atom Parent Relations Instance Constraint Manifest
def atom_parent_relation_cardinality : Cardinality := ⟨1, some 2⟩

def atom_parent_relations_admitted (component_id atom_id : Option String) : Bool :=
  cardinality_allows atom_parent_relation_cardinality (component_id.toList.length + atom_id.toList.length)

def atom_parent_relations_constraint : InstanceConstraint (Option String × Option String) where
  name := "expected one or two parent Relations"
  properties := [atom_relation_property is_contained_by (exactly 1), atom_relation_property is_child_of (exactly 1)]
  holds := fun (component_id, atom_id) => atom_parent_relations_admitted component_id atom_id = true

#guard !atom_parent_relations_admitted none none &&
  atom_parent_relations_admitted (some "C1") none &&
  atom_parent_relations_admitted none (some "AN-T-2") &&
  atom_parent_relations_admitted (some "C1") (some "AN-T-2")

-- Component Manifest Container Instance Constraint Manifest
def component_manifest_container_admitted (template : Option NodeRef) (component_id : Option String) : Bool :=
  component_id.isSome || ![component_manifest_template.ref, endpoint_manifest_template.ref,
    entry_manifest_template.ref, axiom_template.ref].any (template_in_branch template)

def component_manifest_container_constraint : InstanceConstraint (Option NodeRef × Option String) where
  name := "Template requires a Component container"
  properties := [Atom.Header.Context.template, atom_relation_property is_contained_by (exactly 1)]
  holds := fun (template, component_id) => component_manifest_container_admitted template component_id = true

#guard component_manifest_container_admitted (some component_manifest_template.ref) (some "C1")
#guard !component_manifest_container_admitted (some component_manifest_template.ref) none
#guard component_manifest_container_admitted (some decision_template.ref) none

structure AtomRevision where
  atom_id : String
  version : Nat
  family : AtomFamily
  status : String

def atom_revision_uniqueness : PopulationConstraint AtomRevision where
  name := "Unique Atom ID and Version"
  holds := fun revisions => (revisions.map fun revision => (revision.atom_id, revision.version)).Nodup

def atom_revision_identity_constraint_subject : ModelRelationFact :=
  ⟨atom_revision_uniqueness.name, is_constraint_for, atom_revision.ref.name⟩

def exact_revision_ref (revision : AtomRevision) : String × Nat :=
  (revision.atom_id, revision.version)

def replacement_archival_targets (edge : LifecycleTransition) (promoted : AtomRevision)
    (links : List (String × Nat)) (revisions : List AtomRevision) : Except String (List (String × Nat)) := do
  if edge.effect != .promote then return []
  let candidate := exact_revision_ref promoted
  if links.contains candidate then throw "A revision cannot replace itself"
  let relevant := revisions.filter fun revision =>
    revision.atom_id == promoted.atom_id || links.contains (exact_revision_ref revision)
  let references := relevant.map exact_revision_ref
  for ref in links do
    unless references.contains ref do
      throw s!"Missing replacement revision {ref.1}@{ref.2}"
  unless references.Nodup do throw "Ambiguous replacement revision"
  return relevant.filterMap fun revision =>
    let ref := exact_revision_ref revision
    if ref == candidate || revision.status == "archived" then none else some ref

def replacement_links_after_promotion (existing archival_targets : List (String × Nat)) :
    List (String × Nat) :=
  existing ++ archival_targets.filter (fun target => !existing.contains target)

def summary_supplies_filename (text : String) : Bool := text.toList.any Char.isAlphanum

def atom_summary_status_admitted (status : String) (summary : Option String) : Bool :=
  status == "draft" || summary.any summary_supplies_filename

def atom_summary_status_constraint : InstanceConstraint (String × Option String) where
  name := "Summary for a non-Draft revision"
  properties := [Atom.Header.State.status, Atom.Content.summary]
  holds := fun (status, summary) => atom_summary_status_admitted status summary = true

def atom_summary_consistency : PopulationConstraint (AtomRevision × Option String) where
  name := "One Summary per Atom ID"
  holds := List.Pairwise fun (left, left_summary) (right, right_summary) =>
    left.atom_id = right.atom_id →
      match left_summary, right_summary with
      | some first, some second => first = second
      | _, _ => True

def atom_summary_constraint_subject : ModelRelationFact :=
  ⟨atom_summary_consistency.name, is_constraint_for, atom_revision.ref.name⟩

example : atom_summary_consistency.holds
    [(⟨"AN-S-1", 1, .spec, "archived"⟩, some "Same"),
     (⟨"AN-S-1", 2, .spec, "active"⟩, some "Same")] := by
  simp [atom_summary_consistency, List.pairwise_cons]

example : ¬ atom_summary_consistency.holds
    [(⟨"AN-S-1", 1, .spec, "archived"⟩, some "First"),
     (⟨"AN-S-1", 2, .spec, "active"⟩, some "Second")] := by
  simp [atom_summary_consistency, List.pairwise_cons]

example : atom_summary_consistency.holds
    [(⟨"AN-S-1", 1, .spec, "draft"⟩, none),
     (⟨"AN-S-1", 2, .spec, "active"⟩, some "First"),
     (⟨"AN-S-2", 1, .spec, "active"⟩, some "Second")] := by
  simp [atom_summary_consistency, List.pairwise_cons]

-- Current Atom Population Constraint Manifest
def atom_statuses_in_uniqueness_scope (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List String :=
  match family with
  | .spec | .project_config => ["ready", "active"]
  | .ticket => current_ticket_statuses custom_ticket_statuses

def current_atom_identity_key (revision : AtomRevision) (custom_ticket_statuses : List String := []) :
    Option (AtomFamily × Option String × String) :=
  if revision.status ∈ atom_statuses_in_uniqueness_scope revision.family custom_ticket_statuses then
    some (revision.family, if revision.family == .spec then some revision.status else none, revision.atom_id)
  else
    none

def current_atom_uniqueness (custom_ticket_statuses : List String := []) : PopulationConstraint AtomRevision where
  name := "Unique Current Atom ID by Family and Group"
  holds := fun revisions => (revisions.filterMap (fun revision =>
    current_atom_identity_key revision custom_ticket_statuses)).Nodup

def current_atom_identity_constraint_subject : ModelRelationFact :=
  ⟨current_atom_uniqueness.name, is_constraint_for, atom_revision.ref.name⟩

-- Component Formal Spec References
inductive ComponentKind where
  | component | api_endpoint
  deriving DecidableEq

structure ComponentIdentity where
  kind : ComponentKind
  id : String
  deriving DecidableEq

inductive FormalSpecSection where
  | boundaries | contract | solution
  deriving DecidableEq

def FormalSpecSection.heading : FormalSpecSection → String
  | .boundaries => "Formal Boundaries"
  | .contract => "Formal Contract"
  | .solution => "Formal Solution"

inductive ComponentSpecTemplate where
  | component_manifest | endpoint_manifest | component_solution
  deriving DecidableEq

structure FormalSpecSectionRef where
  atom_id : String
  version : Nat
  «section» : FormalSpecSection
  deriving DecidableEq

structure ComponentSpecAtom where
  identity : ComponentIdentity
  template : ComponentSpecTemplate
  revision : AtomRevision
  sections : List FormalSpecSection

structure ComponentFormalSpecRefs where
  boundaries : Option FormalSpecSectionRef := none
  contract : Option FormalSpecSectionRef := none
  solution : Option FormalSpecSectionRef := none
  deriving DecidableEq

inductive FormalSpecLookupError where
  | ambiguous | missing_section
  deriving DecidableEq

private def component_spec_section_ref (identity : ComponentIdentity) (requested_section : FormalSpecSection)
    (atoms : List ComponentSpecAtom) : Except FormalSpecLookupError (Option FormalSpecSectionRef) := do
  let template := match identity.kind, requested_section with
    | .api_endpoint, .boundaries => none
    | .api_endpoint, _ => some ComponentSpecTemplate.endpoint_manifest
    | .component, .solution => some .component_solution
    | .component, _ => some .component_manifest
  let some template := template | .ok none
  match atoms.filter (fun atom => atom.identity == identity && atom.template == template &&
      atom.revision.family == .spec && atom.revision.status == "active") with
  | [] => .ok none
  | [atom] =>
    if atom.sections.contains requested_section then
      .ok (some ⟨atom.revision.atom_id, atom.revision.version, requested_section⟩)
    else
      .error .missing_section
  | _ => .error .ambiguous

def derive_formal_spec_refs (identity : ComponentIdentity) (atoms : List ComponentSpecAtom) :
    Except FormalSpecLookupError ComponentFormalSpecRefs := do
  let boundaries ← component_spec_section_ref identity .boundaries atoms
  let contract ← component_spec_section_ref identity .contract atoms
  let solution ← component_spec_section_ref identity .solution atoms
  return { boundaries, contract, solution }

def derive_component_endpoint_ids (component_id : String)
    (entries : List (ComponentIdentity × Option String)) : List String :=
  entries.filterMap fun (identity, parent) =>
    if identity.kind == .api_endpoint && parent == some component_id then some identity.id
    else none

def component_relation_pattern : PropertyPattern where
  owner := Component.relations.ref
  names := [has_formal_spec.name, has_endpoints.name]

-- Axis Manifest
def axis : Manifest where
  name := "Axis"
  parent := graph_parent.source
  parent_relation := is_contained_by
  axes := { authority := "SSOT", ontology_level := "Model" }

def axis_model_parent (axis : AxisManifest) (classifier : String) : ModelRelationFact :=
  ⟨classifier ++ "///" ++ axis.name, is_instantiation_of, classifier⟩

-- Meta Axis Manifest
def meta_axis : Manifest where
  name := "Meta Axis"
  parent := axis.parent_fact.source
  parent_relation := is_narrower_than
  axes := { authority := "SSOT", ontology_level := "Model" }

-- Obligatoriness Axis Manifest
def axis_obligatoriness : AxisManifest where
  name := "Obligatoriness"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_obligatoriness_values)
  applies_to := some [axis.parent_fact.source]

def axis_obligatoriness_parent : ModelRelationFact :=
  axis_model_parent axis_obligatoriness meta_axis.parent_fact.source

-- Graph Scope Axis Manifest
def graph_scope : AxisManifest where
  name := "Graph Scope"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ["Model", "Structure"])

def graph_scope_parent : ModelRelationFact :=
  axis_model_parent graph_scope axis.parent_fact.source

def instance_endpoint_domain (parents : Std.HashMap String (String × String))
    (template_domain : String → Option InstanceDomain) (classifier : String) : InstanceDomain := Id.run do
  let mut current := classifier
  let mut inherits_family := true
  for _ in [:parents.size + 1] do
    let some (parent, relation) := parents[current]? | return .generic
    if current == realization.ref.name then return .realization
    if inherits_family then
      if let some domain := template_domain current then return domain
      if current == spec_atom_family.1.name then return .spec
      if current == ticket_atom_family.1.name then return .ticket
    unless [is_narrower_than.name, is_contained_by.name, is_child_of.name].contains relation do
      return .generic
    inherits_family := inherits_family && relation == is_narrower_than.name
    current := parent
  return .generic

-- Source Domain Axis Manifest
def source_domain_axis : AxisManifest where
  name := "Source Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.source.axis_subject]

def source_domain_parent : ModelRelationFact :=
  axis_model_parent source_domain_axis axis.parent_fact.source

-- Target Domain Axis Manifest
def target_domain_axis : AxisManifest where
  name := "Target Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.target.axis_subject]

def target_domain_parent : ModelRelationFact :=
  axis_model_parent target_domain_axis axis.parent_fact.source

-- Authority Axis Manifest
def authority_axis : AxisManifest where
  name := "Authority"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list authority_values)

def authority_parent : ModelRelationFact :=
  axis_model_parent authority_axis axis.parent_fact.source

-- Viewpoint Axis Manifest
def ontology_viewpoints : List String := ["ONT", "ONT/CONTINUANT", "ONT/OCCURRENT", "ONT/CONT", "ONT/OCCU"]

def viewpoint_axis : AxisManifest where
  name := "Viewpoint"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ([
    "SPEC",
    "SPEC//DES",
    "SPEC//DES//DOM",
    "SPEC//DES//DOM//CONTINUANT",
    "SPEC//DES//DOM//OCCURRENT",
    "SPEC//DES//IO",
    "SPEC//DES//IO//INBOUND",
    "SPEC//DES//IO//INBOUND//Inbound DTA",
    "SPEC//DES//IO//INBOUND//Public API",
    "SPEC//DES//IO//INBOUND//UI",
    "SPEC//DES//IO//INBOUND//UI//UX",
    "SPEC//DES//IO//INBOUND//UI//VIZ",
    "SPEC//DES//IO//OUTBOUND",
    "SPEC//DES//IO//OUTBOUND//Consumed API",
    "SPEC//DES//IO//OUTBOUND//Outbound DTA",
    "SPEC//SWE",
    "SPEC//SWE//DevOps",
    "SPEC//SWE//QA",
    "SPEC//SWE//SWD",
    "SPEC//SWE//SWD//DBT",
    "SPEC//SWE//SWD//Internal API",
    "SPEC//SWE//SWD//Internal API//IPC",
    "SPEC//SWE//SWD//SWA",
    "SPEC//SWE//SWD//SWCS",
    "SPEC//SYS"
  ] ++ ontology_viewpoints))
  applies_to := some [spec_atom_parent.source, project_config_atom_parent.source]

def viewpoint_parent : ModelRelationFact :=
  axis_model_parent viewpoint_axis axis.parent_fact.source

structure ViewpointBranch where
  root : String
  aliases : List String
  deriving DecidableEq, Repr

def ontology_viewpoint_branch : ViewpointBranch := ⟨"ONT", ["DOM", "SPEC//DES//DOM"]⟩
def continuant_viewpoint_branch : ViewpointBranch :=
  ⟨"ONT/CONTINUANT", ["ONT/CONT", "DOM/CONT", "SPEC//DES//DOM//CONTINUANT"]⟩
def occurrent_viewpoint_branch : ViewpointBranch :=
  ⟨"ONT/OCCURRENT", ["ONT/OCCU", "DOM/OCCU", "SPEC//DES//DOM//OCCURRENT"]⟩
def structure_viewpoint_branch : ViewpointBranch := ⟨"SWE", ["SPEC//SWE"]⟩

private def viewpoint_parts (path : String) : List String :=
  (path.replace "//" "/").splitOn "/"

def ViewpointBranch.admits (branch : ViewpointBranch) (viewpoint : String) : Bool :=
  let roots := (branch.root :: branch.aliases).map viewpoint_parts
  let path := viewpoint_parts viewpoint
  let declared := match (show Option (ValueRule String) from viewpoint_axis.value.rule) with
    | some (.closed_list values) => values.map viewpoint_parts
    | _ => []
  roots.any fun root =>
    let suffix := path.drop root.length
    root.isPrefixOf path &&
      roots.any (fun candidate => declared.contains (candidate ++ suffix))

def atom_context_viewpoint (family : AtomFamily) : PropertyManifest :=
  if family == .project_config then Atom.Header.Context.«Project Config».viewpoint
  else Atom.Header.Context.Specification.viewpoint

def spec_tier_admitted (family : AtomFamily) (template : Option NodeRef) (tier : Option Int) : Bool :=
  if family != .spec then tier.isNone
  else if template_in_branch template component_manifest_template.ref then tier == some 1
  else if template_in_branch template solution_template.ref || template_in_branch template axiom_template.ref then
    tier == some 0
  else tier.isSome

def spec_viewpoint_admitted (family : AtomFamily) (template : Option NodeRef) (viewpoint : Option String) : Bool :=
  if family == .project_config then viewpoint.all ontology_viewpoint_branch.admits
  else if family != .spec then viewpoint.isNone
  else if template_in_branch template ⟨structure_manifest_parent.source⟩ then
    viewpoint.any structure_viewpoint_branch.admits
  else if template_in_branch template axiom_template.ref || template_in_branch template entry_manifest_template.ref then
    viewpoint.all (· == "SPEC")
  else true

def spec_header_metadata_admitted (family : AtomFamily) (template : Option NodeRef)
    (tier : Option Int) (viewpoint : Option String) : Bool :=
  spec_tier_admitted family template tier && spec_viewpoint_admitted family template viewpoint

def spec_header_metadata_constraint :
    InstanceConstraint (AtomFamily × Option NodeRef × Option Int × Option String) where
  name := "Specification Tier and Viewpoint"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.Context.Specification.tier,
    Atom.Header.Context.Specification.viewpoint, Atom.Header.Context.«Project Config».viewpoint]
  holds := fun (family, template, tier, viewpoint) => spec_header_metadata_admitted family template tier viewpoint = true

#guard spec_header_metadata_admitted .spec (some axiom_template.ref) (some 0) (some "SPEC")
#guard !spec_header_metadata_admitted .spec (some axiom_template.ref) (some 1) (some "SPEC")
#guard !spec_header_metadata_admitted .spec (some entry_manifest_template.ref) (some 2) (some "DES")
#guard !spec_header_metadata_admitted .ticket none (some 1) none

-- Temporality Axis Manifest
def temporality_axis : AxisManifest where
  name := "Temporality"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Continuant", "Occurrent"])
  applies_to := some ["Graph/Node", "Actor"]

def temporality_parent : ModelRelationFact :=
  axis_model_parent temporality_axis axis.parent_fact.source

-- Control Flow Axis Manifest
def control_flow_axis : AxisManifest where
  name := "Control Flow"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Declarative", "Imperative"])
  applies_to := some ["Graph/Node"]

def control_flow_parent : ModelRelationFact :=
  axis_model_parent control_flow_axis axis.parent_fact.source

-- Perspective Axis Manifest
def perspective_axis : AxisManifest where
  name := "Perspective"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["To Be", "As Is", "Recorded"])
  applies_to := some ["Graph/Node"]

def perspective_parent : ModelRelationFact :=
  axis_model_parent perspective_axis axis.parent_fact.source

-- Functional Axis Manifest
def functional_axis : AxisManifest where
  name := "Functional"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def functional_parent : ModelRelationFact :=
  axis_model_parent functional_axis axis.parent_fact.source

-- Transitive Axis Manifest
def transitive_axis : AxisManifest where
  name := "Transitive"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def transitive_parent : ModelRelationFact :=
  axis_model_parent transitive_axis axis.parent_fact.source

#guard (atom_relation_pattern.names.contains is_blocked_by.name &&
  atom_relation_pattern.names.contains blocks.source.name &&
  atom_relation_pattern.names.contains is_contained_by.name &&
  !atom_relation_pattern.names.contains contains.source.name &&
  atom_relation_pattern.names.contains is_child_of.name &&
  atom_relation_pattern.names.contains is_parent_of.source.name &&
  !atom_relation_pattern.names.contains imports.name &&
  !atom_relation_pattern.names.contains "UNKNOWN_RELATION")

#guard (decide atom_relation_pattern.names.Nodup)

example : Atom.Header.State.version.ref.path = ["Header", "State", "Version"] := by decide

example : component_property_relations.map
    (fun fact => (fact.source, fact.relation.name, fact.target)) = [
    ("ID", "IS_PROPERTY_OF", "Component"),
    ("Name", "IS_PROPERTY_OF", "Component"),
    ("Parent", "IS_PROPERTY_OF", "Component"),
    ("Parameters", "IS_PROPERTY_OF", "Component"),
    ("Relations", "IS_PROPERTY_OF", "Component")
  ] := rfl

example : (api_endpoint_parent.source, api_endpoint_parent.relation.name,
    api_endpoint_parent.target) = ("API Endpoint", "IS_NARROWER_THAN", "Component") := rfl

private def declared_atom_roots : List AtomRootProperty :=
  [Atom.header, Atom.content, Atom.derived].map atom_root_property

#guard (atom_validation.check (atom.properties, declared_atom_roots)).isNone

#guard atom_validation.check (atom.properties ++ ["Extra Root"], declared_atom_roots) ==
  some "Atom roots must be authored Header and Content, with optional Derived"

#guard atom_validation.check (atom.properties, [
  atom_root_property Atom.header,
  { atom_root_property Atom.content with occurrences := ⟨0, some 1⟩ },
  atom_root_property Atom.derived]) == some "Atom root Properties must each occur exactly once"

example : Atom.Header.relations.after = some ⟨some atom.ref, ["Header", "Context"]⟩ := rfl

example : Atom.Header.state.after = some Atom.Header.relations.ref := rfl

example : Anechoic.RelationModel.is_blocked_by.endpoints.map (·.target.reference_form) =
    [some "base_atom_id"] := rfl

example : Anechoic.RelationModel.is_blocked_by.endpoints.map
    (fun pair => (pair.source.allowed_types, pair.target.allowed_types)) =
  [([ticket_atom_parent.source], [ticket_atom_parent.source])] := rfl


example : [graph_parent, actor_parent, carrier_parent, filesystem_parent, file_parent,
    folder_parent, database_parent, database_record_parent, anechoic_lean_edsl_parent,
    node_parent, relation_parent, property_parent, axis.parent_fact,
    meta_axis.parent_fact, axis_obligatoriness_parent, graph_scope_parent, authority_parent,
    viewpoint_parent, temporality_parent, control_flow_parent,
    perspective_parent, functional_parent, transitive_parent].map
    (fun fact => (fact.source, fact.relation.name, fact.target)) = [
    ("Graph", "IS_CONTAINED_BY", "Model"),
    ("Actor", "IS_CONTAINED_BY", "Model"),
    ("Carrier", "IS_CONTAINED_BY", "Model"),
    ("Carrier/Filesystem", "IS_CONTAINED_BY", "Carrier"),
    ("Carrier/Filesystem/File", "IS_CONTAINED_BY", "Carrier/Filesystem"),
    ("Carrier/Filesystem/Folder", "IS_CONTAINED_BY", "Carrier/Filesystem"),
    ("Carrier/Database", "IS_CONTAINED_BY", "Carrier"),
    ("Carrier/Database/Database Record", "IS_CONTAINED_BY", "Carrier/Database"),
    ("Model/Anechoic Lean eDSL", "IS_CONTAINED_BY", "Model"),
    ("Graph/Node", "IS_CONTAINED_BY", "Graph"),
    ("Graph/Relation", "IS_CONTAINED_BY", "Graph"),
    ("Property", "IS_CONTAINED_BY", "Graph"),
    ("Graph/Axis", "IS_CONTAINED_BY", "Graph"),
    ("Graph/Axis//Meta Axis", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Meta Axis///Obligatoriness", "IS_INSTANTIATION_OF", "Graph/Axis//Meta Axis"),
    ("Graph/Axis///Graph Scope", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Authority", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Viewpoint", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Temporality", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Control Flow", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Perspective", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Functional", "IS_INSTANTIATION_OF", "Graph/Axis"),
    ("Graph/Axis///Transitive", "IS_INSTANTIATION_OF", "Graph/Axis")
  ] := rfl

example : is_contained_by.endpoints = [
    ⟨{ level := .instances, allowed_types := [atom.ref.name] },
      { level := .instances, allowed_types := [component.ref.name] }⟩,
    ⟨{ level := .instances, allowed_types := [package.ref.name] },
      { level := .instances, allowed_types := [component.ref.name] }⟩] := rfl

example : is_child_of.endpoints = [atom, component, package].map (fun node =>
    let endpoint := { level := .instances, allowed_types := [node.ref.name] : Endpoint }
    ⟨endpoint, endpoint⟩) := rfl

example : has_axis_value.endpoints.any (fun pair =>
    pair.source.allowed_types.contains actor_parent.source) = true := by decide

example : has_axis_value.endpoints.any (fun pair =>
    pair.source.allowed_types.contains "Graph/Node//Actor") = false := by decide

example : viewpoint_axis.name = "Viewpoint" := rfl

example : (match (show Option (ValueRule String) from viewpoint_axis.value.rule) with
  | some (.closed_list values) =>
      decide values.Nodup && values.contains "SPEC//DES//DOM" &&
        ontology_viewpoints.all values.contains && !values.contains "SSOT"
  | _ => false) = true := by decide

example : authority_axis.name = "Authority" := rfl

example : authority_axis.value.format = String := rfl

example : authority_axis.value.rule = some (.closed_list ["SSOT", "Derived"]) := rfl

example : graph_scope.value.rule = some (.closed_list ["Model", "Structure"]) := rfl

example : axis_obligatoriness.value.rule = some (.closed_list ["Mandatory", "Optional"]) := rfl

example : [axis_obligatoriness, authority_axis, graph_scope, viewpoint_axis].map AxisManifest.cardinality =
    List.replicate 4 (exactly 1) := rfl

example : [temporality_axis, control_flow_axis, perspective_axis, functional_axis, transitive_axis].map
    AxisManifest.cardinality = List.replicate 5 ⟨0, some 1⟩ := rfl

example : cardinality_allows Atom.header.cardinality 0 = false ∧
    cardinality_allows Atom.header.cardinality 1 = true ∧
    cardinality_allows Atom.header.cardinality 2 = false := by decide

example : cardinality_allows Atom.content.cardinality 0 = false ∧
    cardinality_allows Atom.content.cardinality 1 = true ∧
    cardinality_allows Atom.content.cardinality 2 = false := by decide

example : cardinality_allows Atom.header.value.cardinality 0 = true ∧
    cardinality_allows Atom.header.value.cardinality 1 = false := by decide

example : cardinality_allows Atom.content.value.cardinality 0 = true ∧
    cardinality_allows Atom.content.value.cardinality 1 = false := by decide

example : (operator_parent.relation.name, operator_parent.target) = ("IS_NARROWER_THAN", "Actor") := rfl
example : (ai_agent_parent.relation.name, ai_agent_parent.target) = ("IS_NARROWER_THAN", "Actor") := rfl

example : Atom.Header.State.status.value.format = String := rfl

example : Atom.Header.State.status.value.cardinality = exactly 1 := rfl

example : ({ value := "active" } : Atom.Header.State.Status).value = "active" := rfl

example : specification_status_groups = [("ready", .future), ("active", .current)] := rfl

example : atom_status_constraint.holds (.project_config, "active") := by
  change "active" ∈ allowed_atom_statuses .project_config
  decide

example : ¬ atom_status_constraint.holds (.project_config, "ready") := by
  change "ready" ∉ allowed_atom_statuses .project_config
  decide

example : ("needs_review", Atom.Header.State.StatusGroup.current) ∈ atom_status_groups .ticket ["needs_review"] := by
  decide

example : "ready" ∉ allowed_atom_statuses .ticket ["ready"] := by
  decide

example : ¬ atom_status_constraint.holds (.spec, "in_queue") := by
  change "in_queue" ∉ allowed_atom_statuses .spec
  decide

theorem atom_header_context_label_shape :
    (Atom.Header.Context.Ticket.label.cardinality, Atom.Header.Context.Ticket.label.value.cardinality) =
      (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Context.Ticket.label.value.format = String := ⟨rfl, rfl⟩

#guard ticket_navigation_label_admitted .ticket (some task_template.token) (some "Subtask")
#guard ticket_navigation_label_admitted .ticket (some epic_template.token) (some "Subepic")
#guard ticket_navigation_label_admitted .ticket (some issue_template.token) (some "Follow-up")
#guard !ticket_navigation_label_admitted .ticket (some work_report_template.token) (some "Subtask")
#guard ticket_navigation_label_admitted .ticket (some task_template.token) none

#guard atom_template_catalog_valid .spec && atom_template_catalog_valid .ticket

example : atom_template_constraint.holds (.ticket, some "task") := rfl

example : atom_template_constraint.holds (.ticket, some "issue") := rfl

example : ¬ atom_template_constraint.holds (.ticket, none) := by
  change ¬ (atom_template_admitted .ticket none = true)
  decide

example : atom_template_constraint.holds (.spec, none) := rfl

example : ¬ atom_template_constraint.holds (.spec, some "task") := by
  change ¬ (atom_template_admitted .spec (some "task") = true)
  decide

example : atom_template_constraint.holds (.project_config, none) := rfl

example : ¬ atom_template_constraint.holds (.project_config, some "task") := by
  change ¬ (atom_template_admitted .project_config (some "task") = true)
  decide

private def sample_revision (family : AtomFamily) (status : String) (version : Nat) :
    AtomRevision := ⟨"AN-EXAMPLE-7", version, family, status⟩

example : current_atom_uniqueness.holds
    [sample_revision .spec "active" 1, sample_revision .spec "ready" 2] := by
  change ([sample_revision .spec "active" 1, sample_revision .spec "ready" 2].filterMap
    (fun revision => current_atom_identity_key revision)).Nodup
  decide

example : ¬ current_atom_uniqueness.holds
    [sample_revision .spec "ready" 1, sample_revision .spec "ready" 2] := by
  change ¬ ([sample_revision .spec "ready" 1, sample_revision .spec "ready" 2].filterMap
    (fun revision => current_atom_identity_key revision)).Nodup
  decide

example : ¬ current_atom_uniqueness.holds
    [sample_revision .ticket "in_queue" 1, sample_revision .ticket "done" 2] := by
  change ¬ ([sample_revision .ticket "in_queue" 1, sample_revision .ticket "done" 2].filterMap
    (fun revision => current_atom_identity_key revision)).Nodup
  decide

example : ¬ current_atom_uniqueness.holds
    [sample_revision .project_config "ready" 1, sample_revision .project_config "active" 2] := by
  change ¬ ([sample_revision .project_config "ready" 1, sample_revision .project_config "active" 2].filterMap
    (fun revision => current_atom_identity_key revision)).Nodup
  decide

example : ¬ atom_revision_uniqueness.holds
    [sample_revision .spec "draft" 1, sample_revision .spec "archived" 1] := by
  change ¬ ([sample_revision .spec "draft" 1, sample_revision .spec "archived" 1].map
    (fun revision => (revision.atom_id, revision.version))).Nodup
  decide

private def sample_component_manifest : ComponentSpecAtom :=
  ⟨⟨.component, "C1"⟩, .component_manifest, ⟨"AN-S-100", 3, .spec, "active"⟩,
    [.boundaries, .contract]⟩

private def sample_component_solution : ComponentSpecAtom :=
  ⟨⟨.component, "C1"⟩, .component_solution, ⟨"AN-S-101", 2, .spec, "active"⟩, [.solution]⟩

private def sample_endpoint_manifest : ComponentSpecAtom :=
  ⟨⟨.api_endpoint, "EP1"⟩, .endpoint_manifest, ⟨"AN-S-102", 4, .spec, "active"⟩,
    [.contract, .solution]⟩

example : derive_formal_spec_refs ⟨.component, "C1"⟩
    [{ sample_component_manifest with revision := ⟨"AN-S-100", 4, .spec, "ready"⟩ },
      sample_component_manifest, sample_component_solution, sample_endpoint_manifest] =
    .ok { boundaries := some ⟨"AN-S-100", 3, .boundaries⟩
          contract := some ⟨"AN-S-100", 3, .contract⟩
          solution := some ⟨"AN-S-101", 2, .solution⟩ } := rfl

example : derive_formal_spec_refs ⟨.api_endpoint, "EP1"⟩
    [sample_component_manifest, sample_component_solution, sample_endpoint_manifest] =
    .ok { contract := some ⟨"AN-S-102", 4, .contract⟩
          solution := some ⟨"AN-S-102", 4, .solution⟩ } := rfl

example : derive_formal_spec_refs ⟨.component, "C2"⟩
    [sample_component_manifest] = .ok {} := rfl

example : derive_formal_spec_refs ⟨.component, "C1"⟩
    [sample_component_manifest, sample_component_manifest] = .error .ambiguous := rfl

example : derive_formal_spec_refs ⟨.component, "C1"⟩
    [{ sample_component_manifest with sections := [.boundaries] }] =
    .error .missing_section := rfl

example : derive_formal_spec_refs ⟨.component, "C1"⟩
    [{ sample_component_manifest with revision := ⟨"AN-T-100", 3, .ticket, "active"⟩ }] =
    .ok {} := rfl

example : ¬ (axis_assignment_validation axis_obligatoriness).check none := by
  change "Mandatory" ≠ "Optional"
  decide

example : ¬ (property_values_validation Atom.Header.State.version).check [(0 : Nat)] := by
  intro accepted
  have zero := accepted.2 (0 : Nat) (by simp)
  change 1 ≤ (0 : Nat) at zero
  omega


theorem graph_parent_is_direct :
    (graph_parent.relation.name, graph_parent.target) =
    (is_contained_by.name, anechoic_model.address) := rfl

theorem ai_agent_parent_is_direct :
    (ai_agent_parent.relation.name, ai_agent_parent.target) =
    (is_narrower_than.name, actor_parent.source) := rfl

theorem operator_parent_is_direct :
    (operator_parent.relation.name, operator_parent.target) =
    (is_narrower_than.name, actor_parent.source) := rfl

theorem carrier_parent_is_direct :
    (carrier_parent.relation.name, carrier_parent.target) =
    (is_contained_by.name, anechoic_model.address) := rfl

theorem filesystem_parent_is_direct :
    (filesystem_parent.relation.name, filesystem_parent.target) =
    (is_contained_by.name, carrier_parent.source) := rfl

theorem file_parent_is_direct :
    (file_parent.relation.name, file_parent.target) =
    (is_contained_by.name, filesystem_parent.source) := rfl

theorem folder_parent_is_direct :
    (folder_parent.relation.name, folder_parent.target) =
    (is_contained_by.name, filesystem_parent.source) := rfl

theorem database_parent_is_direct :
    (database_parent.relation.name, database_parent.target) =
    (is_contained_by.name, carrier_parent.source) := rfl

theorem database_record_parent_is_direct :
    (database_record_parent.relation.name, database_record_parent.target) =
    (is_contained_by.name, database_parent.source) := rfl

theorem anechoic_lean_edsl_parent_is_direct :
    (anechoic_lean_edsl_parent.relation.name, anechoic_lean_edsl_parent.target) =
    (is_contained_by.name, anechoic_model.address) := rfl

theorem meta_axis_has_model_parent :
    meta_axis.parent = axis.parent_fact.source ∧
    meta_axis.parent_relation.name = is_narrower_than.name ∧
    meta_axis.axes.ontology_level = "Model" := ⟨rfl, rfl, rfl⟩

theorem spec_atom_binding_valid :
    (spec_atom_parent.relation.name, spec_atom_parent.target) =
      (is_narrower_than.name, atom.ref.name) ∧
    spec_atom_family = (⟨spec_atom_parent.source⟩, .spec) := ⟨rfl, rfl⟩

theorem ticket_atom_binding_valid :
    (ticket_atom_parent.relation.name, ticket_atom_parent.target) =
      (is_narrower_than.name, atom.ref.name) ∧
    ticket_atom_family = (⟨ticket_atom_parent.source⟩, .ticket) := ⟨rfl, rfl⟩

theorem project_config_atom_binding_valid :
    (project_config_atom_parent.relation.name, project_config_atom_parent.target) =
      (is_narrower_than.name, atom.ref.name) ∧
    project_config_atom_family = (⟨project_config_atom_parent.source⟩, .project_config) := ⟨rfl, rfl⟩

theorem atom_header_cardinalities :
    (Atom.header.cardinality, Atom.header.value.cardinality) =
    (exactly 1, exactly 0) := rfl

theorem atom_content_cardinalities :
    (Atom.content.cardinality, Atom.content.value.cardinality) =
    (exactly 1, exactly 0) := rfl

theorem atom_header_state_cardinalities :
    (Atom.Header.state.cardinality, Atom.Header.state.value.cardinality) =
    (exactly 1, exactly 0) := rfl

theorem atom_state_follows_relations : Atom.Header.state.after = some Atom.Header.relations.ref := rfl

theorem atom_header_concern_cardinalities :
    (Atom.Header.concern.cardinality, Atom.Header.concern.value.cardinality) =
    (⟨0, some 1⟩, exactly 0) := rfl

theorem atom_header_context_cardinalities :
    (Atom.Header.context.cardinality, Atom.Header.context.value.cardinality) =
    (⟨0, some 1⟩, exactly 0) := rfl

theorem atom_relations_cardinalities :
    (Atom.Header.relations.cardinality, Atom.Header.relations.value.cardinality) =
    (exactly 1, exactly 0) := rfl

theorem atom_relations_follow_context : Atom.Header.relations.after = some Atom.Header.context.ref := rfl

theorem atom_content_summary_shape :
    (Atom.Content.summary.cardinality, Atom.Content.summary.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Content.summary.value.format = String := ⟨rfl, rfl⟩

theorem atom_header_atom_family_shape :
    (Atom.Header.family.cardinality, Atom.Header.family.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.family.value.format = AtomFamily := ⟨rfl, rfl⟩

theorem atom_families_are_closed :
    Atom.Header.family.value.rule = some (.closed_list [.spec, .ticket, .project_config]) := rfl

theorem atom_header_atom_id_shape :
    (Atom.Header.id.cardinality, Atom.Header.id.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.id.value.format = String := ⟨rfl, rfl⟩

theorem atom_id_is_identity : Atom.Header.id.ref = atom_identity := rfl

theorem atom_header_concern_path_shape :
    (Atom.Header.Concern.path.cardinality, Atom.Header.Concern.path.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Concern.path.value.format = String := ⟨rfl, rfl⟩

theorem atom_header_concern_relation_shape :
    (Atom.Header.Concern.relation.cardinality, Atom.Header.Concern.relation.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Concern.relation.value.format = String := ⟨rfl, rfl⟩

theorem atom_header_concern_subject_shape :
    (Atom.Header.Concern.subject.cardinality, Atom.Header.Concern.subject.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Concern.subject.value.format = String := ⟨rfl, rfl⟩

theorem atom_header_context_template_shape :
    (Atom.Header.Context.template.cardinality, Atom.Header.Context.template.value.cardinality) = (⟨0, some 1⟩, exactly 1) ∧
    Atom.Header.Context.template.value.format = String := ⟨rfl, rfl⟩

theorem atom_header_state_status_shape :
    (Atom.Header.State.status.cardinality, Atom.Header.State.status.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.State.status.value.format = String := ⟨rfl, rfl⟩

theorem atom_status_accepts_declared_values : Atom.Header.State.status.value.rule = some .open_list := rfl

theorem atom_header_state_version_shape :
    (Atom.Header.State.version.cardinality, Atom.Header.State.version.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.State.version.value.format = Nat := ⟨rfl, rfl⟩

theorem atom_version_admits_one : (property_values_validation Atom.Header.State.version).check [(1 : Nat)] := by
  constructor
  · rfl
  · intro value member
    have same : value = (1 : Nat) := List.mem_singleton.mp member
    subst value
    exact Nat.le_refl 1

theorem atom_version_refuses_zero :
    ¬ (property_values_validation Atom.Header.State.version).check [(0 : Nat)] := by
  intro accepted
  have zero := accepted.2 (0 : Nat) (by simp)
  change 1 ≤ (0 : Nat) at zero
  omega

theorem axis_obligatoriness_closed_values : axis_obligatoriness.value.rule = some (.closed_list ["Mandatory", "Optional"]) := rfl

theorem axis_obligatoriness_assignment_presence : ¬ (axis_assignment_validation axis_obligatoriness).check none := by
  change "Mandatory" ≠ "Optional"
  decide

theorem authority_axis_closed_values : authority_axis.value.rule = some (.closed_list ["SSOT", "Derived"]) := rfl

theorem authority_axis_assignment_presence : ¬ (axis_assignment_validation authority_axis).check none := by
  change "Mandatory" ≠ "Optional"
  decide

theorem authority_axis_refuses_unknown_value :
    ¬ (axis_assignment_validation authority_axis).check (some "Local") := by
  change "Local" ∉ ["SSOT", "Derived"]
  decide

theorem graph_scope_closed_values : graph_scope.value.rule = some (.closed_list ["Model", "Structure"]) := rfl

theorem graph_scope_assignment_presence : ¬ (axis_assignment_validation graph_scope).check none := by
  change "Mandatory" ≠ "Optional"
  decide

theorem viewpoint_axis_assignment_presence : ¬ (axis_assignment_validation viewpoint_axis).check none := by
  change "Mandatory" ≠ "Optional"
  decide

theorem viewpoint_axis_admits_domain_and_refuses_authority :
    (axis_assignment_validation viewpoint_axis).check (some "SPEC//DES//DOM") ∧
    ¬ (axis_assignment_validation viewpoint_axis).check (some "SSOT") := by
  let values : List String :=
    match (show Option (ValueRule String) from viewpoint_axis.rule) with
    | some (.closed_list values) => values
    | _ => []
  change "SPEC//DES//DOM" ∈ values ∧ "SSOT" ∉ values
  decide

theorem temporality_axis_closed_values : temporality_axis.value.rule = some (.closed_list ["Continuant", "Occurrent"]) := rfl

theorem temporality_axis_assignment_presence : (axis_assignment_validation temporality_axis).check none := rfl

theorem control_flow_axis_closed_values : control_flow_axis.value.rule = some (.closed_list ["Declarative", "Imperative"]) := rfl

theorem control_flow_axis_assignment_presence : (axis_assignment_validation control_flow_axis).check none := rfl

theorem perspective_axis_closed_values : perspective_axis.value.rule = some (.closed_list ["To Be", "As Is", "Recorded"]) := rfl

theorem perspective_axis_assignment_presence : (axis_assignment_validation perspective_axis).check none := rfl

theorem functional_axis_closed_values : functional_axis.value.rule = some (.closed_list ["yes", "no"]) := rfl

theorem functional_axis_assignment_presence : (axis_assignment_validation functional_axis).check none := rfl

theorem transitive_axis_closed_values : transitive_axis.value.rule = some (.closed_list ["yes", "no"]) := rfl

theorem transitive_axis_assignment_presence : (axis_assignment_validation transitive_axis).check none := rfl

theorem atom_family_markers_are_distinct :
    ([AtomFamily.spec, .ticket, .project_config].map AtomFamily.marker).Nodup := by decide

theorem status_instance_keeps_value :
    ∀ value : String, ({ value := value } : Atom.Header.State.Status).value = value := fun _ => rfl

theorem status_groups_are_distinct :
    ([.current, .draft, .archived, .future] : List Atom.Header.State.StatusGroup).Nodup := by decide

theorem base_atom_status_groups_assign_each_status_once : (base_atom_status_groups.map Prod.fst).Nodup := by decide

theorem base_statuses_exhaust_base_groups :
    base_atom_status_groups = [("draft", .draft), ("archived", .archived)] := rfl

theorem project_config_status_groups_assign_each_status_once : (project_config_status_groups.map Prod.fst).Nodup := by decide

theorem project_config_adds_only_active :
    project_config_status_groups = [("active", .current)] := rfl

theorem ticket_status_groups_assign_each_status_once : (ticket_status_groups.map Prod.fst).Nodup := by decide

theorem ticket_queue_and_work_are_current :
    [("in_queue", Atom.Header.State.StatusGroup.current), ("in_work", .current)].all
      ticket_status_groups.contains = true := by decide

theorem node_parent_is_graph :
    (node_parent.relation.name, node_parent.target) = (is_contained_by.name, graph.name) := rfl

structure ManifestValidationRule where
  kind : Lean.Name
  scope : TemplateScope
  validator : Lean.Name

def manifest_validation_pattern : PatternManifest ManifestValidationRule where
  name := "Manifest Validation"
  rules := [
    ⟨``Manifest, .model, ``manifest_validation⟩,
    ⟨``PatternManifest, .model, ``pattern_manifest_validation⟩,
    ⟨``Model, .model, ``model_manifest_validation⟩,
    ⟨``ProjectModel, .model, ``project_model_manifest_validation⟩,
    ⟨``Project, .project, ``project_manifest_validation⟩,
    ⟨``Graph, .model, ``graph_manifest_validation⟩,
    ⟨``Node, .model, ``node_manifest_validation⟩,
    ⟨``PropertyManifest, .model, ``property_declaration_validation⟩,
    ⟨``AxisManifest, .model, ``axis_manifest_validation⟩,
    ⟨``InstanceConstraint, .model, ``instance_constraint_validation⟩,
    ⟨``PopulationConstraint, .model, ``population_constraint_validation⟩,
    ⟨``LifecycleManifest, .model, ``lifecycle_manifest_validation⟩,
    ⟨``PropertyPattern, .model, ``property_pattern_validation⟩,
    ⟨``AllowedValue, .model, ``allowed_value_validation⟩,
    ⟨``Relation, .model, ``relation_manifest_validation⟩,
    ⟨``RelationCounterpart, .model, ``counterpart_manifest_validation⟩
  ]

def manifest_validation_rules_issue (rules : List ManifestValidationRule) : Option String :=
  Validation.require (decide (rules.map (·.kind)).Nodup)
    "Each Manifest template must have exactly one validator" <|>
  Validation.require (rules.all fun rule => !rule.kind.isAnonymous && !rule.validator.isAnonymous)
    "Each rule must name a Manifest template and its validator" <|>
  Validation.require (rules.all fun rule => rule.scope == (if rule.kind == ``Project then .project else .model))
    "A Manifest template must have its declared Model or Project scope"

#guard (manifest_validation_rules_issue manifest_validation_pattern.rules).isNone

end Anechoic.Model
