import model_ownership_checks
import stage2_validation

/-! Adapter for the first C217 slice. Its authorized carrier layout is the
    fixture's lower-case JSON header with direct Component containment. -/
namespace Anechoic.C217.Bootstrap

open Lean Anechoic.Model Anechoic.RelationModel Anechoic.ManifestChecks
open Anechoic.Model.Stage2

structure Carrier where
  path : String
  filename : String
  header : String
  content : String
  deriving FromJson, ToJson

structure Result where
  source : Carrier
  template : String
  issue : Option String
  component_id : Option String
  project_config_role : Option String := none
  deriving ToJson

private def occurrence (label : String) (values : Array Json := #[]) (children : Array Json := #[]) : Json :=
  .arr #[.str label, .arr values, .arr children]

private def declaredKeys (source : Json) (allowed : List String) : Except String Unit := do
  let entries ← source.getObj?
  unless entries.toList.all (fun entry => allowed.contains entry.1) do
    throw "Unsupported bootstrap header field or Relation"

private def optionalProperty (source : Json) (key label : String) : Array Json :=
  (source.getObjVal? key).toOption.toArray.map (fun value => occurrence label #[value])

private def getRecord (source : Json) (key : String) (allowed : List String) : Except String Json := do
  let data := (source.getObjVal? key).toOption.getD (Json.mkObj [])
  declaredKeys data allowed
  return data

private def normalize (header : Json) (kind : NodeRef) (content : Json)
    (resolvedTemplate : Option String := none) : Except String Json := do
  let ctx ← getRecord header "context" ["template", "viewpoint"]
  let state ← getRecord header "state" ["status", "version", "updated_at"]
  let container ← getRecord header "container" ["component"]
  let concern := (header.getObjVal? "concern").toOption.toArray.map fun value =>
    occurrence "Concern" #[] (optionalProperty value "subject" "Subject" ++
      optionalProperty value "path" "Path" ++ optionalProperty value "relation" "Relation")
  let identity := #[occurrence "Node kind" #[.str atom.ref.name], occurrence "Role" #[.str (atom_role .spec kind)]] ++
    optionalProperty header "atom_id" "ID"
  let revision := optionalProperty state "status" "status" ++ optionalProperty state "version" "version" ++
    optionalProperty state "updated_at" "updated_at"
  let spec := optionalProperty header "tier" "Tier" ++ optionalProperty ctx "viewpoint" "Viewpoint"
  let selected := match resolvedTemplate with
    | some id => #[occurrence "Template" #[.str id]]
    | none => optionalProperty ctx "template" "Template"
  return .arr #[occurrence "Header" #[] (#[occurrence "Identity" #[] identity,
    occurrence "Relations" #[] (optionalProperty container "component" is_contained_by.name),
    occurrence "Revision" #[] revision, occurrence "Directive" #[] (
      selected ++ #[occurrence "Specification" #[] spec])] ++ concern),
    occurrence "Content" #[] (optionalProperty content "Summary" "Summary")]

private def sectionBody (content : Json) (template : Template) : Except String String := do
  let entries ← content.getObj?
  let allowed := "Summary" :: template.sections
  let names := entries.toList.map Prod.fst
  -- The template is already selected. Let C213 diagnose extra carrier sections
  -- instead of treating them as new Model rules and aborting the whole batch.
  let headings := allowed ++ names.filter (fun heading => !allowed.contains heading)
  let sections ← headings.filterMap (fun heading => (content.getObjVal? heading).toOption.map (heading, ·)) |>.mapM
    fun (heading, value) => do
      let text ← value.getStr?
      return s!"## {heading}\n\n{text}\n\n"
  return String.join sections

private def archivedModelTemplate (id : String) : Bool :=
  model_templates.any fun template => template.legacy_id == some id

private def modelDeclarationToken (id : String) : Bool :=
  model_templates.any fun template => template.id == id || template.legacy_id == some id

-- Stage2's generated Model checks explicitly refuse these former Templates.
-- Name the historical pair without treating the former spelling as an alias.
private def retiredPattern (id : String) : Option String :=
  [("axis_pattern_manifest", "axis_pattern_declaration"),
   ("node_pattern_manifest", "node_pattern_declaration"),
   ("property_pattern_manifest", "property_pattern_declaration"),
   ("relation_pattern_manifest", "relation_pattern_declaration")].lookup id

def supportedTemplate (id : String) (additions : List AtomTemplate := []) : Except String Template := do
  let added := additions.any fun template =>
    template.scope == .project && (template.token == id || template.aliases.contains id)
  let scope : TemplateScope ← match id with
    | "decision" | "project_declaration" | "component_declaration" | "declared_package" | "solution"
    | "table_ddl" | "policy" => .ok .project
    | _ =>
      if modelDeclarationToken id then .ok .model
      else if added then .ok .project
      else .error "Unsupported bootstrap template"
  let some template := lookup_template .spec scope id additions | throw "Selected template unavailable"
  return template

def modelEntity (template : Template) (additions : List AtomTemplate := []) : Except String ModelEntity := do
  let kind : NodeRef := ⟨template.address⟩
  let parents ← if additions.isEmpty then pure compiled_atom_parents
    else validate_project_template_additions compiled_atom_parents compiled_project_config_templates additions
  let entity : ModelEntity := {
    kind, parents
    properties := compiled_atom_properties
    model_config_templates := compiled_project_config_templates ++ additions }
  if template.scope == .project then return entity
  -- The compatibility instance catalog takes SPEC entries through its project
  -- slot. Stage2 separately checks the *actual* Model-scoped layout; the view
  -- below must keep the exact Model Declaration identity and token.
  let view : AtomTemplate := {
    name := template.name
    scope := .project
    parent := ⟨template.parent⟩
    token := template.id
    sections := template.sections
    formal_language := template.formal_language }
  unless view.ref == kind do throw "Model Declaration compatibility identity differs"
  return { entity with model_config_templates := view :: entity.model_config_templates }

private def containedBy (pinned : String) (relation : Relation) (id : String) : Option NodeRef :=
  if relation.name == is_contained_by.name && id == pinned then some component.ref else none

private def check (entity : ModelEntity) (header input : Json) (template : Template) (body pin : String)
    (additions : List AtomTemplate := []) (authoredToken : Option String := none) : Except String Unit := do
  let resolve := containedBy pin
  validate_entity_instance entity input (some resolve) (some resolve)
  let ctx ← header.getObjVal? "context"
  let viewpoint := (ctx.getObjVal? "viewpoint" >>= Json.getStr?).toOption
  let isDraft := (header.getObjVal? "state" >>= (·.getObjVal? "status")).toOption == some (.str "draft")
  let diagnostics := revision_diagnostics .spec template.scope (authoredToken.getD template.id) viewpoint
    canonical_revision_validation true isDraft body additions
  if let some issue := diagnostics.head? then throw s!"{issue.location}: {issue.message}"

/-- An unsupported input stops the batch. A scoped rejection is a path-keyed
    issue. Input text is preserved verbatim for the native publication pin. -/
def validate (pinned_component : String) (carrier : Carrier) : Except String Result := do
  let header ← Json.parse carrier.header
  let content ← Json.parse carrier.content
  declaredKeys header ["atom_family", "atom_id", "container", "tier", "context", "state"]
  unless (← header.getObjVal? "atom_family") == .str "SPEC" do throw "Unsupported bootstrap Atom family"
  let template ← supportedTemplate (← (← header.getObjVal? "context").getObjValAs? String "template")
  if template.id == "project_declaration" then throw "Project Declaration requires an exact admitted root path"
  if ["component_declaration", "declared_package", "solution"].contains template.id then
    throw "Project artifact requires a retained Project identity roster"
  let entity ← modelEntity template
  let input ← normalize header entity.kind content
  let outcome := (sectionBody content template).bind fun body =>
    check entity header input template body pinned_component
  let issue := match outcome with | .ok _ => none | .error message => some message
  return ⟨carrier, template.id, issue, if outcome.isOk then some pinned_component else none, none⟩

/-- Only read the declared literal identity; never elaborate staged Lean. -/
private def identityText (content : Json) : Except String String := do
  let text ← content.getObjValAs? String "Formal Identity"
  let ["", body] := (text.trimAscii.toString.splitOn "```lean\n") | throw "Expected one Project identity fence"
  let [code, ""] := body.splitOn "\n```" | throw "Expected a closed Project identity fence"
  return code

private def projectIdentity (content : Json) : Except String String := do
  let code ← identityText content
  let [preamble, value] := code.splitOn "def projectIdentity : Lean.Json := json% " |
    throw "Expected a literal Project identity"
  unless preamble.trimAscii.toString == "import Lean\n\nopen Lean" do throw "Unsupported Project identity preamble"
  let [identity, settings] := value.splitOn "\n\ndef projectStartupSettings : Lean.Json := json% " |
    throw "Expected one Project identity and startup settings"
  let _ ← (← Json.parse settings).getObj?
  let identity ← Json.parse identity
  let fields ← identity.getObj?
  unless fields.toList.map Prod.fst |>.all (["id", "name"].contains ·) do
    throw "Project identity must not declare a parent or other fields"
  let name ← identity.getObjValAs? String "name"
  unless !name.trimAscii.isEmpty do throw "Project identity has no name"
  identity.getObjValAs? String "id"

private def revisionHistory (header : Json) : Except String Unit := do
  let relations ← getRecord header "relations" ["IS_REPLACEMENT_FOR"]
  let state ← header.getObjVal? "state"
  let atomId ← header.getObjValAs? String "atom_id"
  let version ← state.getObjValAs? Nat "version"
  if let .ok revisions := relations.getObjVal? "IS_REPLACEMENT_FOR" then
    let refs : List String ← fromJson? revisions
    for ref in refs do
      let [id, revision] := ref.splitOn "@" | throw "Malformed Project revision history reference"
      unless id == atomId && revision.toNat?.any (fun n => 0 < n && n < version) do
        throw "Project revision history must reference earlier revisions of the same Atom"

private def regularHeader (header : Json) : Except String Unit := do
  declaredKeys header ["atom_family", "atom_id", "container", "tier", "context", "state", "relations", "concern"]
  let _ ← getRecord header "concern" ["subject", "path", "relation"]
  unless (← header.getObjValAs? String "atom_family") == "SPEC" do throw "Expected Project Specification"
  revisionHistory header

private def validateRoot (row : Carrier) : Except String Result := do
  let header ← Json.parse row.header
  let content ← Json.parse row.content
  regularHeader header
  unless (← header.getObjValAs? Int "tier") == -1 do throw "Expected tier -1 Project Specification"
  let state ← header.getObjVal? "state"
  unless (← state.getObjValAs? String "status") == "active" do throw "Expected an Active Project Declaration"
  let root ← projectIdentity content
  unless root == "C00" && (← (← header.getObjVal? "container").getObjValAs? String "component") == root do
    throw "Project Identity differs from root container"
  let ctx ← header.getObjVal? "context"
  unless (← ctx.getObjValAs? String "template") == "project_declaration" do throw "Expected the Project Declaration"
  let template ← supportedTemplate "project_declaration"
  let entity ← modelEntity template
  let input ← normalize header entity.kind content
  -- Atom-to-Component containment comes from the carrier header. It is
  -- distinct from a parent of the declared Project Identity, which is absent.
  check entity header input template (← sectionBody content template) root
  return ⟨row, template.id, none, some root, none⟩

private def literalComponent (code : String) : Except String (String × String × String) := do
  let [preamble, value] := code.splitOn "def componentIdentity : Lean.Json := json% " |
    throw "Expected literal Component identity"
  unless preamble.trimAscii.toString == "import Lean\n\nopen Lean" do throw "Unsupported Component identity preamble"
  let [identity, placement] := value.splitOn "\n\ndef componentPlacement : Lean.Json := json% " |
    throw "Expected Component identity and placement literals"
  let _ ← (← Json.parse placement).getObj?
  let identity ← Json.parse identity
  declaredKeys identity ["id", "parent", "name", "parameters"]
  return (← identity.getObjValAs? String "id", ← identity.getObjValAs? String "parent",
    ← identity.getObjValAs? String "name")

private def literalField (line label : String) : Except String String := do
  unless line.startsWith ("  " ++ label ++ " := ") do throw s!"Expected Component Identity field {label}"
  fromJson? (← Json.parse ((line.drop (label.length + 6)).toString))

private def authoredComponent (code : String) : Except String (String × String × String) := do
  let [preamble, body] := code.splitOn "def componentIdentity : AuthoredComponentIdentity where\n" |
    throw "Expected an authored Component identity"
  let bases := ["StudioComponentIdentity", "BetaComponentIdentity"].map fun moduleName =>
    s!"import {moduleName}\n\nopen Anechoic.Programmatic"
  let rosterImport := "\nopen Anechoic.Programmatic.Endpoint (EndpointIdentity)"
  let fields ← match body.splitOn "\ndef direct_endpoints : List (String × EndpointIdentity) :=\n" with
    | [fields] => do
      unless bases.contains preamble.trimAscii.toString do throw "Unsupported Component identity preamble"
      pure fields
    | [fields, roster] => do
      unless (bases.map (· ++ rosterImport)).contains preamble.trimAscii.toString do throw "Unsupported Component roster preamble"
      let text := roster.trimAscii.toString
      unless text.startsWith "[" && text.endsWith "]" do throw "Expected a separate literal direct Endpoint roster"
      -- C217 resolves containment only. The full fenced Identity, including its
      -- roster, is preserved byte-for-byte for C214 to interpret.
      pure fields
    | _ => throw "Expected at most one direct Endpoint roster"
  let lines := fields.splitOn "\n"
  let [id, parent, name, ordered, layer, flags] := lines.take 6 | throw "Unsupported Component identity layout"
  match lines.drop 6 with
  | [] => pure ()
  | [number, execution] =>
    let orderPrefix := "  order_number := some "
    unless number.startsWith orderPrefix && (number.drop orderPrefix.length).toString.toInt?.isSome do
      throw "Expected a literal Component Order number"
    unless ["In-Process", "Process", "Multi-Process"].any (fun mode => execution == s!"  execution := some \"{mode}\"") do
      throw "Expected a literal Component Execution mode"
  | _ => throw "Unsupported Component parameter layout"
  unless ["  ordered := true", "  ordered := false"].contains ordered do throw "Unsupported Component ordering"
  unless layer == "  layer := none" || (layer.startsWith "  layer := some " && (layer.drop 16).toString.toNat?.isSome) do
    throw "Unsupported Component layer"
  unless flags.startsWith "  viewpoint_whitelist := " do throw "Expected Component viewpoint whitelist"
  let _ : List String ← fromJson? (← Json.parse (flags.drop 25).toString)
  return (← literalField id "component_id", ← literalField parent "parent", ← literalField name "name")

private def atCarrier (row : Carrier) (phase : String) (check : Except String α) : Except String α :=
  check.mapError fun message => s!"{row.path}: {phase}: {message}"

private def templateToken (row : Carrier) : Except String String := atCarrier row "select Template" do
  let context ← (← Json.parse row.header).getObjVal? "context"
  (context.getObjValAs? String "template").mapError fun message => s!"context.template: {message}"

/-- Read supported legacy metadata without rewriting the retained source. -/
def retainedHeader (source : String) : Except String Json := do
  let header ← Json.parse source
  let .ok context := header.getObjVal? "Context" | return header
  let .ok token := context.getObjValAs? String "Template" | return header
  let modelDeclaration := modelDeclarationToken token
  let retired := (retiredPattern token).isSome
  unless token == "policy" || modelDeclaration || retired do return header
  let fields := ["Atom Family", "Atom ID", "Context", "Relations", "State"]
  declaredKeys header (fields ++ if modelDeclaration || retired then ["Concern"] else [])
  let concern ← (header.getObjVal? "Concern").toOption.toList.mapM fun value => do
    declaredKeys value ["Subject", "Path", "Relation"]
    let content := [("Subject", "subject"), ("Path", "path"), ("Relation", "relation")].filterMap
      fun (authored, canonical) => (value.getObjVal? authored).toOption.map (canonical, ·)
    pure ("concern", Json.mkObj content)
  declaredKeys context ["Template", "Specification"]
  let specification ← context.getObjVal? "Specification"
  declaredKeys specification ["Tier", "Viewpoint"]
  let relations ← header.getObjVal? "Relations"
  declaredKeys relations ["IS_CONTAINED_BY", "IS_REPLACEMENT_FOR"]
  let state ← header.getObjVal? "State"
  declaredKeys state ["Status", "Version", "Updated At"]
  if archivedModelTemplate token then
    unless (← state.getObjValAs? String "Status") == "archived" do
      throw "Only an archived legacy Model Manifest is admitted"
  let history := (relations.getObjVal? "IS_REPLACEMENT_FOR").toOption.toList.map ("IS_REPLACEMENT_FOR", ·)
  let updated := (state.getObjVal? "Updated At").toOption.toList.map ("updated_at", ·)
  return Json.mkObj ([
    ("atom_family", ← header.getObjVal? "Atom Family"), ("atom_id", ← header.getObjVal? "Atom ID"),
    ("container", Json.mkObj [("component", ← relations.getObjVal? "IS_CONTAINED_BY")]),
    ("tier", ← specification.getObjVal? "Tier"),
    ("context", Json.mkObj [("template", .str token), ("viewpoint", ← specification.getObjVal? "Viewpoint")]),
    ("state", Json.mkObj ([("status", ← state.getObjVal? "Status"), ("version", ← state.getObjVal? "Version")] ++ updated)),
    ("relations", Json.mkObj history)] ++ concern)

private def retainedTemplateToken (row : Carrier) (additions : List AtomTemplate) : Except String (Option String) :=
  atCarrier row "select retained Template" do
    let header ← retainedHeader row.header
    let context ← header.getObjVal? "context"
    let fields ← context.getObj?
    if fields.toList.any (·.1 == "template") then
      return some (← (context.getObjValAs? String "template").mapError ("context.template: " ++ ·))
    let family ← header.getObjVal? "atom_family"
    let templates := compiled_project_config_templates ++ additions
    if family == .str "PROJECT_CONFIG" && (default_atom_template .project_config templates).isNone &&
        ((header.getObjVal? "state" >>= (·.getObjValAs? String "status")).toOption == some "draft") then
      return none
    unless family == .str "SPEC" do
      throw "context.template: this family requires explicit retained Template selection"
    let some fallback := default_atom_template .spec templates |
      throw "context.template: no installed Specification default"
    let some template := (templates_for .spec .project additions).find? (·.address == fallback.ref.name) |
      throw "context.template: installed Specification default is not a resolved Project Template"
    return some template.id

private def containerId (header : Json) : Except String String := do
  let container ← header.getObjVal? "container"
  (container.getObjValAs? String "component").mapError fun message => s!"container.component: {message}"

private def retiredPatternIssue (row : Carrier) (header : Json) (token canonical : String)
    (additions : List AtomTemplate) : Except String Result := do
  regularHeader header
  let state ← header.getObjVal? "state"
  unless (← state.getObjValAs? String "status") == "archived" do
    throw "An unsupported pattern Template cannot be published"
  unless [token, canonical].all (fun id =>
    (lookup_template .spec .model id additions).isNone &&
      (lookup_template .spec .project id additions).isNone) do
    throw "Expected a retired pattern absent from the installed Model"
  return ⟨row, token, some "Template: Template is not admitted in this scope", none, none⟩

private def installedSpecTemplate (token : String) (additions : List AtomTemplate) : Option Template :=
  (lookup_template .spec .project token additions).orElse fun _ =>
    (lookup_template .spec .model token additions).orElse fun _ => do
      let compiled ← (atom_templates .spec (compiled_project_config_templates ++ additions)).find? (·.accepts token)
      let catalog := templates_for .spec .project additions ++ templates_for .spec .model additions
      catalog.find? (·.address == compiled.ref.name)

private def validateRegular (row : Carrier) (token : String) (allowed : List String)
    (additions : List AtomTemplate := []) (projection : Bool := false) : Except String Result := do
  let header ← retainedHeader row.header
  unless (← header.getObjValAs? String "atom_family") == "SPEC" do throw "Expected Project Specification"
  let owner ← match containerId header with
    | .ok owner => pure owner
    | .error issue => return ⟨row, token, some issue, none, none⟩
  -- Record unresolved containment before applying instance rules that depend on it.
  -- Required Component identities take the separate strict componentEdge path.
  unless allowed.contains owner do
    return ⟨row, token, some s!"Unresolved retained Project container {owner}", none, none⟩
  let some selected := installedSpecTemplate token additions |
    return ⟨row, token, some "Template: Template is not admitted in this scope", none, none⟩
  let authored := if selected.legacy_id == some token then token else selected.id
  -- The full projection validates the installed Model's Specification Types.
  -- Keep the narrower scoped authoring/bootstrap adapter unchanged.
  let template ← if projection then pure selected else supportedTemplate authored additions
  let entity ← modelEntity template additions
  let outcome := do
    regularHeader header
    let content ← Json.parse row.content
    let input ← normalize header entity.kind content (some template.id)
    let body ← sectionBody content template
    check entity header input template body owner additions (some authored)
  let issue := match outcome with | .ok _ => none | .error message => some message
  return ⟨row, template.id, issue, if issue.isNone then some owner else none, none⟩

def validateOwnedCandidate (row : Carrier) (owner : String) (additions : List AtomTemplate) : Except String Result := do
  let token ← templateToken row
  validateRegular row token [owner] additions

def projectConfigEntity (additions : List AtomTemplate) : Except String ModelEntity := do
  let parents ← validate_project_template_additions compiled_atom_parents compiled_project_config_templates additions
  return {
    kind := project_config_atom_family.node_ref
    parents := parents
    properties := compiled_atom_properties
    model_config_templates := compiled_project_config_templates ++ additions }

private def configInput (header state ctx content : Json) (role owner : String) : Json :=
  .arr #[occurrence "Header" #[] #[
    occurrence "Identity" #[] (#[occurrence "Node kind" #[.str atom.ref.name], occurrence "Role" #[.str role]] ++
      optionalProperty header "atom_id" "ID"),
    occurrence "Relations" #[] #[occurrence is_contained_by.name #[.str owner]],
    occurrence "Revision" #[] (optionalProperty state "status" "status" ++
      optionalProperty state "version" "version" ++ optionalProperty state "updated_at" "updated_at"),
    occurrence "Directive" #[] #[occurrence "Project Config" #[] (optionalProperty ctx "viewpoint" "Viewpoint")]],
    occurrence "Content" #[] (optionalProperty content "Summary" "Summary")]

