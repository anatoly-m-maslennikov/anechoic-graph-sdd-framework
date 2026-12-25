import OwnedSchemaAdmission

open Anechoic.SchemaInstallation.Owned
open Anechoic.Programmatic.Endpoint (DataObject)

private def caller (id : String) : TrustedCaller := ⟨id, "project-A", "issued-A"⟩
private def writer (id : String) : IssuedWriter := ⟨"issued-A", id, "project-A"⟩
private def declarations (id : String) : List Declaration :=
  (requiredObjects id).map fun object => ⟨object, id⟩
private def request (id : String) : Request := ⟨id, "project-A", writer id, declarations id⟩

#guard (requiredObjects "C211").map (·.qualifiedName) ==
  ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_ingestion_issues_atoms",
   "anechoic_loader.stg_ops_load_attempts"]
#guard (requiredObjects "C217").map (·.qualifiedName) ==
  ["atom_processor.int_parsed_atoms", "atom_processor.int_parsed_atom_relations",
   "atom_processor.ops_parse_atom_issues"]
#guard (requiredObjects "C213").map (·.qualifiedName) ==
  ["canon.mrt_model", "canon.mrt_resolved_templates"]
#guard admits (caller "C211") (request "C211")
#guard admits (caller "C217") (request "C217")
#guard admits (caller "C213") (request "C213")
#guard !(admits (caller "C211") (request "C404"))
#guard !(admits (caller "C211") { request "C211" with
  declarations := declarations "C211" ++ [⟨⟨.atomProcessor, "int_parsed_atoms", false⟩, "C211"⟩] })
#guard !(admits (caller "C217") { request "C217" with
  declarations := (declarations "C217").drop 1 ++ [⟨⟨.atomProcessor, "ops_parse_atom_issues", false⟩, "C217"⟩] })
#guard !(admits (caller "C213") { request "C213" with
  declarations := [⟨⟨.canon, "mrt_model", false⟩, "C211"⟩] ++ (declarations "C213").drop 1 })
#guard !(admits (caller "C211") { request "C211" with writer := writer "C217" })
#guard !(admits (caller "C211") { request "C211" with writer := ⟨"foreign", "C211", "project-A"⟩ })
#guard !(admits (caller "C211") { request "C211" with writer := ⟨"issued-A", "C211", "project-B"⟩ })
#guard !(admits (caller "C211") { request "C211" with projectId := "project-B" })
#guard !(admits (caller "C217") (request "C211"))
#guard !(admits (caller "C217") { request "C217" with
  declarations := (declarations "C217").drop 1 ++ [⟨⟨.atomProcessor, "mrt_atoms", false⟩, "C217"⟩] })
#guard !(admits (caller "C213") { request "C213" with
  declarations := (declarations "C213").drop 1 ++ [⟨⟨.canon, "mrt_project", false⟩, "C213"⟩] })
