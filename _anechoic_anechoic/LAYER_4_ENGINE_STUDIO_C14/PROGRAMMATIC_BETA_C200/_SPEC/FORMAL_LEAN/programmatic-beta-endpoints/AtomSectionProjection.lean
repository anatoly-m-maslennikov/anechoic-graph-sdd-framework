import ParsedAtomRows
import PublishedAtomSchema
import stage2_model

namespace Anechoic.AtomPublication

open Lean (Json)
open Anechoic.Model

structure ProjectionTemplate where
  selectors : List String
  headings : List String
  canonical : List (String × String) := []

def ProjectionTemplate.column_headings (template : ProjectionTemplate) : List String :=
  template.headings.map fun heading =>
    ((template.canonical.find? (·.1 == heading)).map Prod.snd).getD heading

def ProjectionTemplate.from_resolved (template : Stage2.Template) : ProjectionTemplate :=
  let bindings := match template.id.toLower with
    | "component_declaration" | "project_declaration" | "component_manifest" | "project_manifest" =>
      [("Component Identity", "Formal Identity"), ("Component Contract", "Formal Contract")]
    | "declared_package" | "import_declaration" | "declared_package_manifest" | "import_manifest" =>
      [("Identity", "Formal Identity"), ("Contract", "Formal Contract"), ("Solution", "Formal Solution")]
    | _ => []
  let sections := template.all_sections
  let bindings := bindings ++
    (if sections.contains "Formal Declaration" then [("Formal Manifest", "Formal Declaration")] else [])
  let headings := sections ++ (bindings.filter (sections.contains ∘ Prod.snd)).map Prod.fst
  ⟨template.id :: template.aliases, headings, bindings⟩

/-- The resolved Templates supply the accepted layout and the canonical heading bindings. -/
def normalize_sections (templates : List ProjectionTemplate) (header content : Json) : Except String Json := do
  let selector := (header_value header Atom.Header.Directive.template.ref.path).bind Json.getStr?
  let selected := templates.filter fun template =>
    selector.toOption.any fun token => template.selectors.any (·.toLower == token.toLower)
  let mapping ← match selected with
    | [] => .ok []
    | [template] =>
      .ok (template.canonical.filter (template.headings.contains ∘ Prod.fst))
    | _ => .error "More than one resolved Template matches the Atom"
  let fields ← content.getObj?
  let normalized := fields.toList.map fun (heading, text) =>
    (((mapping.find? (·.1 == heading)).map Prod.snd).getD heading, text)
  let keys := normalized.map Prod.fst
  if keys.eraseDups.length != keys.length then throw "Two Atom sections resolve to the same canonical heading"
  return Json.mkObj normalized

def sections_for_hashes (content : Json) : Json :=
  let sources := [("identity", ["Formal Identity"]), ("access", ["Formal Access"]), ("boundaries", ["Formal Boundaries"]),
    ("contract", ["Formal Contract"]), ("solution", ["Formal Solution"]), ("formal_endpoints", ["Formal Endpoints"]),
    ("formal_claim", ["Formal Declaration", "Formal Manifest"])]
  Json.mkObj (sources.filterMap fun (key, headings) =>
    (headings.findSome? (fun heading => (content.getObjVal? heading).toOption)).map (key, ·))

end Anechoic.AtomPublication
