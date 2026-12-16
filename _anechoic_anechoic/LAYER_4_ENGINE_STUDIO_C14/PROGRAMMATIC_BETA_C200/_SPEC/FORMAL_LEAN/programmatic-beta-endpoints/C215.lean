import CanonBuilder
import EntryManifest
import PipelineDataFlow

namespace FormalSpecBuilder

open FormalSpec.Api Anechoic.Programmatic.Endpoint

structure Basis where
  published_model : String
  published_structure : String
  declaration_snapshot : String

structure Candidate where
  formal_specs : String
  applied_hashes : List (String × String)

def access : Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := canonInputs .architecture
  db.rw := canonOutputs .architecture ++ canonRecords

end FormalSpecBuilder
