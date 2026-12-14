import BetaShapes

namespace Anechoic.Programmatic.Endpoint

inductive MvpSchemaOwner where
  | anechoicLoader | implementationLoader | atomProcessor | canon | realizationProcessor | iwe
  deriving DecidableEq, Repr

def MvpSchemaOwner.schema : MvpSchemaOwner → String
  | .anechoicLoader => "anechoic_loader"
  | .implementationLoader => "implementation_loader"
  | .atomProcessor => "atom_processor"
  | .canon => "canon"
  | .realizationProcessor => "realization_processor"
  | .iwe => "iwe"

structure MvpDataObject where
  owner : MvpSchemaOwner
  name : String
  isView : Bool := false
  deriving DecidableEq, Repr

def MvpDataObject.qualifiedName (object : MvpDataObject) : String :=
  object.owner.schema ++ "." ++ object.name

def mvpDataCatalog : List MvpDataObject :=
  [(MvpSchemaOwner.anechoicLoader, ["stg_atoms", "stg_ops_ingestion_issues_atoms", "stg_ops_load_attempts"]),
   (.implementationLoader, ["stg_realization", "stg_ops_ingestion_issues_realization"]),
   (.atomProcessor, ["int_parsed_atoms", "int_parsed_atom_relations", "ops_parse_atom_issues", "mrt_atoms"]),
   (.canon, ["mrt_model", "mrt_resolved_templates", "mrt_project", "mrt_components", "mrt_endpoints",
     "mrt_formal_spec", "ops_canon_applied", "ops_canon_attempts", "ops_canon_compile_issues"]),
   (.realizationProcessor, ["int_realization_nodes", "int_realization_edges", "int_realization_import_sites",
     "int_realization_import_occurrences", "int_realization_call_sites", "int_realization_call_occurrences",
     "mrt_realization"]),
   (.iwe, ["bookmarks"])].flatMap (fun (owner, names) => names.map fun name => ⟨owner, name, false⟩) ++
    [⟨.atomProcessor, "mrt_current_hashes", true⟩]

def acceptsMvpSchema (installed : List MvpDataObject) : Bool :=
  installed.length == mvpDataCatalog.length && mvpDataCatalog.all installed.contains

def mvpRowWriter (table : String) : Option MvpSchemaOwner :=
  ((mvpDataCatalog.find? fun object => object.qualifiedName == table && !object.isView)).map (·.owner)

def mvpSchemaReceipt : Shape :=
  .record [("settlement", .literal "committed"), ("tables_commit", digest),
    ("objects", .record (mvpDataCatalog.map fun entry =>
      (entry.qualifiedName, .literal (if entry.isView then "view" else "table"))) [])] []

def anechoicStageFields : List (String × Shape) :=
  [("filename", .text), ("filepath", .text), ("header", .json), ("content", .json)]

inductive AnechoicLoadAttemptStatus where
  | started | done | failed
  deriving DecidableEq, Repr

def settlesAnechoicLoad (prior outcome : AnechoicLoadAttemptStatus) : Bool :=
  prior == .started && (outcome == .done || outcome == .failed)

def mvpBookmarksFields : List (String × Shape) :=
  [("name", .text), ("sql", .text)]

#guard acceptsMvpSchema mvpDataCatalog &&
  !acceptsMvpSchema (mvpDataCatalog.drop 1) &&
  !acceptsMvpSchema (mvpDataCatalog ++ [⟨.iwe, "ops_workspace", false⟩])

#guard (mvpDataCatalog.map (·.qualifiedName)).eraseDups.length == 27 &&
  mvpRowWriter "canon.mrt_project" == some .canon &&
  mvpRowWriter "atom_processor.mrt_current_hashes" == none &&
  mvpRowWriter "iwe.bookmarks" == some .iwe

end Anechoic.Programmatic.Endpoint
