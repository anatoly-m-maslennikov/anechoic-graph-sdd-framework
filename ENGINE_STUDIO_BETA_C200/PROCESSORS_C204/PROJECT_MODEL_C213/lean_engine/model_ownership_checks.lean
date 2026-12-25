import model_tree
import entity_validation
import manifest_source_checks
import formal_statement_syntax

namespace Anechoic.ManifestChecks

open Lean Anechoic.Model Anechoic.RelationModel

private def source_template_kinds : List (String × List Name) := [
  ("declaration", [``Anechoic.Model.Declaration, ``PatternDeclaration, ``Project, ``Graph, ``AllowedValue]),
  ("model_declaration", [``Model, ``ProjectModel]),
  ("node_declaration", [``Node]),
  ("property_declaration", [``PropertyDeclaration]),
  ("derived_property_declaration", [``PropertyDeclaration]),
  ("axis_declaration", [``AxisDeclaration]),
  ("constraint_declaration", [``InstanceConstraint, ``PopulationConstraint]),
  ("lifecycle_declaration", [``LifecycleDeclaration]),
  ("relation_declaration", [``Relation]),
  ("derived_relation_declaration", [``Relation, ``RelationCounterpart])
]

private def known_declaration_kinds : List Name :=
  (source_template_kinds.flatMap Prod.snd).eraseDups

private def source_declaration_issue (template : String) (declared : Option String)
    (resolved : Option Name) : Option String :=
  if declared == some "supporting" then
    if !["declaration", "constraint_declaration"].contains template || resolved.isSome then
      some "supporting source must use a supporting template and contain no canonical declaration"
    else none
  else do
    let some (_, kinds) := source_template_kinds.find? (·.1 == template)
      | return s!"no canonical declaration rule for template {template}"
    if declared.isNone && ["declaration", "model_declaration", "constraint_declaration"].contains template then
      return s!"template {template} requires an explicit declaration kind"
    let expected := kinds.filter fun kind =>
      declared.all (fun value => Name.str kind.getPrefix value == kind)
    if expected.isEmpty then
      return s!"declaration kind {declared} is invalid for template {template}"
    if !resolved.any expected.contains then
      return s!"expected a canonical declaration of type {expected}, found {resolved}"
    none

#guard (source_declaration_issue "node_declaration" none (some ``Node)).isNone
#guard (source_declaration_issue "node_declaration" none (some ``PropertyDeclaration)).isSome
#guard (source_declaration_issue "property_declaration" none (some ``PropertyDeclaration)).isNone
#guard (source_declaration_issue "declaration" none (some ``Node)).isSome
#guard (source_declaration_issue "declaration" (some "supporting") none).isNone
#guard (source_declaration_issue "declaration" (some "supporting") (some ``Node)).isSome
#guard (source_declaration_issue "constraint_declaration" (some "InstanceConstraint")
  (some ``PopulationConstraint)).isSome
#guard (source_declaration_issue "lifecycle_declaration" none (some ``LifecycleDeclaration)).isNone
#guard (source_declaration_issue "lifecycle_declaration" none (some ``Node)).isSome

private def declared_template (type : Expr) : Option Name :=
  match type with
  | .forallE _ _ body _ =>
    (declared_template body).filter (fun name =>
      name == ``InstanceConstraint || name == ``PopulationConstraint)
  | _ =>
    match type.getAppFn with
    | .const name _ => if known_declaration_kinds.contains name then some name else none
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
  let rules := declaration_validation_pattern.rules
  for kind in known_declaration_kinds do
    unless rules.any (·.kind == kind) do
      throwError "{kind}: missing Model validator"
  for rule in rules do
    unless known_declaration_kinds.contains rule.kind do
      throwError "{rule.kind}: registered validator has no source template"
    let some validator := env.find? rule.validator
      | throwError "{rule.kind}: unknown Declaration validator {rule.validator}"
    unless validation_target validator.type == some rule.kind do
      throwError "{rule.kind}: {rule.validator} must be a Model validation for this template"

private def check_template (source : BlockOrigin) (kind : Option Name) :
    Elab.Command.CommandElabM Unit := do
  let is_relation_template := ["relation_declaration", "derived_relation_declaration"].contains source.template
  if is_relation_template != (source.group_name == `relation_catalog) then
    throwError "{source.manifest}: Relation template and catalog placement disagree"
  if let some issue := source_declaration_issue source.template source.declaration_kind kind then
    throwError "{source.manifest}: {issue}"

private def manifest_commands (path : System.FilePath) (code : String) :
    Elab.Command.CommandElabM (List Syntax) := do
  let env ← getEnv
  let options ← getOptions
  let input := Parser.mkInputContext code path.toString
  let mut state : Parser.ModuleParserState := {}
  let mut commands := #[]
  repeat
    let (command, next, messages) := Parser.parseCommand input { env, options } state {}
    if messages.hasErrors then
      throwError "{path}: could not parse Declaration commands"
    if command.isOfKind `Lean.Parser.Command.eoi then break
    state := next
    commands := commands.push command
  return commands.toList

private def command_kinds (commands : List Syntax) : List Name :=
  commands.filterMap fun command =>
    if command.isOfKind `Lean.Parser.Command.declaration then some command[1].getKind
    else if [`Lean.Parser.Command.namespace, `Lean.Parser.Command.end,
        `Lean.Parser.Command.open].contains command.getKind then none
    else some command.getKind

private def enclosing_namespaces : Name → List Name
  | .anonymous => [.anonymous]
  | name@(.str parent _) | name@(.num parent _) => name :: enclosing_namespaces parent

private def declaration_scopes (commands : List Syntax) : List (List String) := Id.run do
  let mut scopes : List (Name × List Name) := [(.anonymous, [])]
  let mut declarations := []
  for command in commands do
    let (current, opened) := scopes.head!
    match command.getKind with
    | `Lean.Parser.Command.namespace =>
      scopes := (current ++ command[1].getId, opened) :: scopes
    | `Lean.Parser.Command.section =>
      scopes := (current, opened) :: scopes
    | `Lean.Parser.Command.end =>
      scopes := scopes.tail
    | `Lean.Parser.Command.open =>
      if command[1].isOfKind `Lean.Parser.Command.openSimple then
        let names := command[1][0].getArgs.toList.map Syntax.getId
        let candidates := (enclosing_namespaces current).flatMap fun parent =>
          names.map (parent ++ ·)
        scopes := (current, candidates ++ opened) :: scopes.tail
    | `Lean.Parser.Command.declaration =>
      declarations := ((enclosing_namespaces current ++ opened).map Name.toString) :: declarations
    | _ => pure ()
  return declarations.reverse