private def validateConfigDeclaration (row : Carrier) (header : Json) (token : String) (owners : List String)
    (additions : List AtomTemplate) : Except String Result := do
  let owner ← match getRecord header "structure" ["container"] >>= containerId with
    | .ok owner => pure owner
    | .error issue => return ⟨row, token, some issue, none, none⟩
  unless owners.contains owner do
    return ⟨row, token, some s!"Unresolved retained Project Config container {owner}", none, none⟩
  let some template := lookup_template .project_config .model token additions |
    return ⟨row, token, some "Template: Template is not admitted in this scope", none, none⟩
  let id ← header.getObjValAs? String "atom_id"
  let some role := atom_role_names.find? (fun role => atom_role_family role == some .project_config &&
      (id.splitOn "-")[1]? == some (role_midfix role)) |
    return ⟨row, token, some "Project Config identity has no declared Role", none, none⟩
  let entity ← projectConfigEntity additions
  -- The model-scope Directive is resolved by Stage2 rather than the generic
  -- Project Config instance Template slot. Validate both contracts explicitly.
  let outcome := do
    declaredKeys header ["atom_family", "atom_id", "structure", "context", "state", "relations"]
    revisionHistory header
    let state ← getRecord header "state" ["status", "version", "updated_at"]
    let ctx ← getRecord header "context" ["template", "viewpoint"]
    let content ← Json.parse row.content
    let resolve := containedBy owner
    validate_entity_instance entity (configInput header state ctx content role owner) (some resolve) (some resolve)
    let body ← sectionBody content template
    let viewpoint := (ctx.getObjValAs? String "viewpoint").toOption
    let isDraft := (state.getObjValAs? String "status").toOption == some "draft"
    if let some diagnostic := (revision_diagnostics .project_config .model token viewpoint
        canonical_revision_validation true isDraft body additions).head? then
      throw s!"{diagnostic.location}: {diagnostic.message}"
  let issue := match outcome with | .ok _ => none | .error message => some message
  return ⟨row, template.id, issue, if issue.isNone then some owner else none, some role⟩

