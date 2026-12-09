import model_tree
import entity_validation
import manifest_source_checks

namespace Anechoic.ManifestChecks

open Lean Anechoic.Model Anechoic.RelationModel

private def supporting_manifests : List String := [
  "actor-manifest.md", "ai-agent-manifest.md", "anechoic-lean-edsl-manifest.md",
  "atom-family-format-manifest.md", "atom-container-format-manifest.md", "atom-status-instance-manifest.md",
  "axis-manifest.md", "base-status-values-manifest.md", "carrier-manifest.md",
  "component-architecture-binding.md", "api-endpoint-manifest.md", "constraint-manifests.md",
  "database-manifest.md", "database-record-manifest.md", "file-manifest.md",
  "filesystem-manifest.md", "folder-manifest.md", "instance-constraint-manifest.md",
  "node-manifest.md", "operator-manifest.md",
  "population-constraint-manifest.md", "project-config-atom-manifest.md",
  "project-config-status-values-manifest.md", "property-manifest.md", "relation-manifest.md",
  "spec-atom-manifest.md", "spec-manifest-group-manifest.md", "spec-decision-template-manifest.md",
  "spec-component-manifest-template-manifest.md", "spec-endpoint-template-manifest.md",
  "spec-solution-template-manifest.md", "spec-policy-template-manifest.md",
  "specification-status-values-manifest.md",
  "status-group-manifest.md", "atom-template-model-manifest.md",
  "ticket-atom-manifest.md", "ticket-issue-group-manifest.md", "ticket-status-values-manifest.md",
  "ticket-asset-group-manifest.md", "ticket-analysis-report-template-manifest.md",
  "ticket-spec-proposal-template-manifest.md",
  "ticket-task-template-manifest.md", "ticket-epic-template-manifest.md",
  "ticket-question-template-manifest.md", "ticket-bug-template-manifest.md",
  "ticket-problem-template-manifest.md", "ticket-opportunity-template-manifest.md",
  "ticket-risk-template-manifest.md", "spec-axiom-template-manifest.md",
  "spec-entry-template-manifest.md", "spec-project-manifest-template-manifest.md", "ticket-work-report-template-manifest.md",
  "project-workflow-template-manifest.md"
]

private def declared_template (type : Expr) : Option Name :=
  match type with
  | .forallE _ _ body _ =>
    (declared_template body).filter (fun name =>
      name == ``InstanceConstraint || name == ``PopulationConstraint)
  | _ =>
    match type.getAppFn with
    | .const name _ => if manifest_validation_pattern.rules.any (·.kind == name) then some name else none
    | _ => none

private def validation_target (type : Expr) : Option Name :=
  match type with
  | .forallE _ _ body _ => validation_target body
  | _ =>
    if type.isAppOfArity ``Validation 2 && type.appFn!.appArg!.isConstOf ``ValidationScope.model then
      match type.appArg!.getAppFn with
      | .const name _ => some name
      | _ => none
    else none

private def check_validation_pattern : Elab.Command.CommandElabM Unit := do
  let env ← getEnv
  for rule in manifest_validation_pattern.rules do
    let some validator := env.find? rule.validator
      | throwError "{rule.kind}: unknown Manifest validator {rule.validator}"
    unless validation_target validator.type == some rule.kind do
      throwError "{rule.kind}: {rule.validator} must be a Model validation for this template"

