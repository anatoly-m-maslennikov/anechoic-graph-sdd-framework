import stage2_manifest_admission

namespace Anechoic.Model.Stage2

structure ModelContribution (Value : Type) where
  source : ManifestSource
  qualified_name : Lean.Name
  value : Value

structure ProjectContribution (Value : Type) where
  contribution : ModelContribution Value
  project_dependencies : List ManifestSource

structure CanonicalDependency (Value : Type) where
  dependent : Lean.Name
  provider : Lean.Name
  declaration : Lean.Name
  accepts : Value → Bool

structure ModelOverlay (Value : Type) where
  effective : List (ModelContribution Value)
  admission : ManifestAdmission

private def override_warnings (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value))
    (project : List (ModelContribution Value)) : List ManifestWarning :=
  dependencies.filterMap fun dependency => do
    if project.any (·.qualified_name == dependency.dependent) then none else do
      let provider ← project.find? (·.qualified_name == dependency.provider)
      let dependent ← canonical.find? (·.qualified_name == dependency.dependent)
      if dependency.accepts provider.value then none
      else some ⟨provider.source, .broken_canonical_dependency dependent.source dependency.declaration⟩

private def settle_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value))
    (project : List (ProjectContribution Value)) (warnings : List ManifestWarning) :
    Nat → Except String (ModelOverlay Value)
  | 0 => .error "Canonical override selection did not settle"
  | remaining + 1 => do
    let admitted ← admit_checked_manifests
      (project.map fun entry => ⟨entry.contribution.source, entry.project_dependencies, []⟩)
    let survivors := Std.HashSet.ofList admitted.retained
    let live := project.filter fun entry => survivors.contains entry.contribution.source
    let contributions := live.map (·.contribution)
    let rejected := override_warnings canonical dependencies contributions
    if rejected.isEmpty then
      let replaced := Std.HashSet.ofList (contributions.map (·.qualified_name))
      pure ⟨canonical.filter (fun entry => !replaced.contains entry.qualified_name) ++ contributions,
        ⟨admitted.retained, warnings ++ admitted.warnings⟩⟩
    else
      let refused := Std.HashSet.ofList (rejected.map (·.source))
      settle_overlay canonical dependencies
        (live.filter fun entry => !refused.contains entry.contribution.source)
        (warnings ++ admitted.warnings ++ rejected) remaining

-- Project contributions have passed local compilation and name selection.
-- The canonical compiler supplies each dependency check on a whole contribution.
def compose_model_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (project : List (ProjectContribution Value)) :
    Except String (ModelOverlay Value) := do
  unless (canonical.map (·.qualified_name)).Nodup do throw "Repeated canonical Manifest name"
  unless (project.map (·.contribution.qualified_name)).Nodup do throw "Repeated Project Manifest name"
  for dependency in dependencies do
    unless dependency.dependent != dependency.provider &&
        canonical.any (·.qualified_name == dependency.dependent) &&
        canonical.any (fun entry => entry.qualified_name == dependency.provider &&
          dependency.accepts entry.value) do
      throw s!"Invalid canonical dependency: {dependency.dependent} requires {dependency.declaration}"
  settle_overlay canonical dependencies project [] (project.length + 1)

end Anechoic.Model.Stage2
