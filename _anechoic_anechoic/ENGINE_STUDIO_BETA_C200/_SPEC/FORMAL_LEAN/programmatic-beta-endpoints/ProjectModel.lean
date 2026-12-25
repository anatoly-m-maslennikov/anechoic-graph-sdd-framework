import Processors

namespace Anechoic.Programmatic.Endpoint

def build_model : Contract :=
  contract .projectModel "build_model" .compileModelAndTemplates .internal (components.map Principal.component)
    { required := [runtimeScopeField] }
    (.record [("attempt_id", .text), ("warnings",
      .array (.record [("source", .text), ("diagnostic", .text)] []))] [])
    [success [.derived, .appliedHash, .buildRecords], failure [.invalidBasis, .sourceRead, .sql], uncertainty]

def projectModelEndpoints : List Contract := [build_model]

end Anechoic.Programmatic.Endpoint
