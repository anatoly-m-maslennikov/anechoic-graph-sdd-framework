import stage2_model_overlay

namespace Anechoic.Model.Stage2

structure ProjectNameSelection (Value : Type) where
  selected : List (ProjectContribution Value)
  warnings : List ManifestWarning

private def ProjectContribution.source (entry : ProjectContribution Value) : ManifestSource :=
  entry.contribution.source

private def eligible_project (project : List (ProjectContribution Value)) :
    Except String (ProjectNameSelection Value) := do
  let ordered := project.mergeSort fun left right => left.source.path ≤ right.source.path
  let admission ← admit_checked_manifests
    (ordered.map fun entry => ⟨entry.source, entry.project_dependencies, []⟩)
  let live := Std.HashSet.ofList admission.retained
  pure ⟨ordered.filter (fun entry => live.contains entry.source), admission.warnings⟩

private def close_dependencies (eligible : List (ProjectContribution Value))
    (sources : Std.HashSet ManifestSource) : Nat → Std.HashSet ManifestSource
  | 0 => sources
  | remaining + 1 =>
    let required := eligible.foldl (fun reachable entry =>
      if reachable.contains entry.source then reachable.insertMany entry.project_dependencies
      else reachable) sources
    if required.size == sources.size then sources
    else close_dependencies eligible required remaining

private def include_source (eligible : List (ProjectContribution Value))
    (selected excluded : Std.HashSet ManifestSource) (entry : ProjectContribution Value) :
    Option (Std.HashSet ManifestSource) :=
  let sources := close_dependencies eligible (selected.insert entry.source) eligible.length
  let chosen := eligible.filter (fun candidate => sources.contains candidate.source)
  let names := chosen.map (·.contribution.qualified_name)
  if chosen.any (fun candidate => excluded.contains candidate.source) ||
      (Std.HashSet.ofList names).size != names.length then none
  else some sources

private def selection_warnings (eligible selected : List (ProjectContribution Value)) :
    List ManifestWarning :=
  let retained := Std.HashSet.ofList (selected.map (·.source))
  eligible.flatMap fun entry =>
    if retained.contains entry.source then []
    else
      let unavailable := entry.project_dependencies.filter (fun dependency => !retained.contains dependency)
      if unavailable.isEmpty then
        match selected.find? (·.contribution.qualified_name == entry.contribution.qualified_name) with
        | some winner => [⟨entry.source, .duplicate_qualified_name entry.contribution.qualified_name winner.source⟩]
        | none => []
      else unavailable.map fun dependency => ⟨entry.source, .unavailable_dependency dependency⟩

def select_project_manifest_names (project : List (ProjectContribution Value)) :
    Except String (ProjectNameSelection Value) := do
  let input ← eligible_project project
  let mut selected : Std.HashSet ManifestSource := {}
  for entry in input.selected do
    unless selected.contains entry.source do
      if let some sources := include_source input.selected selected {} entry then
        selected := sources
  let retained := input.selected.filter (fun entry => selected.contains entry.source)
  pure ⟨retained, input.warnings ++ selection_warnings input.selected retained⟩

private def earliest_compatible_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (eligible : List (ProjectContribution Value))
    (selected excluded : Std.HashSet ManifestSource) :
    List (ProjectContribution Value) → Except String (Option (ModelOverlay Value))
  | [] => do
    let chosen := eligible.filter (fun entry => selected.contains entry.source)
    let overlay ← compose_model_overlay canonical dependencies chosen
    pure (if overlay.admission.retained.length == chosen.length then some overlay else none)
  | entry :: rest => do
    if selected.contains entry.source then
      earliest_compatible_overlay canonical dependencies eligible selected excluded rest
    else
      if let some sources := include_source eligible selected excluded entry then
        if let some overlay ← earliest_compatible_overlay canonical dependencies eligible sources excluded rest then
          return some overlay
      earliest_compatible_overlay canonical dependencies eligible selected (excluded.insert entry.source) rest

private def rejected_overlay_warnings (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (eligible selected : List (ProjectContribution Value)) :
    Except String (List ManifestWarning) := do
  let sources := Std.HashSet.ofList (selected.map (·.source))
  let names := Std.HashSet.ofList (selected.map (·.contribution.qualified_name))
  let individually_unselected := eligible.filter fun entry =>
    !names.contains entry.contribution.qualified_name && entry.project_dependencies.all sources.contains
  let mut warnings := []
  for entry in individually_unselected do
    let rejected ← compose_model_overlay canonical dependencies (entry :: selected)
    warnings := warnings ++ rejected.admission.warnings.filter (·.source == entry.source)
  pure warnings

private def settle_named_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (project : List (ProjectContribution Value))
    (warnings : List ManifestWarning) : Nat → Except String (ModelOverlay Value)
  | 0 => .error "Named Model overlay did not settle"
  | remaining + 1 => do
    let selection ← select_project_manifest_names project
    let overlay ← compose_model_overlay canonical dependencies selection.selected
    if overlay.admission.retained.length == selection.selected.length then
      return { overlay with admission := { overlay.admission with
        warnings := warnings ++ selection.warnings } }
    let project_names := Std.HashSet.ofList (project.map (·.contribution.qualified_name))
    let fixed := Std.HashSet.ofList
      ((canonical.filter (fun entry => !project_names.contains entry.qualified_name)).map (·.source))
    let invalid := overlay.admission.warnings.filter fun warning =>
      match warning.reason with
      | .broken_canonical_dependency dependent _ => fixed.contains dependent
      | _ => false
    if !invalid.isEmpty then
      let sources := Std.HashSet.ofList (invalid.map (·.source))
      return ← settle_named_overlay canonical dependencies
        (project.filter (fun entry => !sources.contains entry.source)) (warnings ++ invalid) remaining
    let input ← eligible_project project
    let some settled ← earliest_compatible_overlay canonical dependencies input.selected {} {} input.selected
      | throw "No compatible Model overlay"
    let sources := Std.HashSet.ofList settled.admission.retained
    let live := input.selected.filter (fun entry => sources.contains entry.source)
    let rejected ← rejected_overlay_warnings canonical dependencies input.selected live
    let attempted := overlay.admission.warnings.filter fun warning =>
      !sources.contains warning.source && (match warning.reason with
        | .broken_canonical_dependency .. => true
        | _ => false)
    let diagnosed := Std.HashSet.ofList ((attempted ++ rejected).map (·.source))
    let remaining_warnings := (selection_warnings input.selected live).filter
      (fun warning => !diagnosed.contains warning.source)
    pure { settled with admission := { settled.admission with
      warnings := warnings ++ input.warnings ++ remaining_warnings ++ (attempted ++ rejected).eraseDups } }

def compose_named_model_overlay (canonical : List (ModelContribution Value))
    (dependencies : List (CanonicalDependency Value)) (project : List (ProjectContribution Value)) :
    Except String (ModelOverlay Value) :=
  settle_named_overlay canonical dependencies project [] (project.length + 1)

end Anechoic.Model.Stage2
