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
    | "decision" => .ok TemplateScope.project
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
  if template.id == "decision" then return entity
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
  let entity ← modelEntity template
  let input ← normalize header entity.kind content
  let outcome := (sectionBody content template).bind fun body =>
    check entity header input template body pinned_component
  let issue := match outcome with | .ok _ => none | .error message => some message
  return ⟨carrier, template.id, issue, if outcome.isOk then some pinned_component else none⟩

end Anechoic.C217.Bootstrap
