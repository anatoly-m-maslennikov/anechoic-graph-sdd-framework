import CanonBuilder
import EntryManifest
import PipelineDataFlow

namespace StructureBuilder

open FormalSpec.Api Anechoic.Programmatic.Endpoint

structure Basis where
  published_model : String
  identity_snapshot : String

structure Candidate where
  project_identity : Option String
  component_identities : String
  endpoint_identities : String
  applied_hashes : List (String × String)

def access : Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := canonInputs .projectStructure
  db.rw := canonOutputs .projectStructure ++ canonRecords

end StructureBuilder
