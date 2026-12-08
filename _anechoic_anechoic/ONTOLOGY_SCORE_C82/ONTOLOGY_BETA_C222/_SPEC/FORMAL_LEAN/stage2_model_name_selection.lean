import stage2_model_overlay

namespace Anechoic.Model.Stage2

inductive ModelNameSelectionError where
  | invalid_input (message : String)
  | unresolved_name_choices (evidence : List ManifestWarning)
  deriving Repr

structure ProjectNameSelection (Value : Type) where
  selected : List (ProjectContribution Value)
  warnings : List ManifestWarning

private def ProjectContribution.source (entry : ProjectContribution Value) : ManifestSource :=
  entry.contribution.source

private def check_project_dependencies (project : List (ProjectContribution Value)) :
    Except ModelNameSelectionError ManifestAdmission :=
  let checked := project.map fun entry => CheckedManifest.mk entry.source entry.project_dependencies []
  (admit_checked_manifests checked).mapError .invalid_input

private def check_surviving_winners (warnings : List ManifestWarning) (retained : List ManifestSource) :
    Except ModelNameSelectionError Unit := do
  let sources := Std.HashSet.ofList retained
  if warnings.any (fun warning =>
      match warning.reason with
      | .duplicate_qualified_name _ winner => !sources.contains winner
      | _ => false) then
    throw (.unresolved_name_choices warnings)

private def rank_names (ordered : List (ProjectContribution Value)) :
    List (ProjectContribution Value) × List ManifestWarning := Id.run do
  let mut winners : Std.HashMap Lean.Name ManifestSource := {}
  let mut selected := []
  let mut duplicates := []
  for entry in ordered do
    let name := entry.contribution.qualified_name
    if let some winner := winners[name]? then
      duplicates := ⟨entry.source, .duplicate_qualified_name name winner⟩ :: duplicates
    else
      winners := winners.insert name entry.source
      selected := entry :: selected
  return (selected.reverse, duplicates.reverse)

private def settle_names (eligible : List (ProjectContribution Value)) (warnings : List ManifestWarning) :
    Nat → Except ModelNameSelectionError (ProjectNameSelection Value)
  | 0 => .error (.invalid_input "Manifest name selection did not settle")
  | remaining + 1 => do
    let (selected, duplicates) := rank_names eligible
    let admitted ← check_project_dependencies selected
    let retained := Std.HashSet.ofList admitted.retained
    if admitted.warnings.isEmpty then
      pure ⟨selected, warnings ++ duplicates⟩
    else
      -- A dependency-closed set of first choices can keep its exact winners.
      -- Exclude their losing duplicates to identify candidates that cannot pass.
      let settled_losers := Std.HashSet.ofList (duplicates.filterMap fun warning =>
        match warning.reason with
        | .duplicate_qualified_name _ winner =>
          if retained.contains winner then some warning.source else none
        | _ => none)
      let candidates ← check_project_dependencies
        (eligible.filter (fun entry => !settled_losers.contains entry.source))
      if candidates.warnings.isEmpty then
        let evidence := warnings ++ duplicates ++ admitted.warnings
        check_surviving_winners evidence admitted.retained
        pure ⟨selected.filter (fun entry => retained.contains entry.source), evidence⟩
      else
        let invalid := Std.HashSet.ofList (candidates.warnings.map (·.source))
        settle_names (eligible.filter (fun entry => !invalid.contains entry.source))
          (warnings ++ candidates.warnings) remaining

def select_project_manifest_names (project : List (ProjectContribution Value)) :
    Except ModelNameSelectionError (ProjectNameSelection Value) := do
  let ordered := project.mergeSort fun left right => left.source.path ≤ right.source.path
  let eligible ← check_project_dependencies ordered
  let sources := Std.HashSet.ofList eligible.retained
  settle_names (ordered.filter (fun entry => sources.contains entry.source))
    eligible.warnings (ordered.length + 1)

private def settle_named_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (project : List (ProjectContribution Value))
    (warnings : List ManifestWarning) : Nat → Except ModelNameSelectionError (ModelOverlay Value)
  | 0 => .error (.invalid_input "Named Model overlay did not settle")
  | remaining + 1 => do
    let selection ← select_project_manifest_names project
    let overlay ← (compose_model_overlay canonical dependencies selection.selected).mapError .invalid_input
    let project_names := Std.HashSet.ofList (project.map (·.contribution.qualified_name))
    let fixed := Std.HashSet.ofList
      ((canonical.filter (fun entry => !project_names.contains entry.qualified_name)).map (·.source))
    let invalid := overlay.admission.warnings.filter fun warning =>
      match warning.reason with
      | .broken_canonical_dependency dependent _ => fixed.contains dependent
      | _ => false
    if invalid.isEmpty then
      let evidence := warnings ++ selection.warnings ++ overlay.admission.warnings
      check_surviving_winners evidence overlay.admission.retained
      pure { overlay with admission := { overlay.admission with warnings := evidence } }
    else
      let sources := Std.HashSet.ofList (invalid.map (·.source))
      settle_named_overlay canonical dependencies
        (project.filter (fun entry => !sources.contains entry.source)) (warnings ++ invalid) remaining

def compose_named_model_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (project : List (ProjectContribution Value)) :
    Except ModelNameSelectionError (ModelOverlay Value) :=
  settle_named_overlay canonical dependencies project [] (project.length + 1)

end Anechoic.Model.Stage2
