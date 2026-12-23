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

private def normalize (header : Json) (kind : NodeRef) (content : Json) : Except String Json := do
  let ctx ← getRecord header "context" ["template", "viewpoint"]
  let state ← getRecord header "state" ["status", "version", "updated_at"]
  let container ← getRecord header "container" ["component"]
  let identity := #[occurrence "Node kind" #[.str atom.ref.name], occurrence "Role" #[.str (atom_role .spec kind)]] ++
    optionalProperty header "atom_id" "ID"
  let revision := optionalProperty state "status" "status" ++ optionalProperty state "version" "version" ++
    optionalProperty state "updated_at" "updated_at"
  let spec := optionalProperty header "tier" "Tier" ++ optionalProperty ctx "viewpoint" "Viewpoint"
  return .arr #[occurrence "Header" #[] #[occurrence "Identity" #[] identity,
    occurrence "Relations" #[] (optionalProperty container "component" is_contained_by.name),
    occurrence "Revision" #[] revision, occurrence "Directive" #[] (
      optionalProperty ctx "template" "Template" ++ #[occurrence "Specification" #[] spec])],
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

def supportedTemplate (id : String) : Except String Template := do
  let scope ← match id with
    | "decision" | "project_declaration" | "component_declaration" | "declared_package" | "solution" =>
      .ok TemplateScope.project
    | "model_declaration" => .ok TemplateScope.model
    | _ => .error "Unsupported bootstrap template"
  let some template := lookup_template .spec scope id | throw "Selected bootstrap template unavailable"
  return template

def modelEntity (template : Template) : Except String ModelEntity := do
  let kind : NodeRef := ⟨template.address⟩
  let entity : ModelEntity := {
    kind
    parents := compiled_atom_parents
    properties := compiled_atom_properties
    model_config_templates := compiled_project_config_templates }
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

private def check (entity : ModelEntity) (header input : Json) (template : Template) (body pin : String) :
    Except String Unit := do
  let resolve := containedBy pin
  validate_entity_instance entity input (some resolve) (some resolve)
  let ctx ← header.getObjVal? "context"
  let viewpoint := (ctx.getObjVal? "viewpoint" >>= Json.getStr?).toOption
  let isDraft := (header.getObjVal? "state" >>= (·.getObjVal? "status")).toOption == some (.str "draft")
  let diagnostics := revision_diagnostics .spec template.scope template.id viewpoint
    canonical_revision_validation true isDraft body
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
  return ⟨carrier, template.id, issue, if outcome.isOk then some pinned_component else none⟩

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

private def regularHeader (header : Json) : Except String Unit := do
  declaredKeys header ["atom_family", "atom_id", "container", "tier", "context", "state", "relations"]
  unless (← header.getObjValAs? String "atom_family") == "SPEC" do throw "Expected Project Specification"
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
  return ⟨row, template.id, none, some root⟩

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
  let [preamble, fields] := code.splitOn "def componentIdentity : AuthoredComponentIdentity where\n" |
    throw "Expected an authored Component identity"
  unless preamble.trimAscii.toString == "import BetaComponentIdentity\n\nopen Anechoic.Programmatic" do
    throw "Unsupported Component identity preamble"
  let [id, parent, name, ordered, layer, flags] := fields.splitOn "\n" | throw "Unsupported Component identity layout"
  unless ["  ordered := true", "  ordered := false"].contains ordered do throw "Unsupported Component ordering"
  unless layer == "  layer := none" || (layer.startsWith "  layer := some " && (layer.drop 16).toString.toNat?.isSome) do
    throw "Unsupported Component layer"
  unless flags.startsWith "  viewpoint_whitelist := " do throw "Expected Component viewpoint whitelist"
  let _ : List String ← fromJson? (← Json.parse (flags.drop 25).toString)
  return (← literalField id "component_id", ← literalField parent "parent", ← literalField name "name")

private def templateToken (row : Carrier) : Except String String := do
  (← (← Json.parse row.header).getObjVal? "context").getObjValAs? String "template"

private def containerId (header : Json) : Except String String := do
  (← header.getObjVal? "container").getObjValAs? String "component"

private def validateRegular (row : Carrier) (token : String) (allowed : List String) : Except String Result := do
  let header ← Json.parse row.header
  regularHeader header
  let content ← Json.parse row.content
  let owner ← containerId header
  unless allowed.contains owner do throw s!"Unresolved retained Project container {owner}"
  let template ← supportedTemplate token
  let entity ← modelEntity template
  let input ← normalize header entity.kind content
  let outcome := (sectionBody content template).bind fun body => check entity header input template body owner
  let issue := match outcome with | .ok _ => none | .error message => some message
  return ⟨row, token, issue, if issue.isNone then some owner else none⟩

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

private def reachesRoot (edges : List ComponentEdge) (root : String) (fuel : Nat) (id : String) : Bool :=
  if id == root then true else match fuel with
  | 0 => false
  | n + 1 => (edges.find? (·.id == id)).any (fun edge => reachesRoot edges root n edge.parent)

def validateBatch (component : String) (projectPath : Option String) (rows : List Carrier) : Except String (List Result) := do
  let some path := projectPath | rows.mapM (validate component)
  let [rootRow] := rows.filter (·.path == path) | throw "Missing or repeated admitted Project Declaration"
  let root ← validateRoot rootRow
  let some rootId := root.component_id | throw "Missing Project identity"
  let tagged ← rows.mapM fun row => do pure (row, ← templateToken row)
  let edges ← (tagged.filter (·.2 == "component_declaration")).mapM (componentEdge ∘ Prod.fst)
  let owners := rootId :: edges.map (·.id)
  unless owners.Nodup do throw "Duplicate retained Project or Component identity"
  unless edges.all (fun edge => reachesRoot edges rootId edges.length edge.id) do
    throw "Retained Component chain is disconnected or cyclic"
  tagged.mapM fun (row, token) =>
    if row.path == path then pure root else match edges.find? (·.atom.source.path == row.path) with
    | some edge => pure edge.atom
    | none => if ["decision", "declared_package", "solution"].contains token then validateRegular row token owners
      else validate component row

end Anechoic.C217.Bootstrap
