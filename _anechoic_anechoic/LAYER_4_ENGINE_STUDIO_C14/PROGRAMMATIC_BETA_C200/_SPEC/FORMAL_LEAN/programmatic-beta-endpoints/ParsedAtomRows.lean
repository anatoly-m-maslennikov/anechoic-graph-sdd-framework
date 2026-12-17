import Lean

namespace Anechoic.AtomPublication

open Lean (Json)

structure ParsedAtom where
  id : String
  version : Nat
  path : String
  formal_sections : Json
  relations : Json
  deriving Lean.ToJson

structure ParsedRelation where
  source : String
  source_version : Nat
  relation : String
  target : String
  deriving DecidableEq, Lean.ToJson

def header_value (header : Json) (path : List String) : Except String Json :=
  path.drop 1 |>.foldlM (fun value key => value.getObjVal? key) header

private def targets (value : Json) : Except String (List String) :=
  match value with
  | .str text => .ok [text]
  | .arr values => values.toList.mapM Json.getStr?
  | _ => .error "Expected a Relation target or a list of targets"

def ParsedAtom.valid_targets (row : ParsedAtom) : Bool :=
  (row.relations.getObj?).toOption.any fun relations =>
    relations.toList.all fun (_, value) =>
      (targets value).toOption.any (·.all (fun target => !target.trimAscii.isEmpty))

def ParsedAtom.edges (row : ParsedAtom) : List ParsedRelation :=
  ((row.relations.getObj?.toOption.map (·.toList)).getD []).flatMap (fun (relation, value) =>
    ((targets value).toOption.getD []).map fun target => ⟨row.id, row.version, relation, target⟩) |>.eraseDups

end Anechoic.AtomPublication