private def parent_namespace_issue (namespaces : List String) (scopes : List (List String)) : Option String :=
  if scopes.all (fun scope => namespaces.any scope.contains) then none
  else some s!"open the wider parent namespace {namespaces} before declaring the Declaration"

#guard (parent_namespace_issue ["Anechoic.Model.Atom"] [["Anechoic.Model.Atom", "Anechoic.Model"]]).isNone
#guard (parent_namespace_issue ["Anechoic.Model.Atom"] [["Anechoic.Model"]]).isSome
#guard (parent_namespace_issue ["Anechoic.Model.Atom"] [["Anechoic.Model.Atom"], ["Anechoic.Model"]]).isSome

run_cmd do
  let parent := ["Model.Parent"]
  for (source, valid) in [
    ("open Model.Parent\ndef child := 1", true),
    ("namespace Model.Parent\ndef child := 1\nend Model.Parent", true),
    ("def child := Model.Parent.value\nopen Model.Parent", false),
    ("section\nopen Model.Parent\nend\ndef child := 1", false),
    ("-- open Model.Parent\ndef child := 1", false)] do
    let commands ← manifest_commands "parent-open-fixture.lean" source
    unless (parent_namespace_issue parent (declaration_scopes commands)).isNone == valid do
      throwError "Incorrect wider parent namespace check for {source}"

private def check_property_commands (path : System.FilePath) :
    Elab.Command.CommandElabM Unit := do
  let evidence ← manifest_evidence path
  let carrier := (path.parent.getD ".") / evidence.carrier
  let text ← IO.FS.readFile carrier
  let source ← IO.ofExcept (Stage2.formal_lean_source text "Formal Declaration")
  let commands ← manifest_commands path (manifest_code_and_imports source).1
  if let some issue := property_manifest_validation.check (command_kinds commands) then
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


private def check_authority_template (source : BlockOrigin) (kind decl_name : Name) :
    Elab.Command.CommandElabM Unit := Elab.Command.liftTermElabM do
  let declaration := mkConst decl_name
  let expected :=
    if kind == ``PropertyDeclaration then
      some (mkApp (mkConst ``property_declaration_template_id) declaration)
    else if kind == ``Relation then
      some (mkApp (mkConst ``relation_declaration_template_id) declaration)
    else if kind == ``RelationCounterpart then
      let reverse := mkApp (mkConst ``RelationCounterpart.source) declaration
      some (mkApp (mkConst ``relation_declaration_template_id) reverse)
    else none
  match expected with
  | some expected =>
    let .lit (.strVal expected) ← normalize_value expected
      | throwError "{source.manifest}: could not resolve its Authority template"
    unless source.template == expected do
      throwError "{source.manifest}: Authority requires template {expected}, found {source.template}"
  | none => pure ()

private def resolve_property_owner (path : System.FilePath) (property : Name) (kind : String)
    (references : Array (Name × Expr)) (owner : Expr) : MetaM Name := do
  let some parent ← resolve_reference references owner
    | throwError "{path}: {property}: unknown {kind} owner"
  unless (← Meta.zetaReduce owner).getUsedConstants.contains parent do
    throwError "{path}: {property}: use the direct owner's declaration {parent}"
  return parent

run_cmd Elab.Command.liftTermElabM do
  for (parent, projection, kind) in [(``atom, ``Node.ref, "Node"),
      (``Atom.Header.revision, ``PropertyDeclaration.ref, "Property")] do
    let reference := mkApp (mkConst projection) (mkConst parent)
    let copy ← normalize_value reference
    let providers := #[(parent, copy)]
    let resolved ← resolve_property_owner "<fixture>" `child kind providers reference
    unless resolved == parent do throwError "The declared owner must resolve"
    let failure ← try
      let _ ← resolve_property_owner "<fixture>" `child kind providers copy
      pure none
    catch error => pure (some (← error.toMessageData.toString))
    unless failure.any (·.contains "use the direct owner's declaration") do
      throwError "A copied {kind} owner must fail the dependency check"

private def node_declares_root (node : Node) (property : PropertyDeclaration) : Bool :=
  node.properties.contains property.property.name

private def check_root_property (path : System.FilePath) (name : Name) (property : Expr)
    (node_refs : Array (Name × Expr)) (owner : Expr) : MetaM Unit := do
  let node ← resolve_property_owner path name "Node" node_refs owner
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
      let reference ← normalize_value (mkApp (mkConst ``PropertyDeclaration.ref) property)
      if let some previous ← resolve_reference property_refs reference then
        throwError "{path}: {name}: duplicate Property reference already declared by {previous}"
      property_refs := property_refs.push (name, reference)

    for (origin, name) in properties do
      let property := mkConst name
      let path := origin.manifest
      let subject := mkApp (mkConst ``PropertyDeclaration.subject) property
      let resolved_subject ← Meta.whnf subject
      if resolved_subject.isAppOfArity ``PropertySubject.owned 1 then
        let owner ← Meta.whnf resolved_subject.appArg!
        if owner.isAppOfArity ``PropertyOwner.property 1 then
          let parent ← resolve_property_owner path name "Property" property_refs owner.appArg!
          if parent == ``Atom.Header.relations then
            throwError "{path}: {name}: Header.Relations keys must come from the Relation catalog"
        else if owner.isAppOfArity ``PropertyOwner.node 1 then
          check_root_property path name property node_refs owner.appArg!
        else
          throwError "{path}: {name}: could not resolve Property owner"
      else unless resolved_subject.isConstOf ``PropertySubject.global do
        throwError "{path}: {name}: could not resolve Property subject"

      let after ← Meta.whnf (mkApp (mkConst ``PropertyDeclaration.after) property)
      if after.isAppOfArity ``Option.some 2 then
        let some sibling ← resolve_reference property_refs after.appArg!
          | throwError "{path}: {name}: after points to an unknown Property"
        let sibling_subject := mkApp (mkConst ``PropertyDeclaration.subject) (mkConst sibling)
        unless ← Meta.isDefEq (← normalize_value subject) (← normalize_value sibling_subject) do
          throwError "{path}: {name}: after must point to a sibling Property"
      else unless after.isAppOfArity ``Option.none 1 do
        throwError "{path}: {name}: could not resolve after reference"

