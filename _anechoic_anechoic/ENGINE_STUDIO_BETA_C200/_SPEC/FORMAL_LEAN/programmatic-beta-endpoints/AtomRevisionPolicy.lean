import project.anechoic_model
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_atom_id_declaration

namespace Anechoic.Programmatic.Endpoint.AtomPolicy

open Anechoic.Programmatic.Model

inductive SourceSelector where
  | active (atomId : String) | nonDraft (ref : AtomRef) | draft (ref : AtomRef)
  deriving DecidableEq, Repr

def validVersion (version : Nat) : Bool :=
  ontologyVersionAdmitted version && version <= 18446744073709551615

def validAtomRevisionRef (reference : String) : Bool :=
  match reference.splitOn "@" with
  | [id, digits] =>
    let validId := match Anechoic.Model.Atom.Header.Identity.id.value.rule with
      | some (.predicate accepts decision _) => @decide (accepts id) (decision id)
      | _ => false
    validId && (digits.toNat?).any (fun version => validVersion version && toString version == digits)
  | _ => false

def selectOne (choose : Revision → Bool) (revisions : List Revision) : Option Revision :=
  match revisions.filter choose with
  | [revision] => some revision
  | _ => none

def selectAuthoringSource (selector : SourceSelector) (revisions : List Revision) : Option Revision :=
  selectOne (fun revision =>
    match selector with
    | .active atomId => revision.ref.atomId == atomId &&
        (revision.status == "active" || (revision.kind == .atom .ticket && current_selection_admits revision))
    | .nonDraft ref => revision.ref == ref && revision.status != "draft"
    | .draft ref => revision.ref == ref && revision.status == "draft") revisions

def selectStatusSource (atomId : String) (version : Option Nat) (revisions : List Revision) :
    Option Revision :=
  selectOne (fun revision => revision.ref.atomId == atomId &&
    match version with
    | some exact => revision.ref.version == exact
    | none => revision.status == "active" || current_selection_admits revision) revisions

def nextRevision (versions : List Nat) : Nat := versions.foldr max 0 + 1

theorem versionBound (versions : List Nat) (v : Nat) (found : v ∈ versions) :
    v ≤ versions.foldr max 0 := by
  induction versions with
  | nil => simp at found
  | cons first rest ih =>
    simp only [List.mem_cons] at found
    rcases found with same | later
    · subst v
      exact Nat.le_max_left first (rest.foldr max 0)
    · exact Nat.le_trans (ih later) (Nat.le_max_right first (rest.foldr max 0))

theorem revisionIsFresh (versions : List Nat) : nextRevision versions ∉ versions := by
  intro collision
  have upper := versionBound versions (nextRevision versions) collision
  unfold nextRevision at upper
  omega

/-- The guarded file read must cover the target Atom ID across all statuses. -/
def allocateRevision (atomId : String) (revisions : List Revision) : Option Nat :=
  let versions := (revisions.filter (fun row => row.ref.atomId == atomId)).map (·.ref.version)
  let version := nextRevision versions
  if !versions.isEmpty && versions.all validVersion && validVersion version then some version else none

def currentPredecessors (source incoming : Revision) (resolvedAuthored : List AtomRef)
    (revisions : List Revision) : List Revision :=
  let competes_for_status := fun revision =>
    current_selection_admits revision &&
      (incoming.kind != .atom .spec || revision.status == incoming.status)
  if current_selection_admits incoming && !competes_for_status source then
    revisions.filter fun prior => prior.ref != source.ref && competes_for_status prior &&
      (prior.ref.atomId == incoming.ref.atomId || resolvedAuthored.contains prior.ref)
  else []

/-- Resolve authored references before calling this policy. Archive allocation is separate preflight. -/
def planCurrentChange (source incoming : Revision) (resolvedAuthored : List AtomRef)
    (revisions : List Revision) : Option (List Revision × List AtomRef) :=
  let predecessors := (currentPredecessors source incoming resolvedAuthored revisions).map (·.ref)
  let planned := incoming :: (revisions.filter (fun row => row.ref != source.ref)).map (fun row =>
    if predecessors.contains row.ref then { row with status := "archived" } else row)
  if current_selection_admits incoming && source.ref == incoming.ref && validVersion source.ref.version &&
     source.kind == incoming.kind &&
     (selectStatusSource source.ref.atomId (some source.ref.version) revisions) == some source &&
     atom_revision_refs_unique planned && spec_atom_ids_unique_by_status planned &&
     other_current_atom_ids_unique planned &&
     resolvedAuthored.all (fun ref => revisions.any (fun row => row.ref == ref)) then
    some (planned, predecessors)
  else none

