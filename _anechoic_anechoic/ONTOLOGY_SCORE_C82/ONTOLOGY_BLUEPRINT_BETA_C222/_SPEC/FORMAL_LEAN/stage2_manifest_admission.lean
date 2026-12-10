import stage2_validation

namespace Anechoic.Model.Stage2

structure ManifestSource where
  path : String
  atom_ref : Option String
  deriving BEq, Hashable, Repr

structure CheckedManifest where
  source : ManifestSource
  project_dependencies : List ManifestSource
  diagnostics : List Diagnostic

inductive ManifestSkipReason where
  | diagnostic (issue : Diagnostic)
  | unavailable_dependency (dependency : ManifestSource)
  | broken_canonical_dependency (dependent : ManifestSource) (declaration : Lean.Name)
  | duplicate_qualified_name (name : Lean.Name) (retained : ManifestSource)
  deriving BEq, Repr

structure ManifestWarning where
  source : ManifestSource
  reason : ManifestSkipReason
  deriving BEq, Repr

structure ManifestAdmission where
  retained : List ManifestSource
  warnings : List ManifestWarning

private def retain_dependencies (live : List CheckedManifest) : Nat → List CheckedManifest
  | 0 => live
  | remaining + 1 =>
    let sources := Std.HashSet.ofList (live.map (·.source))
    let retained := live.filter fun manifest =>
      manifest.project_dependencies.all sources.contains
    if retained.length == live.length then retained
    else retain_dependencies retained remaining

-- The caller supplies the complete Active Project roster and the validation and
-- compilation diagnostics. Canonical dependencies are checked against the
-- effective Model separately.
def admit_checked_manifests (manifests : List CheckedManifest) :
    Except String ManifestAdmission := do
  unless (manifests.map (·.source.path)).Nodup do
    throw "Repeated Project-relative Manifest path"
  let eligible := manifests.filter (·.diagnostics.isEmpty)
  let retained := (retain_dependencies eligible eligible.length).map (·.source)
  let sources := Std.HashSet.ofList retained
  let warnings := manifests.flatMap fun manifest =>
    if manifest.diagnostics.isEmpty then
      manifest.project_dependencies.filterMap fun dependency =>
        if sources.contains dependency then none
        else some ⟨manifest.source, .unavailable_dependency dependency⟩
    else manifest.diagnostics.map fun issue =>
      ⟨manifest.source, .diagnostic { issue with severity := .warning }⟩
  pure ⟨retained, warnings⟩

end Anechoic.Model.Stage2
