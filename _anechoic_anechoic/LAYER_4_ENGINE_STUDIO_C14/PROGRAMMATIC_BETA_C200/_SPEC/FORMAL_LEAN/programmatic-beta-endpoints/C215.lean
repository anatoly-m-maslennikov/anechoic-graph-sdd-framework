import CanonBuilder
import EntryManifest
import PipelineDataFlow

namespace FormalSpecBuilder

open FormalSpec.Api Anechoic.Programmatic.Endpoint

structure Basis where
  published_model : String
  published_structure : String
  declaration_snapshot : String

open CanonBuilder

structure Candidate where
  private mk ::
  formal_specs : Selection Lean.Json
  applied_hashes : List (String × String)

def compile_declarations (entries : List (Declaration Lean.Json))
    (applied : List (String × String)) : Candidate :=
  ⟨select_declarations entries, applied⟩

def Candidate.warnings (candidate : Candidate) : List Warning :=
  candidate.formal_specs.rejected.map RejectedDeclaration.warning

def access : Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := canonInputs .architecture
  db.rw := canonOutputs .architecture ++ canonRecords

end FormalSpecBuilder
