import LoaderContracts

namespace Anechoic.Programmatic.Endpoint

/-- Read admitted files through File Adapter and parse their source formats.
    Stage Atoms, Manifests, Templates, and other ANECHOIC source independently
    of the Project schema. Write STG and assigned parse issue rows through DB Adapter. -/
def load_anechoic : Contract :=
  contract .anechoicLoader "load_anechoic" .stageAnechoic .internal [.component .engineRuntime]
    { required := loaderRequestFields .anechoic }
    (stagingReceiptShape .anechoic)
    [success [.staging, .diagnostics], failure [.sourceRead, .invalidBasis, .sql], uncertainty]

def settleAnechoicLoad : RuntimeState → LoaderBatch → LoaderIssueTable → LoaderCommit → Option RuntimeState :=
  settleLoaderCommit .anechoic

def anechoicLoaderEndpoints : List Contract := [load_anechoic]

end Anechoic.Programmatic.Endpoint