private structure ComponentEdge where
  atom : Result
  id : String
  parent : String

private def componentEdge (row : Carrier) : Except String ComponentEdge := do
  let code ← identityText (← Json.parse row.content)
  let (id, parent, name) ← if code.startsWith "import Lean\n" then literalComponent code else authoredComponent code
  unless id.startsWith "C" && (id.drop 1).toString.toNat?.isSome && !name.trimAscii.isEmpty do
    throw "Invalid retained Component identity"
  unless parent == (← containerId (← Json.parse row.header)) do throw "Component parent differs from carrier containment"
  let state ← (← Json.parse row.header).getObjVal? "state"
  unless (← state.getObjValAs? String "status") == "active" do throw "Expected an Active retained Component"
  let atom ← validateRegular row "component_declaration" [parent]
  if let some issue := atom.issue then throw s!"Invalid retained Component {id}: {issue}"
  return ⟨atom, id, parent⟩

private def activeComponent (entry : Carrier × Option String) : Bool :=
  entry.2 == some "component_declaration" &&
    ((Json.parse entry.1.header >>= (·.getObjVal? "state") >>= (·.getObjValAs? String "status")).toOption == some "active")

private def reachesRoot (edges : List ComponentEdge) (root : String) (fuel : Nat) (id : String) : Bool :=
  if id == root then true else match fuel with
  | 0 => false
  | n + 1 => (edges.find? (·.id == id)).any (fun edge => reachesRoot edges root n edge.parent)