private def check_template (source : BlockOrigin) (kind : Option Name) :
    Elab.Command.CommandElabM Unit := do
  let file := source.manifest.fileName.getD ""
  let expected := (manifest_validation_pattern.rules.find? (·.manifests.contains file)).map (·.kind)
  if source.module_name == `relation_catalog then
    unless kind == some ``Relation || kind == some ``RelationCounterpart do
      throwError "{source.manifest}: expected a canonical Relation or counterpart declaration"
  else if let some expected := expected then
    unless kind == some expected do
      throwError "{source.manifest}: expected a declaration of canonical type {expected}"
  else if kind.isNone && !supporting_manifests.contains file then
    throwError "{source.manifest}: expected a declaration of a canonical Manifest type"

private def command_kinds (path : System.FilePath) (content : String) :
    Elab.Command.CommandElabM (List Name) := do
  let env ← getEnv
  let options ← getOptions
  let mut kinds := #[]
  for block in (content.splitOn "```lean\n").drop 1 do
    let code := (block.splitOn "\n```").headD ""
    let input := Parser.mkInputContext code path.toString
    let mut state : Parser.ModuleParserState := {}
    repeat
      let (command, next, messages) := Parser.parseCommand input { env, options } state {}
      if messages.hasErrors then
        throwError "{path}: could not parse Property Manifest commands"
      if command.isOfKind `Lean.Parser.Command.eoi then
        break
      state := next
      if command.isOfKind `Lean.Parser.Command.declaration then
        kinds := kinds.push command[1].getKind
      else unless command.isOfKind `Lean.Parser.Command.namespace ||
          command.isOfKind `Lean.Parser.Command.end do
        kinds := kinds.push command.getKind
  return kinds.toList

private def check_property_commands (path : System.FilePath) :
    Elab.Command.CommandElabM Unit := do
  let text ← IO.FS.readFile path
  let evidence ← manifest_evidence path
  if let some issue := property_manifest_validation.check (← command_kinds path text,
      ← command_kinds path evidence.proofs) then
    throwError "{path}: {issue}"

private def check_property_namespace (origin : BlockOrigin) (decl_name : Name) :
    Elab.Command.CommandElabM Unit :=
  Elab.Command.liftTermElabM do
    let name := privateToUserName decl_name
    let expected := mkApp (mkConst ``property_namespace) (mkConst decl_name)
    unless ← Meta.isDefEq expected (toExpr name.getPrefix) do
      let owner_namespace ← Meta.reduce expected
      throwError "{origin.manifest}: {name} must be in its Property owner's namespace {owner_namespace}"

private def normalize_value (expression : Expr) : MetaM Expr := do
  let result ← Meta.Tactic.Cbv.cbvEntry expression
  return result.getResultExpr expression

private def resolve_reference (references : Array (Name × Expr)) (wanted : Expr) :
    MetaM (Option Name) := do
  let wanted ← normalize_value wanted
  for (name, reference) in references do
    if ← Meta.isDefEq reference wanted then
      return some name
  return none


private def node_declares_root (node : Node) (property : PropertyManifest) : Bool :=
  node.properties.contains property.property.name

private def check_root_property (path : System.FilePath) (name : Name) (property : Expr)
    (node_refs : Array (Name × Expr)) (owner : Expr) : MetaM Unit := do
  let some node ← resolve_reference node_refs owner
    | throwError "{path}: {name}: unknown Node owner"
  let declared ← normalize_value (mkApp2 (mkConst ``node_declares_root) (mkConst node) property)
  unless ← Meta.isDefEq declared (toExpr true) do
    throwError "{path}: {name}: Property is absent from the root Properties of {node}"

private def check_property_catalog (nodes : Array Name) (properties : Array (BlockOrigin × Name)) :
    Elab.Command.CommandElabM Unit :=
  Elab.Command.liftTermElabM do
    let node_refs ← nodes.mapM fun name => do
      return (name, ← normalize_value (mkApp (mkConst ``Node.ref) (mkConst name)))
    let mut property_refs : Array (Name × Expr) := #[]
    for (origin, name) in properties do
      let property := mkConst name
      let path := origin.manifest
      let reference ← normalize_value (mkApp (mkConst ``PropertyManifest.ref) property)
      if let some previous ← resolve_reference property_refs reference then
        throwError "{path}: {name}: duplicate Property reference already declared by {previous}"
      property_refs := property_refs.push (name, reference)

    let mut order : Array (Name × Name) := #[]
    for (origin, name) in properties do
      let property := mkConst name
      let path := origin.manifest
      let subject := mkApp (mkConst ``PropertyManifest.subject) property
      let resolved_subject ← Meta.whnf subject
      if resolved_subject.isAppOfArity ``PropertySubject.owned 1 then
        let owner ← Meta.whnf resolved_subject.appArg!
        if owner.isAppOfArity ``PropertyOwner.property 1 then
          let some parent ← resolve_reference property_refs owner.appArg!
            | throwError "{path}: {name}: unknown Property owner"
          if parent == ``Atom.Header.relations then
            throwError "{path}: {name}: Header.Relations keys must come from the Relation catalog"
        else if owner.isAppOfArity ``PropertyOwner.node 1 then
          check_root_property path name property node_refs owner.appArg!
        else
          throwError "{path}: {name}: could not resolve Property owner"
      else unless resolved_subject.isConstOf ``PropertySubject.global do
        throwError "{path}: {name}: could not resolve Property subject"

      let after ← Meta.whnf (mkApp (mkConst ``PropertyManifest.after) property)
      if after.isAppOfArity ``Option.some 2 then
        let some sibling ← resolve_reference property_refs after.appArg!
          | throwError "{path}: {name}: after points to an unknown Property"
        let sibling_subject := mkApp (mkConst ``PropertyManifest.subject) (mkConst sibling)
        unless ← Meta.isDefEq (← normalize_value subject) (← normalize_value sibling_subject) do
          throwError "{path}: {name}: after must point to a sibling Property"
        order := order.push (name, sibling)
      else unless after.isAppOfArity ``Option.none 1 do
        throwError "{path}: {name}: could not resolve after reference"

    for (name, _) in order do
      let mut visited : Array Name := #[]
      let mut next := some name
      for _ in [:order.size + 1] do
        let some current := next | break
        if visited.contains current then
          throwError "{name}: cycle in sibling Property order"
        visited := visited.push current
        next := (order.find? (·.1 == current)).map Prod.snd

