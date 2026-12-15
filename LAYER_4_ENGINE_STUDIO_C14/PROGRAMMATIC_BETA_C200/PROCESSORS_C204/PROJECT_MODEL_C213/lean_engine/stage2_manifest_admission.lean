import stage2_validation

namespace Anechoic.Model.Stage2

structure ManifestSource where
  path : String
  atom_ref : Option String
  deriving BEq, Hashable, Repr

inductive ManifestSkipReason where
  | diagnostic (issue : Diagnostic)
  | unavailable_dependency (dependency : ManifestSource)
  | duplicate_module (name : Lean.Name) (retained : ManifestSource)
  | dependency_cycle (waiting_on : List ManifestSource)
  deriving BEq, Repr

structure ManifestWarning where
  source : ManifestSource
  reason : ManifestSkipReason
  deriving BEq, Repr

def manifest_diagnostic (source : ManifestSource) (issue : Diagnostic) : ManifestWarning :=
  ⟨source, .diagnostic { issue with severity := .warning }⟩

end Anechoic.Model.Stage2