def validateBatch (component : String) (projectPath : Option String) (rows : List Carrier)
    (additions : List AtomTemplate := []) : Except String (List Result) := do
  let some path := projectPath | do
    unless additions.isEmpty do throw "Project Model additions require an exact admitted Project"
    rows.mapM fun row => atCarrier row "validate bootstrap carrier" (validate component row)
  let [rootRow] := rows.filter (·.path == path) | throw "Missing or repeated admitted Project Declaration"
  let root ← atCarrier rootRow "validate Project declaration" (validateRoot rootRow)
  let some rootId := root.component_id | throw "Missing Project identity"
  let tagged ← rows.mapM fun row => do pure (row, ← retainedTemplateToken row additions)
  let edges ← (tagged.filter activeComponent).mapM fun (row, _) =>
    atCarrier row "validate Component identity" (componentEdge row)
  let owners := rootId :: edges.map (·.id)
  unless owners.Nodup do throw "Duplicate retained Project or Component identity"
  unless edges.all (fun edge => reachesRoot edges rootId edges.length edge.id) do
    throw "Retained Component chain is disconnected or cyclic"
  tagged.mapM fun (row, token) =>
    if row.path == path then pure root else match edges.find? (·.atom.source.path == row.path) with
    | some edge => pure edge.atom
    | none => do
      let some token := token | return ⟨row, "", some "Template: Missing explicit Project Config Template", none, none⟩
      atCarrier row s!"validate {token} carrier" do
        let header ← retainedHeader row.header
        let family ← (header.getObjValAs? String "atom_family").mapError fun message => s!"atom_family: {message}"
        if family == "PROJECT_CONFIG" then
          validateConfigDeclaration row header token owners additions
        else if family == AtomFamily.ticket.marker then
          -- Keep the retained candidate in exact coverage. This Project
          -- projection installs Specification and Project Config columns,
          -- not Ticket columns; it does not interpret or migrate the Ticket.
          pure ⟨row, token, some "Atom family: Ticket is outside this Project projection", none, none⟩
        else if let some canonical := retiredPattern token then
          retiredPatternIssue row header token canonical additions
        else if token == "model_declaration" && ((Json.parse row.header).toOption.bind fun raw =>
            (raw.getObjVal? "context").toOption).isSome then validate component row
        else validateRegular row token owners additions (projection := true)

end Anechoic.C217.Bootstrap