private def compile_property_term (name : Name) (allowed_values : Array Name) : Elab.Command.CommandElabM (TSyntax `term) := do
  let format ← Elab.Command.liftTermElabM do
    let declaration := mkApp (mkConst ``PropertyDeclaration.value) (mkConst name)
    Meta.whnf (mkApp (mkConst ``ValueDeclaration.format) declaration)
  let codec ← match format with
    | .const ``String _ => pure ``string_value_codec
    | .const ``Nat _ => pure ``nat_value_codec
    | .const ``Int _ => pure ``int_value_codec
    | .const ``Bool _ => pure ``bool_value_codec
    | .const ``Empty _ => pure ``empty_value_codec
    | .const ``AtomFamily _ => pure ``atom_family_value_codec
    | _ => throwError "{name}: no declared JSON codec for Property format {format}"
  let mut extensions : Array (TSyntax `term) := #[]
  for extension in allowed_values do
    let belongs ← Elab.Command.liftTermElabM do
      let type ← Meta.inferType (mkConst extension)
      Meta.isDefEq type.appArg! (mkConst name)
    if belongs then
      let expression : TSyntax `term := ⟨(mkIdent extension).raw⟩
      extensions := extensions.push (← `(($expression).value))
  `(compile_property_rule $(mkIdent name) $(mkIdent codec) (fun _ => [$extensions,*]))

private def node_manifest_import_issue (base : String) (placement : Option (String × String))
    (actual extra_imports : List String) : Option String := do
  let required := base :: (placement.toList.flatMap fun (parent, relation) => [parent, relation])
  if placement.isNone && !extra_imports.isEmpty then
    return "the canonical root uses only metamodel declarations"
  if !(decide extra_imports.Nodup) then
    return "duplicate additional import"
  if let some dependency := extra_imports.find? required.contains then
    return s!"additional import repeats required dependency {dependency}"
  if let some dependency := required.find? (fun provider => !actual.contains provider) then
    return s!"missing required dependency {dependency}"
  if let some dependency := extra_imports.find? (fun provider => !actual.contains provider) then
    return s!"unused additional import {dependency}"
  if let some dependency := actual.find? (fun provider =>
      !required.contains provider && !extra_imports.contains provider) then
    return s!"undeclared additional dependency {dependency}"
  none

#guard (node_manifest_import_issue "base" none ["base"] []).isNone
#guard (node_manifest_import_issue "base" none ["base", "other"] ["other"]).isSome
#guard (node_manifest_import_issue "base" (some ("parent", "relation"))
  ["relation", "base", "parent", "shared"] ["shared"]).isNone
#guard (node_manifest_import_issue "base" (some ("parent", "relation"))
  ["relation", "base", "grandparent"] ["grandparent"]).isSome
#guard (node_manifest_import_issue "base" (some ("parent", "relation")) ["base", "parent"] []).isSome
#guard (node_manifest_import_issue "base" (some ("parent", "relation"))
  ["base", "parent", "relation", "shared"] []).isSome
#guard (node_manifest_import_issue "base" (some ("parent", "relation"))
  ["base", "parent", "relation"] ["unused"]).isSome

private def manifest_import_path (path : System.FilePath) : String :=
  let key := path.toString
  if key.startsWith "./" then (key.drop 2).toString else key

private def dependency_owner (owners : Std.HashMap Name String) (authored_unowned : Std.HashSet Name) :
    Name → Option String
  | .anonymous => none
  | name@(.str parent _) | name@(.num parent _) =>
    if authored_unowned.contains name then none
    else owners[name]?.orElse fun _ => dependency_owner owners authored_unowned parent

#guard dependency_owner (({} : Std.HashMap Name String).insert `node "node.md") {} `node.match_1 ==
  some "node.md"
#guard (dependency_owner (({} : Std.HashMap Name String).insert `node "node.md")
  (({} : Std.HashSet Name).insert `node.unowned) `node.unowned.match_1).isNone

private def source_origin (origins : Array BlockOrigin) (module_name declaration : Name) :
    Elab.Command.CommandElabM (Option BlockOrigin) := do
  if (← findDeclarationRanges? declaration).isNone then return none
  return origins.find? (·.module_name == module_name)

private def model_source (origin : BlockOrigin) : Bool :=
  origin.group_name == `model_manifests || origin.group_name == `relation_catalog

private def model_declaration (origin : BlockOrigin) (declaration : ConstantInfo) : Bool :=
  if model_source origin then true
  else if origin.group_name != `project_kinds && origin.group_name != `anechoic_project_model then false
  else match declaration with
  | .defnInfo _ => (declared_template declaration.type).isSome || declaration.type.isConstOf ``ModelRelationFact
  | _ => false

private def model_modules (origins : Array BlockOrigin) : List Name :=
  (origins.toList.filterMap fun origin =>
    if [`lean_edsl, `anechoic_abstract_model].contains origin.group_name then none else some origin.module_name) ++
    [`model_manifests, `relation_catalog]

