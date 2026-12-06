import LoaderContracts

namespace Anechoic.Programmatic.Endpoint

/-- Read admitted source through File Adapter. Use the active formal basis to
    stage source, import occurrences, and call facts. Write STG and assigned parse
    issue rows through DB Adapter. Implementation Analysis owns access verdicts. -/
def load_implementation : Contract :=
  contract .implementationLoader "load_implementation" .stageImplementation .internal [.component .engineRuntime]
    { required := loaderRequestFields .implementation }
    (stagingReceiptShape .implementation)
    [success [.staging, .diagnostics], failure [.sourceRead, .invalidBasis, .sql], uncertainty]

def settleImplementationLoad : RuntimeState → LoaderBatch → LoaderIssueTable → LoaderCommit → Option RuntimeState :=
  settleLoaderCommit .implementation

def implementationLoaderEndpoints : List Contract := [load_implementation]

end Anechoic.Programmatic.Endpoint
