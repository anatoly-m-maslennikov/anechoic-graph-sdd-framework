import Processors

namespace Anechoic.Programmatic.Endpoint

def compileModelAndTemplates : Contract :=
  let sourcePins : List (String × Shape) := [("model_manifest_set", digest), ("template_set", digest)]
  contract .projectModel "compileModelAndTemplates" .compileModelAndTemplates .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ sourcePins }
    (formalProcessorReceipt "project_model" sourcePins
      [("compiled_model", boundTable), ("resolved_templates", boundTable)])
    [success [.derived, .appliedHash], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def build_model : Contract :=
  { compileModelAndTemplates with
    name := "build_model"
    callers := components.map Principal.component
    input := { required := [runtimeScopeField] }
    output := .record [("attempt_id", .text), ("warnings",
      .array (.record [("source", .text), ("diagnostic", .text)] []))] []
    cases := compileModelAndTemplates.cases.map fun branch =>
      if branch.kind == .succeeded then success [.derived, .appliedHash, .buildRecords]
      else { branch with faults := branch.faults.filter (· != .validation) } }

def projectModelEndpoints : List Contract := [compileModelAndTemplates]

end Anechoic.Programmatic.Endpoint
