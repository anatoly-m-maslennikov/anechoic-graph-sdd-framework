import Processors

namespace Anechoic.Programmatic.Endpoint

/-- A validated build commits; an empty Project input has no publication effect. -/
def modelSettlements (committed : Shape) : Shape :=
  .alternatives [committed, .record [("settlement", .literal "no_project_input")] []]

/-- The Model Manifest set pins the entity, relation, and Occurrent declarations. -/
def compileModelAndTemplates : Contract :=
  let sourcePins : List (String × Shape) := [("model_manifest_set", digest), ("template_set", digest)]
  contract .projectModel "compileModelAndTemplates" .compileModelAndTemplates .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ sourcePins }
    (modelSettlements (formalProcessorReceipt "project_model" sourcePins
      [("compiled_model", boundTable), ("resolved_templates", boundTable)]))
    [success [.derived, .appliedHash], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def projectModelEndpoints : List Contract := [compileModelAndTemplates]

end Anechoic.Programmatic.Endpoint
