import stage2_validation
import manifest_build

namespace Anechoic.Model.Stage2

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
