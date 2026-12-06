import LifecycleFilePlan

namespace Anechoic.Programmatic.Endpoint

/-- Private candidate. Registration requires authority for this operation and its binding carrier. -/
def edit_spec_bind : Contract :=
  contract .specBindLifecycle "edit_spec_bind" .specBindLifecycle .internal
    [.component .apiBackend, .component .engineRuntime]
    { required := [("binding_path", .text), ("spec_ref", .text), ("implementation_path", .text),
        ("implementation_symbol", .text), ("expected_source_sha256", nullable digest),
        ("operation", .enum ["create", "edit"])] }
    (lifecycleReceipt ["create", "edit"]) (lifecycleFileCases false)

inductive SpecBindEdit where
  | create | edit
  deriving DecidableEq, Repr

def planSpecBindEdit (operation : SpecBindEdit) (binding : PathBinding)
    (expected : Option String) (authoredDigest : String) : Option FileMutation :=
  if authoredDigest.isEmpty then none else
  match operation, expected with
  | .create, none => some (.create binding authoredDigest)
  | .edit, some previous =>
    if previous.isEmpty then none else some (.edit binding previous authoredDigest)
  | _, _ => none

def specBindLifecycleEndpoints : List Contract := [edit_spec_bind]

example : planSpecBindEdit .create ⟨"repo", "bind", "binding-scope"⟩ (some "prior") "new" = none := by decide
example : planSpecBindEdit .edit ⟨"repo", "bind", "binding-scope"⟩ none "new" = none := by decide

end Anechoic.Programmatic.Endpoint
