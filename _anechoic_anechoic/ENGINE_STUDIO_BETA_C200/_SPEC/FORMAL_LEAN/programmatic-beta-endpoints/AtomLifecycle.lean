import LifecycleFilePlan
import AtomArchivePolicy
import EpicLifecyclePolicy

namespace Anechoic.Programmatic.Endpoint

open AtomPolicy

def createAtomInput : Input :=
  { optional := [("atom_id", nullable .text), ("copy", .boolean), ("edit", .boolean),
      ("expected_updated_at", nullable .text), ("remove_relations", nullable (.array (.dictionary .json))),
      ("header", nullable (.dictionary .json)), ("summary", nullable .text), ("content", nullable .text)]
    defaults := [("atom_id", .nullValue), ("copy", .boolean false), ("edit", .boolean false),
      ("expected_updated_at", .nullValue), ("remove_relations", .nullValue), ("header", .nullValue),
      ("summary", .nullValue), ("content", .nullValue)] }

def changeAtomInput : Input :=
  { required := [("atom_id", .text), ("target_status", .text)]
    optional := [("version", nullable (.range 1 18446744073709551615))]
    defaults := [("version", .nullValue)] }

def authoredAtom : Shape := .record
  [("atom_id", .text), ("ref_id", .text), ("status", .text), ("version", .range 1 18446744073709551615),
   ("updated_at", .text), ("filename", .text), ("path", .text), ("header", .text), ("content", .text)] []

def authoredAtomResult : Shape := .record [("source", authoredAtom)] []

def changedAtomStatusResult : Shape := .record [("ref_id", .atomRevisionRef)] []

/-- The argument is the revision read back after applying the requested status change. -/
def statusChangeReference (saved : AtomRef) : Value :=
  .object [("ref_id", .text s!"{saved.atomId}@{saved.version}")]

inductive AuthoringMode where
  | create | revise (source : SourceSelector) | copy (source : SourceSelector) | edit (source : AtomRef)
  deriving DecidableEq, Repr

def selectAuthoringMode (source : Option SourceSelector) (copy edit : Bool)
    (expectedUpdatedAt : Option String) : Option AuthoringMode :=
  match source, copy, edit, expectedUpdatedAt with
  | none, false, false, none => some .create
  | some selector, false, false, none => some (.revise selector)
  | some selector, true, false, none => some (.copy selector)
  | some (.draft exact), false, true, _ | some (.nonDraft exact), false, true, _ => some (.edit exact)
  | _, _, _, _ => none

def exactDraftReference (ref : AtomPolicy.AtomRef) : String := s!"{ref.atomId}@{ref.version}-draft"

def editDraftAdmitted (requested : AtomRef) (selected : Revision) (typedDraft : Bool)
    (actualUpdatedAt : String) (expectedUpdatedAt : Option String) : Bool :=
  requested == selected.ref && validVersion requested.version &&
    selected.status == "draft" && typedDraft && expectedUpdatedAt.all (· == actualUpdatedAt)

def editedUpdatedAt (contentChanged : Bool) (previous proposed : String) : String :=
  if contentChanged then proposed else previous

def atom_lifecycle_create_update_atom : Contract :=
  contract .atomLifecycle "atom_lifecycle_create_update_atom" .atomLifecycle .internal
    [.component .apiBackend, .component .engineRuntime] createAtomInput
    authoredAtomResult
    (lifecycleFileCases true)

def atom_lifecycle_change_atom_status : Contract :=
  contract .atomLifecycle "atom_lifecycle_change_atom_status" .atomLifecycle .internal
    [.component .apiBackend, .component .engineRuntime] changeAtomInput
    changedAtomStatusResult (lifecycleFileCases true)

def atomLifecycleEndpoints : List Contract :=
  [atom_lifecycle_create_update_atom, atom_lifecycle_change_atom_status]

example : selectAuthoringMode (some (.draft ⟨"A", 2⟩)) false true (some "previous") =
    some (.edit ⟨"A", 2⟩) := by decide

example : selectAuthoringMode (some (.nonDraft ⟨"A", 2⟩)) false true none =
    some (.edit ⟨"A", 2⟩) := by decide
example : selectAuthoringMode (some (.active "A")) false true none = none := by decide
example : selectAuthoringMode (some (.draft ⟨"A", 2⟩)) true true none = none := by decide
example : selectAuthoringMode none false false (some "previous") = none := by decide
example : editDraftAdmitted ⟨"A", 2⟩ ⟨⟨"A", 2⟩, .atom .spec, "draft"⟩ true "new" (some "stale") = false := by decide
example : editDraftAdmitted ⟨"A", 2⟩ ⟨⟨"A", 2⟩, .atom .spec, "draft"⟩ false "old" none = false := by decide
example : editedUpdatedAt false "old" "new" = "old" := by decide

end Anechoic.Programmatic.Endpoint