private def compile_property_term (name : Name) (allowed_values : Array Name) : Elab.Command.CommandElabM (TSyntax `term) := do
  let format ← Elab.Command.liftTermElabM do
    let declaration := mkApp (mkConst ``PropertyManifest.value) (mkConst name)
    Meta.whnf (mkApp (mkConst ``ValueDeclaration.format) declaration)
  let codec ← match format with
    | .const ``String _ => pure ``string_value_codec
    | .const ``Nat _ => pure ``nat_value_codec
    | .const ``Int _ => pure ``int_value_codec
    | .const ``Bool _ => pure ``bool_value_codec
    | .const ``Empty _ => pure ``empty_value_codec
    | .const ``AtomFamily _ => pure ``atom_family_value_codec
    | .const ``AtomContainerRef _ => pure ``atom_container_value_codec
    | _ => throwError "{name}: no declared JSON codec for Property format {format}"
  let mut extensions : Array (TSyntax `term) := #[]
  for extension in allowed_values do
    let belongs ← Elab.Command.liftTermElabM do
      let type ← Meta.inferType (mkConst extension)
      Meta.isDefEq type.appArg! (mkConst name)
    if belongs then
      let expression : TSyntax `term := ⟨(mkIdent extension).raw⟩
      extensions := extensions.push (← `(($expression).value))
  if name == ``Atom.Header.State.status then
    `(compile_property_rule $(mkIdent name) $(mkIdent codec)
      (fun family custom => allowed_atom_statuses family custom ++ [$extensions,*]))
  else
    `(compile_property_rule $(mkIdent name) $(mkIdent codec) (fun _ _ => [$extensions,*]))