private def manifest_dependencies (env : Environment)
    (owners : Std.HashMap Name String) (authored_unowned : Std.HashSet Name)
    (origins : Array BlockOrigin) : Std.HashMap String (Array String) := Id.run do
  let mut graph := {}
  for module_name in model_modules origins do
    let some index := env.getModuleIdx? module_name | continue
    for declaration in env.header.moduleData[index]!.constants do
      let some owner := dependency_owner owners authored_unowned declaration.name | continue
      let references := declaration.type.getUsedConstants ++
        (declaration.value?.map Expr.getUsedConstants).getD #[]
      for reference in references do
        let provider := (dependency_owner owners authored_unowned reference).orElse fun _ => do
          let index ← env.getModuleIdxFor? reference
          let module_name := env.header.moduleNames[index]!
          if module_name.getRoot == `Init || module_name.getRoot == `Lean then none
          else if metamodel_sources.any (·.1 == module_name) ||
              origins.any (fun origin => origin.module_name == module_name && !model_source origin) then
            some "metamodel"
          else some (module_name.toString ++ ".lean")
        if let some provider := provider then
          let previous := graph[owner]?.getD #[]
          if owner != provider && !previous.contains provider then
            graph := graph.insert owner (previous.push provider)
  return graph

private partial def dependency_path (graph : Std.HashMap String (Array String)) (target : String)
    (pending : List String) (seen : Std.HashSet String := {}) : Bool :=
  match pending with
  | [] => false
  | provider :: rest =>
    if provider == target then true
    else if seen.contains provider then dependency_path graph target rest seen
    else dependency_path graph target ((graph[provider]?.getD #[]).toList ++ rest) (seen.insert provider)

#guard dependency_path
  (({} : Std.HashMap String (Array String)).insert "extra" #["node"]) "node" ["extra"]
#guard !(dependency_path
  (({} : Std.HashMap String (Array String)).insert "extra" #["base"]) "node" ["extra"])

private def dependency_text (field : Name) (declaration : Expr) : MetaM String := do
  let .lit (.strVal value) ← normalize_value (mkApp (mkConst field) declaration)
    | throwError "Model dependency requires a concrete {field}"
  return value

private def import_property_address (ref : PropertyRef) : String :=
  String.intercalate "." (ref.node.toList.map NodeRef.name ++ ref.path)

private def import_property_address_of (property : PropertyDeclaration) : String :=
  import_property_address property.ref

private def import_subject_parent (subject : PropertySubject) : String :=
  match subject with
  | .owned (.node owner) => owner.name
  | .owned (.property owner) => import_property_address owner
  | .global => "Model"

private def import_property_parent (property : PropertyDeclaration) : String :=
  import_subject_parent property.subject

private def direct_manifest_imports (origins : Array BlockOrigin) :
    Elab.Command.CommandElabM (Std.HashMap Name String × Std.HashMap String (List String)) := do
  let env ← getEnv
  let modules := (origins.map (·.module_name)).toList.eraseDups
  let mut owners : Std.HashMap Name String := {}
  let mut unowned : Std.HashSet Name := {}
  let mut declarations : Array ConstantInfo := #[]
  for module_name in modules do
    let some index := env.getModuleIdx? module_name
      | throwError "Missing compiled Declaration module {module_name}"
    for declaration in env.header.moduleData[index]!.constants do
      if (← findDeclarationRanges? declaration.name).isNone then continue
      if let some origin ← source_origin origins module_name declaration.name then
        owners := owners.insert declaration.name (manifest_import_path origin.manifest)
        declarations := declarations.push declaration
      else
        unowned := unowned.insert declaration.name
  let mut imports : Std.HashMap String (List String) := {}
  for declaration in declarations do
    let source := owners[declaration.name]!
    let referenced := declaration.type.getUsedConstants ++ (declaration.value?.map Expr.getUsedConstants).getD #[]
    let providers := referenced.toList.filterMap (dependency_owner owners unowned)
    imports := imports.insert source ((imports[source]?.getD []) ++ providers.filter (· != source))
  return (owners, imports)

private def wider_manifest_imports (placements property_placements : List (String × String × String))
    (direct : List (String × List String)) :
    Except String (List (String × List String) × Std.HashMap String String) := do
  let mut imports : Std.HashMap String (List String) := {}
  let mut parents : Std.HashMap String String := {}
  for (key, providers) in direct do
    imports := imports.insert key providers
  let mut placement_owners : Std.HashMap String String := ({} : Std.HashMap String String).insert "Model" "model-declaration.md"
  placement_owners := placement_owners.insert "ProjectModel" "project-model-declaration.md"
  let some relation_template := Stage2.lookup_template .spec .model "relation_declaration"
    | throw "Missing compiled Relation Declaration template"
  placement_owners := placement_owners.insert relation_template.address "relation-declaration.md"
  for (path, address, _) in placements ++ property_placements do
    placement_owners := placement_owners.insert address path
  placement_owners := placement_owners.insert relation_classifier "relation-declarations-declaration.md"
  for (path, _, parent) in placements ++ property_placements do
    if let some provider := placement_owners[parent]? then
      if provider != path then
        imports := imports.insert path (provider :: imports[path]?.getD [])
        parents := parents.insert path provider
    else
      throw s!"{path}: no formal Declaration owns wider parent {parent}"
  return (direct.map (fun (path, _) => (path, (imports[path]?.getD []).eraseDups)), parents)

private def manifest_import_issue (expected actual : List String) : Option String :=
  if !actual.Nodup then some "repeated Declaration import"
  else if let missing@(_ :: _) := expected.filter (!actual.contains ·) then
    some s!"missing Declaration imports {missing}"
  else if let extra@(_ :: _) := actual.filter (!expected.contains ·) then
    some s!"unneeded or unknown Declaration imports {extra}"
  else none

#guard (manifest_import_issue ["parent", "property"] ["property", "parent"]).isNone
#guard (manifest_import_issue ["parent", "property"] ["parent"]).isSome
#guard (manifest_import_issue ["parent"] ["grandparent"]).isSome
#guard (manifest_import_issue ["parent"] ["parent", "unrelated"]).isSome
#guard (manifest_import_issue ["parent"] ["parent", "parent"]).isSome

private def collect_manifest_statements (origins : Array BlockOrigin) :
    Elab.Command.CommandElabM String := do
  let env ← getEnv
  let options ← getOptions
  let mut manifests := #[]
  for file in (origins.map (·.manifest)).toList.eraseDups do
    let evidence ← manifest_evidence file
    let carrier := file.parent.getD "." / evidence.carrier
    let source ← IO.FS.readFile carrier
    let [before, after] := source.splitOn "\n## Formal Declaration\n\n```lean\n"
      | throwError "{carrier}: expected one Formal Declaration"
    let code := (after.splitOn "\n```").head!
    let (body, _) := manifest_code_and_imports code
    let offset := (before.splitOn "\n").length + 3 +
      (code.splitOn "\n").length - (body.splitOn "\n").length
    let statements ← IO.ofExcept (FormalStatementSyntax.collect env options carrier.toString body)
    let statements := statements.map fun row => { row with line := row.line + offset }
    manifests := manifests.push (manifest_import_path file, statements)
  return (toJson manifests).compress

private def emit_boilerplate_input (raw : Option String)
    (placements : List (String × String × String)) : IO Unit := do
  if let (some data, some output) ← pure (raw, ← IO.getEnv "ANECHOIC_BOILERPLATE_INPUT") then
    let statements ← IO.ofExcept (Json.parse data)
    IO.FS.writeFile output ((Json.mkObj [("declarations", statements), ("placements", toJson placements)]).compress ++ "\n")

private def check_manifest_import_lists (metadata : String)
    (placements property_placements : List (String × String × String)) (statements : Option String) :
    IO Unit := do
  let rows : List (String × String × List String × List String × List String × List (List String)) ←
    IO.ofExcept (Json.parse metadata >>= fromJson?)
  let (required, parents) ← IO.ofExcept (wider_manifest_imports placements property_placements
    (rows.map fun (path, _, _, direct, _, _) => (path, direct)))
  let mut headers : Std.HashMap String (String × List String) := {}
  let mut paths : Std.HashMap String String := {}
  let mut parent_namespaces : Std.HashMap String (List String) := {}
  let mut declaration_namespaces : Std.HashMap String (List (List String)) := {}
  for (path, module_import, imports, _, namespaces, scopes) in rows do
    parent_namespaces := parent_namespaces.insert path namespaces
    declaration_namespaces := declaration_namespaces.insert path scopes
    if let some previous := paths[module_import]? then
      unless previous == path do
        throw (IO.userError s!"{path}: Declaration module {module_import} also names {previous}")
    paths := paths.insert module_import path
    headers := headers.insert path (module_import, imports)
  let mut issues := []
  for (path, providers) in required do
    let some (_, actual) := headers[path]?
      | throw (IO.userError s!"{path}: no authored Declaration import header")
    let expected ← providers.mapM fun provider => do
      let some (name, _) := headers[provider]?
        | throw (IO.userError s!"{path}: no module name for required Declaration {provider}")
      pure name
    if let some issue := manifest_import_issue expected actual then
      issues := s!"{path}: {issue}" :: issues
    if let some parent := parents[path]? then
      let namespaces := parent_namespaces[parent]?.getD []
      let scopes := declaration_namespaces[path]?.getD []
      if let some issue := parent_namespace_issue namespaces scopes then
        issues := s!"{path}: {issue} from {parent}" :: issues
  unless issues.isEmpty do
    throw (IO.userError (String.intercalate "\n" issues.reverse))
  emit_boilerplate_input statements (placements ++ property_placements)
  IO.println s!"PASS explicit imports for {required.length} Model Declarations"

private def check_manifest_imports (origins : Array BlockOrigin)
    (placement_facts : Array (System.FilePath × Name)) (manifests : Array Name)
    (properties : Array (BlockOrigin × Name)) :
    Elab.Command.CommandElabM Unit := do
  let (owners, imports) ← direct_manifest_imports origins
  let edsl := (origins.filter (·.group_name == `lean_edsl)).toList.map
    (fun origin => manifest_import_path origin.manifest)
  let env ← getEnv
  let rows ← origins.toList.mapM fun origin => do
    let path := manifest_import_path origin.manifest
    let explicit := if origin.template == "node_declaration" then ["property-declaration.md"] else []
    let providers := imports[path]?.getD []
    let direct := if [`lean_edsl, `anechoic_abstract_model].contains origin.group_name then providers
      else providers.filter (!edsl.contains ·)
    let some index := env.getModuleIdx? origin.module_name
      | throwError "{path}: missing compiled Declaration module"
    let declarations := env.header.moduleData[index]!.constants.toList.filter fun decl =>
      owners[decl.name]? == some path
    let canonical := declarations.filter fun decl => (declared_template decl.type).isSome
    let namespaces := ((if canonical.isEmpty then declarations else canonical).map fun decl =>
      (privateToUserName decl.name).getPrefix.toString).eraseDups
    let evidence ← manifest_evidence origin.manifest
    let carrier := origin.manifest.parent.getD "." / evidence.carrier
    let text ← IO.FS.readFile carrier
    let code ← IO.ofExcept (Stage2.formal_lean_source text "Formal Declaration")
    let scopes := declaration_scopes (← manifest_commands origin.manifest (manifest_code_and_imports code).1)
    return (path, origin.module_import, origin.declared_imports, explicit ++ direct, namespaces, scopes)
  let metadata := Syntax.mkStrLit (toJson rows.eraseDups).compress
  let placements ← placement_facts.mapM fun (path, name) => do
    let key := Syntax.mkStrLit (manifest_import_path path)
    let fact := mkIdent name
    `(($key, ($fact).source, ($fact).target))
  let manifest_placements ← manifests.mapM fun name => do
    let some owner := owners[name]? | throwError "{name}: missing Declaration placement owner"
    let key := Syntax.mkStrLit owner
    let manifest := mkIdent name
    `(($key, ($manifest).parent_fact.source, ($manifest).parent_fact.target))
  let placements := placements ++ manifest_placements
  let property_placements ← properties.mapM fun (origin, name) => do
    let key := Syntax.mkStrLit (manifest_import_path origin.manifest)
    let property := mkIdent name
    `(($key, import_property_address_of $property, import_property_parent $property))
  let statements ← if (← IO.getEnv "ANECHOIC_BOILERPLATE_INPUT").isSome then do
      let raw := Syntax.mkStrLit (← collect_manifest_statements origins)
      `(some $raw)
    else `(none)
  Elab.Command.elabCommand (← `(#eval check_manifest_import_lists $metadata
    [$placements,*] [$property_placements,*] $statements))

private structure RelationBinding where
  path : String
  name : String
  authority : String
  counterpart_of : Option String
  deriving ToJson

private def check_relation_bindings (actual : List RelationBinding) : IO Unit := do
  let names := actual.map (·.name)
  unless names.Nodup && names.isPerm (Anechoic.RelationModel.relation_catalog.map (·.name)) do
    throw (IO.userError "Relation catalog does not match the compiled Declaration declarations")
  IO.FS.writeFile "inventory.json" (toJson (actual.reverse)).pretty

private def checked_relation_catalog (owners : Std.HashMap Name String)
    (relations : Array (System.FilePath × Name)) (counterparts : Array Name) :
    MetaM (Std.HashMap String (String × Expr)) := do
  let mut relation_catalog : Std.HashMap String (String × Expr) := {}
  let mut original_values : Std.HashMap String Expr := {}
  let originals : Array (String × Expr × Option Expr) := relations.map fun (path, name) =>
    (manifest_import_path path, mkConst name, none)
  let reverse_directions : Array (String × Expr × Option Expr) := counterparts.map fun name =>
    let reverse := mkConst name
    (owners[name]?.getD "", mkApp (mkConst ``RelationCounterpart.source) reverse,
      some (mkApp (mkConst ``RelationCounterpart.original) reverse))
  let mut bindings : List RelationBinding := []
  for (provider, value, original) in originals ++ reverse_directions do
    let relation_name ← dependency_text ``Relation.name value
    let authority ← dependency_text ``Relation.authority value
    relation_catalog := relation_catalog.insert relation_name (provider, value)
    let original_name ← original.mapM fun embedded => do
      let name ← dependency_text ``Relation.name embedded
      let some canonical := original_values[name]?
        | throwError "{provider}: counterpart {relation_name} names an undeclared original {name}"
      unless ← Meta.isDefEq embedded canonical do
        throwError "{provider}: counterpart {relation_name} must reverse the declared original {name}"
      pure name
    if original.isNone then original_values := original_values.insert relation_name value
    bindings := ⟨provider, relation_name, authority, original_name⟩ :: bindings
  check_relation_bindings bindings
  return relation_catalog

private def stale_contains_for_check : RelationCounterpart :=
  { contains with original := { is_contained_by with acyclic := !is_contained_by.acyclic } }

run_cmd Elab.Command.liftTermElabM do
  let invalid := checked_relation_catalog {} #[("fixture.md", ``is_contained_by)] #[``stale_contains_for_check]
  let issue ← try pure (some (← invalid)) catch error => do
    let detail ← error.toMessageData.toString
    unless (detail.splitOn "must reverse the declared original").length > 1 do throw error
    pure none
  unless issue.isNone do throwError "A Counterpart accepted different metadata from its original"

private def check_node_dependencies (owners : Std.HashMap Name String) (authored_unowned : Std.HashSet Name)
    (origins : Array BlockOrigin)
    (nodes : Array Name)
    (parent_facts relations : Array (System.FilePath × Name)) (counterparts : Array Name) :
    Elab.Command.CommandElabM Unit := Elab.Command.liftTermElabM do
  let env ← getEnv
  let graph := manifest_dependencies env owners authored_unowned origins
  let base := "metamodel"
  let root := "model-declaration.md"
  let root_ref ← dependency_text ``Model.address (mkConst ``anechoic_model)
  let mut placements : Std.HashMap String (Array (System.FilePath × Name)) := {}
  for entry in parent_facts do
    let source ← dependency_text ``ModelRelationFact.source (mkConst entry.2)
    placements := placements.insert source ((placements[source]?.getD #[]).push entry)
  let relation_catalog ← checked_relation_catalog owners relations counterparts
  let graph_ref ← dependency_text ``Graph.name (mkConst ``graph)
  let node_ref ← dependency_text ``ModelRelationFact.source (mkConst ``node_parent)
  let mut targets := #[(root, root_ref), ("graph-declaration.md", graph_ref), ("node-declarations-declaration.md", node_ref)]
  for node in nodes do
    let some provider := owners[node]? | throwError "Missing Node Declaration owner for {node}"
    let reference ← dependency_text ``NodeRef.name (mkApp (mkConst ``Node.ref) (mkConst node))
    targets := targets.push (provider, reference)
  for (manifest, source) in targets do
    let placement ← if manifest == root then
      unless (placements[source]?.getD #[]).isEmpty do
        throwError "{manifest}: the canonical root cannot declare a parent"
      pure none
    else do
      let #[(owner, name)] := placements[source]?.getD #[]
        | throwError "{manifest}: expected one direct parent relation for {source}"
      unless manifest_import_path owner == manifest do
        throwError "{manifest}: its placement belongs in the same Declaration"
      let fact := mkConst name
      let parent ← dependency_text ``ModelRelationFact.target fact
      let parent_provider ← if parent == root_ref then pure root else do
        let #[(path, _)] := placements[parent]?.getD #[]
          | throwError "{manifest}: direct parent {parent} has no unique Declaration"
        pure (manifest_import_path path)
      let relation := mkApp (mkConst ``ModelRelationFact.relation) fact
      let relation_name ← dependency_text ``Relation.name relation
      let some (relation_provider, canonical_relation) := relation_catalog[relation_name]?
        | throwError "{manifest}: unknown placement Relation {relation_name}"
      unless ← Meta.isDefEq relation canonical_relation do
        throwError "{manifest}: placement must use the canonical Relation {relation_name}"
      pure (some (parent_provider, relation_provider))
    let extra_imports := (← manifest_evidence (System.FilePath.mk manifest)).extra_imports.getD []
    let actual := (graph[manifest]?.getD #[]).toList
    if let some unowned := actual.find? (["model_manifests.lean", "relation_catalog.lean"].contains ·) then
      throwError "{manifest}: reference in {unowned} has no source Declaration"
    if let some issue := node_manifest_import_issue base placement actual extra_imports then
      throwError "{manifest}: {issue}; resolved imports: {actual}"
    if dependency_path graph manifest actual then
      throwError "{manifest}: cyclic Declaration dependency"
  logInfo m!"PASS Declaration imports for {targets.size} Node, classifier, and root Declarations"

private def base_declaration_owners : List (Name × List Name) := [
  (`lean_edsl, [``Cardinality, ``ValueDeclaration, ``RootProperties]),
  (`anechoic_abstract_model, [``Anechoic.AbstractModel.Node, ``Anechoic.AbstractModel.Property,
    ``Anechoic.AbstractModel.Relation, ``Anechoic.AbstractModel.Axis, ``Validation]),
  (`project_kinds, [``Node, ``Property, ``Relation, ``AxisDeclaration]),
  (`anechoic_project_model, [``Anechoic.Model.Declaration, ``Model, ``ProjectModel])
]

private def require_layer_ownership (env : Environment) (origins : Array BlockOrigin) :
    Elab.Command.CommandElabM Unit := do
  for (module_name, declarations) in base_declaration_owners do
    for name in declarations do
      let some index := env.getModuleIdxFor? name
        | throwError "{name}: missing compiled declaration"
      let provider := env.header.moduleNames[index]!
      let group := (← source_origin origins provider name).map (·.group_name) |>.getD provider
      unless group == module_name do
        throwError "{name}: expected the declaration to belong to {module_name}"
  for (name, fields) in [
      (``Anechoic.AbstractModel.Node, [`name]),
      (``Anechoic.AbstractModel.Relation, [`name, `source, `target]),
      (``Anechoic.AbstractModel.Axis, [`name, `allowed_values]),
      (``Anechoic.AbstractModel.Property, [`name, `owner, `value_format, `value_cardinality])] do
    unless (getStructureFields env name).toList == fields do
      throwError "{name}: expected only the base fields {fields}"

-- The import check reduces the Model placements and Property owners for the whole corpus.
set_option maxHeartbeats 1500000 in
run_cmd do
  check_validation_pattern
  let origins ← manifest_origins
  let env ← getEnv
  require_layer_ownership env origins
  let abstract_sources := (origins.filter (·.group_name == `anechoic_abstract_model)).toList.map
    fun origin => manifest_import_path origin.manifest
  unless abstract_sources.isPerm
      ["node-declaration.md", "relation-declaration.md", "property-declaration.md", "axis-declaration.md",
        "validation-declaration.md"] do
    throwError "L2 must assemble Node, Relation, Property, Axis, and Validation"
  let mut base_names : List Name := []
  for (module_name, _) in metamodel_sources do
    let some index := env.getModuleIdx? module_name
      | throwError "Missing compiled metamodel module {module_name}"
    let mut names := env.header.moduleData[index]!.constants.toList.map
      (fun declaration => privateToUserName declaration.name)
    for native in ((origins.filter (·.group_name == module_name)).toList.map (·.module_name)).eraseDups do
      let some native_index := env.getModuleIdx? native
        | throwError "Missing compiled Declaration {native}"
      for declaration in env.header.moduleData[native_index]!.constants do
        if (← source_origin origins native declaration.name).any (!model_declaration · declaration) then
          names := privateToUserName declaration.name :: names
    for name in names do
      if let some previous := base_names.find? (·.isPrefixOf name) then
        throwError "{name}: {module_name} cannot extend the upstream declaration {previous}"
    base_names := base_names ++ names
  let mut entries : Array (System.FilePath × Name) := #[]
  let mut template_checks : Array (BlockOrigin × Name × Name) := #[]
  let mut allowed_values : Array Name := #[]
  let mut atom_template_declarations : Array Name := #[]
  let mut nodes : Array Name := #[]
  let mut parent_facts : Array (System.FilePath × Name) := #[]
  let mut constraint_facts : Array (System.FilePath × Name) := #[]
  let mut population_constraints : Array (System.FilePath × Name) := #[]
  let mut relation_parents : Array (System.FilePath × Name) := #[]
  let mut relations : Array (System.FilePath × Name) := #[]
  let mut general_manifests : Array Name := #[]
  let mut axes : Array (System.FilePath × Name) := #[]
  let mut counterparts : Array Name := #[]
  let mut properties : Array (BlockOrigin × Name) := #[]
  let mut dependency_owners : Std.HashMap Name String := {}
  let mut authored_unowned : Std.HashSet Name := {}
  for module_name in model_modules origins do
    let some index := env.getModuleIdx? module_name
      | throwError "Missing compiled module {module_name}"
    for declaration in env.header.moduleData[index]!.constants do
      let origin ← source_origin origins module_name declaration.name
      if origin.any (!model_declaration · declaration) || (origin.isNone &&
          module_name != `model_manifests && module_name != `relation_catalog) then continue
      let name := privateToUserName declaration.name
      if let some base_name := base_names.find? (·.isPrefixOf name) then
        throwError "{name}: only the metamodel may declare fields or definitions under {base_name}"
      if let .axiomInfo _ := declaration then
        throwError "{name}: axioms are not permitted in authored Declarations"
      let position ← findDeclarationRanges? declaration.name
      let kind := if (env.getProjectionFnInfo? declaration.name).isSome then none
        else declared_template declaration.type
      if let .thmInfo _ := declaration then
        if (← collectAxioms declaration.name).contains ``sorryAx then
          throwError "{name}: theorem depends on an unproved declaration"
      if position.isSome && origin.isNone then
        authored_unowned := authored_unowned.insert declaration.name
      if let some source := origin then
        let root := if source.group_name == `relation_catalog then `Anechoic.RelationModel else `Anechoic.Model
        dependency_owners := dependency_owners.insert declaration.name (manifest_import_path source.manifest)
        unless root.isPrefixOf name do
          throwError "{source.manifest}: {name} must be in namespace {root}"
        if declaration.type.isConstOf ``AtomTemplate then
          atom_template_declarations := atom_template_declarations.push declaration.name
        if declaration.type.isConstOf ``ModelRelationFact then
          if source.group_name == `relation_catalog then
            relation_parents := relation_parents.push (source.manifest, declaration.name)
          else
            let relation := mkApp (mkConst ``ModelRelationFact.relation) (mkConst declaration.name)
            let relation_name := mkApp (mkConst ``Relation.name) relation
            if ← Elab.Command.liftTermElabM (Meta.isDefEq relation_name (toExpr is_constraint_for.name)) then
              constraint_facts := constraint_facts.push (source.manifest, declaration.name)
            else
              parent_facts := parent_facts.push (source.manifest, declaration.name)
        if kind.isNone then
          if source.template == "node_declaration" then
            let type := declaration.type
            unless type.isConstOf ``PropertyRef || type.isConstOf ``ModelRelationFact ||
                type == mkApp (mkConst ``List [Level.zero]) (mkConst ``ModelRelationFact) do
              throwError "{source.manifest}: {name} is not a Node identity or direct Model relation"
        if let some kind := kind then
          if entries.any (·.1 == source.manifest) then
            throwError "{source.manifest}: expected one canonical Declaration declaration"
          let .defnInfo definition := declaration
            | throwError "{source.manifest}: {name} must be an ordinary Lean definition"
          if let .safe := definition.safety then pure ()
          else throwError "{source.manifest}: {name} must be a safe and total definition"
          let axioms ← collectAxioms declaration.name
          if axioms.contains ``sorryAx then
            throwError "{source.manifest}: {name} depends on an unproved declaration"
          let some template := declaration_validation_pattern.rules.find? (·.kind == kind)
            | throwError "{source.manifest}: Declaration template {kind} has no validation"
          check_authority_template source kind declaration.name
          template_checks := template_checks.push (source, declaration.name, template.validator)
          entries := entries.push (source.manifest, kind)
          if kind == ``AllowedValue then
            allowed_values := allowed_values.push declaration.name
          if kind == ``PropertyDeclaration then
            check_property_namespace source declaration.name
            properties := properties.push (source, declaration.name)
          if kind == ``Node then
            nodes := nodes.push declaration.name
          if kind == ``PopulationConstraint then
            population_constraints := population_constraints.push (source.manifest, declaration.name)
          if kind == ``Anechoic.Model.Declaration then
            general_manifests := general_manifests.push declaration.name
          if kind == ``AxisDeclaration then
            axes := axes.push (source.manifest, declaration.name)
          if kind == ``Relation then
            relations := relations.push (source.manifest, declaration.name)
          if kind == ``RelationCounterpart then
            counterparts := counterparts.push declaration.name
      else if kind.isSome then
        throwError "{name}: canonical declaration has no source Declaration"
  for origin in origins do
    if model_source origin || entries.any (·.1 == origin.manifest) then
      check_template origin ((entries.find? (·.1 == origin.manifest)).map Prod.snd)
  let checks ← template_checks.mapM fun (source, declaration, validator) => do
    let origin := Syntax.mkStrLit s!"{source.manifest}: {declaration}"
    `(check_manifest_value $(mkIdent validator) $(mkIdent declaration) $origin)
  Elab.Command.elabCommand (← `(#eval ([$checks,*] : List (IO Unit)).forM id))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  check_node_dependencies dependency_owners authored_unowned origins nodes parent_facts relations counterparts
  check_manifest_imports origins (parent_facts ++ relation_parents) general_manifests properties
  check_property_catalog nodes properties
  Elab.Command.liftTermElabM do
    for (path, binding) in constraint_facts do
      let #[(_, constraint)] := population_constraints.filter (·.1 == path)
        | throwError "{path}: constraint binding requires one local Population Constraint"
      let some declaration := env.find? constraint
        | throwError "{path}: missing Population Constraint declaration"
      let source := mkApp (mkConst ``ModelRelationFact.source) (mkConst binding)
      Meta.forallTelescope declaration.type fun parameters constraint_type => do
        let expected := mkApp2 (mkConst ``PopulationConstraint.name) constraint_type.appArg!
          (mkAppN (mkConst constraint) parameters)
        unless ← Meta.isDefEq source expected do
          throwError "{path}: constraint binding must name its own Population Constraint"
      let relation := mkApp (mkConst ``ModelRelationFact.relation) (mkConst binding)
      unless ← Meta.isDefEq relation (mkConst ``is_constraint_for) do
        throwError "{path}: constraint binding must use IS_CONSTRAINT_FOR"
  let node_terms : Array (TSyntax `term) := nodes.map fun name => ⟨(mkIdent name).raw⟩
  let property_terms : Array (TSyntax `term) := properties.map fun entry => ⟨(mkIdent entry.2).raw⟩
  Elab.Command.elabCommand (← `(#eval (show IO Unit from do
    let properties : List PropertyDeclaration := [$property_terms,*]
    if properties.any (fun property =>
        property.child_names == some .relation_catalog && property.ref != Atom.Header.relations.ref) then
      throw (IO.userError "Only Atom.Header.Relations may use the Relation catalog for child Property names")
    if let some issue := property_child_name_issue properties then
      throw (IO.userError issue))))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  for (origin, _) in properties do
    check_property_commands origin.manifest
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
    $parents_name $properties_name $config_templates_name (Stage2.model_templates.map (·.address))))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  let manifest_terms : Array (TSyntax `term) := general_manifests.map fun name => ⟨(mkIdent name).raw⟩
  let axis_terms : Array (TSyntax `term) := axes.map fun entry => ⟨(mkIdent entry.2).raw⟩
  let counterpart_terms : Array (TSyntax `term) := counterparts.map fun name => ⟨(mkIdent name).raw⟩
  let constraint_terms : Array (TSyntax `term) := constraint_facts.map fun entry => ⟨(mkIdent entry.2).raw⟩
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
  let export_name := mkIdent `export_checked_model
  Elab.Command.elabCommand (← `(def $export_name (additions : List AtomTemplate) : IO Unit := do
    let _ ← IO.ofExcept (validate_project_template_additions $parents_name $config_templates_name additions)
    verify_model_tree [$parent_terms,*] [$manifest_terms,*] [$node_terms,*] [$property_terms,*]
      $properties_name [$axis_terms,*] [$relation_terms,*] [$counterpart_terms,*] [$template_terms,*]
      [$constraint_terms,*] additions))
  Elab.Command.elabCommand (← `(#eval $export_name []))
  if (← getThe Elab.Command.State).messages.hasErrors then return
  logInfo m!"PASS {template_checks.size} Declarations checked by {declaration_validation_pattern.rules.length} registered template validators ({properties.size} Properties)"

end Anechoic.ManifestChecks