example : selectAuthoringSource (.nonDraft ⟨"A", 2⟩) [⟨⟨"A", 2⟩, .atom .spec, "draft"⟩] = none := by decide

example : selectStatusSource "A" none [⟨⟨"A", 2⟩, .atom .spec, "ready"⟩] =
    some ⟨⟨"A", 2⟩, .atom .spec, "ready"⟩ := by decide

example : selectStatusSource "A" none
    [⟨⟨"A", 1⟩, .atom .spec, "active"⟩, ⟨⟨"A", 2⟩, .atom .spec, "ready"⟩] = none := by decide

example : allocateRevision "A"
    [⟨⟨"A", 1⟩, .atom .spec, "active"⟩, ⟨⟨"A", 8⟩, .atom .spec, "archived"⟩,
     ⟨⟨"B", 12⟩, .atom .spec, "draft"⟩] = some 9 := by decide

example : allocateRevision "A" [⟨⟨"A", 18446744073709551615⟩, .atom .spec, "draft"⟩] = none := by decide

example : planCurrentChange ⟨⟨"A", 2⟩, .atom .spec, "draft"⟩ ⟨⟨"A", 2⟩, .atom .spec, "ready"⟩
    [⟨"A", 1⟩, ⟨"B", 1⟩]
    [⟨⟨"A", 2⟩, .atom .spec, "draft"⟩, ⟨⟨"A", 1⟩, .atom .spec, "active"⟩, ⟨⟨"B", 1⟩, .atom .spec, "active"⟩] =
    some ([⟨⟨"A", 2⟩, .atom .spec, "ready"⟩, ⟨⟨"A", 1⟩, .atom .spec, "active"⟩,
     ⟨⟨"B", 1⟩, .atom .spec, "active"⟩], []) := by decide

example : planCurrentChange ⟨⟨"A", 2⟩, .atom .spec, "ready"⟩ ⟨⟨"A", 2⟩, .atom .spec, "active"⟩
    [⟨"B", 1⟩]
    [⟨⟨"A", 2⟩, .atom .spec, "ready"⟩, ⟨⟨"A", 1⟩, .atom .spec, "active"⟩, ⟨⟨"B", 1⟩, .atom .spec, "active"⟩] =
    some ([⟨⟨"A", 2⟩, .atom .spec, "active"⟩, ⟨⟨"A", 1⟩, .atom .spec, "archived"⟩,
     ⟨⟨"B", 1⟩, .atom .spec, "archived"⟩], [⟨"A", 1⟩, ⟨"B", 1⟩]) := by decide

example : planCurrentChange ⟨⟨"A", 2⟩, .atom .ticket, "in_queue"⟩ ⟨⟨"A", 2⟩, .atom .ticket, "active"⟩
    [⟨"B", 1⟩] [⟨⟨"A", 2⟩, .atom .ticket, "in_queue"⟩, ⟨⟨"B", 1⟩, .atom .ticket, "active"⟩] =
    some ([⟨⟨"A", 2⟩, .atom .ticket, "active"⟩, ⟨⟨"B", 1⟩, .atom .ticket, "active"⟩], []) := by decide

example : planCurrentChange ⟨⟨"A", 2⟩, .atom .spec, "draft"⟩ ⟨⟨"B", 2⟩, .atom .spec, "ready"⟩
    [] [⟨⟨"A", 2⟩, .atom .spec, "draft"⟩] = none ∧
  planCurrentChange ⟨⟨"A", 2⟩, .atom .spec, "draft"⟩ ⟨⟨"A", 2⟩, .atom .spec, "ready"⟩
    [⟨"B", 1⟩] [⟨⟨"A", 2⟩, .atom .spec, "draft"⟩, ⟨⟨"B", 1⟩, .atom .spec, "ready"⟩] =
    some ([⟨⟨"A", 2⟩, .atom .spec, "ready"⟩, ⟨⟨"B", 1⟩, .atom .spec, "archived"⟩], [⟨"B", 1⟩]) := by decide

end Anechoic.Programmatic.Endpoint.AtomPolicy