run_cmd do
  check_validation_pattern
  let origins ← manifest_origins
  let env ← getEnv
  let some base := env.getModuleIdx? `anechoic_model_base
    | throwError "Missing compiled base module"
  let base_names := env.header.moduleData[base]!.constants.toList
    |>.map (fun declaration => privateToUserName declaration.name)
  let mut entries : Array (System.FilePath × Name) := #[]
  let mut template_checks : Array (BlockOrigin × Name × Name) := #[]
  let mut patterns : Array Name := #[]
  let mut allowed_values : Array Name := #[]
  let mut atom_template_declarations : Array Name := #[]
  let mut nodes : Array Name := #[]
  let mut parent_facts : Array (System.FilePath × Name) := #[]
  let mut relation_parents : Array (System.FilePath × Name) := #[]
  let mut relations : Array (System.FilePath × Name) := #[]
  let mut general_manifests : Array Name := #[]
  let mut axes : Array (System.FilePath × Name) := #[]
  let mut counterparts : Array Name := #[]
  let mut properties : Array (BlockOrigin × Name) := #[]
  let mut theorems : Array (System.FilePath × Name × Expr) := #[]
  for (module_name, root) in [(`model_manifests, `Anechoic.Model), (`relation_catalog, `Anechoic.RelationModel)] do
    let some index := env.getModuleIdx? module_name
      | throwError "Missing compiled module {module_name}"
    for declaration in env.header.moduleData[index]!.constants do
      let name := privateToUserName declaration.name
      if let some base_name := base_names.find? (·.isPrefixOf name) then
        throwError "{name}: only anechoic_model_base may declare fields or definitions under {base_name}"
      if let .axiomInfo _ := declaration then
        throwError "{name}: axioms are not permitted in authored Manifests"
      let position ← findDeclarationRanges? declaration.name
      let origin := position.bind fun position =>
        let line := position.range.pos.line
        origins.find? (fun origin =>
          origin.module_name == module_name && decide (origin.first_line ≤ line && line ≤ origin.last_line))
      let kind := if (env.getProjectionFnInfo? declaration.name).isSome then none
        else declared_template declaration.type
      if let some source := origin then
        unless root.isPrefixOf name do
          throwError "{source.manifest}: {name} must be in namespace {root}"
        if let .thmInfo _ := declaration then
          theorems := theorems.push (source.manifest, declaration.name, declaration.type)
        if !source.is_validation && declaration.type.isConstOf ``AtomTemplate then
          atom_template_declarations := atom_template_declarations.push declaration.name
        if !source.is_validation && declaration.type.isConstOf ``ModelRelationFact then
          if module_name == `relation_catalog then
            relation_parents := relation_parents.push (source.manifest, declaration.name)
          else
            parent_facts := parent_facts.push (source.manifest, declaration.name)
        if !source.is_validation && kind.isNone then
          let file := source.manifest.fileName.getD ""
          if (manifest_validation_pattern.rules.find? (·.kind == ``Node)).any (·.manifests.contains file) then
            let type := declaration.type
            unless type.isConstOf ``PropertyRef || type.isConstOf ``ModelRelationFact ||
                type == mkApp (mkConst ``List [Level.zero]) (mkConst ``ModelRelationFact) do
              throwError "{source.manifest}: {name} is not a Node identity or direct Model relation"
        if let some kind := kind then
          if source.is_validation then
            throwError "{source.manifest}: {name} belongs in Formal Manifest"
          if entries.any (·.1 == source.manifest) then
            throwError "{source.manifest}: expected one canonical Manifest declaration"
          let .defnInfo definition := declaration
            | throwError "{source.manifest}: {name} must be an ordinary Lean definition"
          if let .safe := definition.safety then pure ()
          else throwError "{source.manifest}: {name} must be a safe and total definition"
          let axioms ← collectAxioms declaration.name
          if axioms.contains ``sorryAx then
            throwError "{source.manifest}: {name} depends on an unproved declaration"
          let some template := manifest_validation_pattern.rules.find? (·.kind == kind)
            | throwError "{source.manifest}: Manifest template {kind} has no validation"
          template_checks := template_checks.push (source, declaration.name, template.validator)
          entries := entries.push (source.manifest, kind)
          if kind == ``PropertyPattern then
            patterns := patterns.push declaration.name
          if kind == ``AllowedValue then
            allowed_values := allowed_values.push declaration.name
          if kind == ``PropertyManifest then
            check_property_namespace source declaration.name
            properties := properties.push (source, declaration.name)
          if kind == ``Node then
            nodes := nodes.push declaration.name
          if kind == ``Manifest then
            general_manifests := general_manifests.push declaration.name
          if kind == ``AxisManifest then
            axes := axes.push (source.manifest, declaration.name)
          if kind == ``Relation then
            relations := relations.push (source.manifest, declaration.name)
          if kind == ``RelationCounterpart then
            counterparts := counterparts.push declaration.name
      else if kind.isSome then
        throwError "{name}: canonical declaration has no source Manifest"
  for origin in origins do
    unless origin.module_name == `anechoic_model_base || origin.is_validation do
      check_template origin ((entries.find? (·.1 == origin.manifest)).map Prod.snd)
  let checks ← template_checks.mapM fun (source, declaration, validator) => do
    let origin := Syntax.mkStrLit s!"{source.manifest}: {declaration}"
    `(check_manifest_value $(mkIdent validator) $(mkIdent declaration) $origin)
  Elab.Command.elabCommand (← `(#eval ([$checks,*] : List (IO Unit)).forM id))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  check_property_catalog nodes properties
  let node_terms : Array (TSyntax `term) := nodes.map fun name => ⟨(mkIdent name).raw⟩
  let property_terms : Array (TSyntax `term) := properties.map fun entry => ⟨(mkIdent entry.2).raw⟩
  let pattern_terms : Array (TSyntax `term) := patterns.map fun name => ⟨(mkIdent name).raw⟩
  Elab.Command.elabCommand (← `(#eval (show IO Unit from do
    if let some issue := property_pattern_catalog_issue [$pattern_terms,*] [$property_terms,*] then
      throw (IO.userError issue))))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  for (origin, name) in properties do
    check_property_commands origin.manifest
    for (path, theorem_name, claim) in theorems do
      if path == origin.manifest then
        if let some issue := property_theorem_validation.check (name, claim) then
          throwError "{path}: {theorem_name} {issue}"
        let axioms ← collectAxioms theorem_name
        if axioms.contains ``sorryAx then
          throwError "{path}: {theorem_name} depends on an unproved declaration"
  for (axis, _) in axes do
    unless parent_facts.any (·.1 == axis) do
      throwError "{axis}: Axis has no declared Model parent"
  let parent_terms : Array (TSyntax `term) := parent_facts.map fun entry => ⟨(mkIdent entry.2).raw⟩
  let compiled_properties ← properties.mapM fun entry => compile_property_term entry.2 allowed_values
  let properties_name := mkIdent `compiled_atom_properties
  let parents_name := mkIdent `compiled_atom_parents
  Elab.Command.elabCommand (← `(def $properties_name : List CompiledPropertyRule := [$compiled_properties,*]))
  Elab.Command.elabCommand (← `(def $parents_name : List ModelRelationFact := [$parent_terms,*]))
  let template_terms : Array (TSyntax `term) := atom_template_declarations.map fun name => ⟨(mkIdent name).raw⟩
  let config_templates_name := mkIdent `compiled_project_config_templates
  Elab.Command.elabCommand (← `(def $config_templates_name : List AtomTemplate :=
    ([$template_terms,*] : List AtomTemplate).filter fun template =>
      template.scope == .project_config ||
        template.ref.name.startsWith (project_config_atom_parent.source ++ "//")))
  Elab.Command.elabCommand (← `(#eval verify_compiled_entities
    $parents_name $properties_name $config_templates_name))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  let manifest_terms : Array (TSyntax `term) := general_manifests.map fun name => ⟨(mkIdent name).raw⟩
  let axis_terms : Array (TSyntax `term) := axes.map fun entry => ⟨(mkIdent entry.2).raw⟩
  let counterpart_terms : Array (TSyntax `term) := counterparts.map fun name => ⟨(mkIdent name).raw⟩
  for (path, _) in relation_parents do
    unless relations.any (·.1 == path) do
      throwError "{path}: a reverse uses its original Relation's parent"
  Elab.Command.liftTermElabM do
    for counterpart in counterparts do
      let original := mkApp (mkConst ``RelationCounterpart.original) (mkConst counterpart)
      unless ← relations.anyM (fun (_, declaration) => Meta.isDefEq original (mkConst declaration)) do
        throwError "{counterpart}: the reverse must refer to a declared original Relation"
  let relation_terms ← relations.mapM fun (path, declaration) => do
    let #[(_, parent)] := relation_parents.filter (·.1 == path)
      | throwError "{path}: expected one declared Model parent for the Relation"
    `(($(mkIdent declaration), $(mkIdent parent)))
  Elab.Command.elabCommand (← `(#eval verify_model_tree
    [$parent_terms,*] [$manifest_terms,*] [$node_terms,*] [$property_terms,*] $properties_name [$axis_terms,*]
    [$relation_terms,*] [$counterpart_terms,*] [$template_terms,*]))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  logInfo m!"PASS {template_checks.size} Manifest declarations checked by {manifest_validation_pattern.rules.length} registered template validators ({properties.size} Properties)"

end Anechoic.ManifestChecks
