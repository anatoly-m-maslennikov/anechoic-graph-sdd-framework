import C211
import DbAdapter
import DbAdapterSolution

/- Spec-vs-spec fixture: C211 staging projected into C209/C202 admission. -/
namespace C211DatabaseAlignmentFixtures

open Anechoic.AnechoicLoad Anechoic.Foreground Anechoic.LocalDatabase
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.DbAdapter.Solution
open FormalSpec FormalSpec.Api

def scope : RuntimeScope := ⟨"project", "runtime", "instance"⟩
def path : DatabasePath := ⟨"/fixture/project.duckdb"⟩
def writer : Connection .rw := ⟨path, "server", "writer"⟩
def projectDb : ProjectDatabase := ⟨scope, writer⟩
def batch : LoaderBatch :=
  ⟨scope, "watcher", "generation-1", none, .foreground, ["atoms"], none, none, none,
    [.created "atoms/good", .created "atoms/bad"]⟩
def request : LoadRequest := ⟨"attempt-1", batch⟩
def changes : List CapturedChange :=
  [⟨.created "atoms/good", .parsed ⟨"good", "atoms/good", .null, .null⟩⟩,
   ⟨.created "atoms/bad", .malformed ⟨"bad", "atoms/bad", "parse", "invalid"⟩⟩]
def staged : TransactionRequest := stage_transaction writer request changes

def target : DatabaseTarget := ⟨"project-db", "storage-pin"⟩
def grantScope : AccessScope :=
  ⟨scope.project, scope.runtime, scope.instanceId, .anechoicLoader, "local-database", "load_anechoic"⟩
def observed : Scope := ⟨scope.project, scope.runtime, scope.instanceId⟩

/-- Only the representation changes here: statement SQL and ordering are taken
    directly from C211; the pin represents its typed JSON parameter list. -/
def sqlCommand (statement : SqlStatement) : SqlCommand :=
  ⟨statement.sql, "typed-json-parameters"⟩
def sqlOperationOf (transaction : TransactionRequest) : DatabaseOperation :=
  .transaction transaction.connection.connection_id transaction.transaction_id
    ((transaction.first :: transaction.rest).map sqlCommand)
def sqlOperation : DatabaseOperation := sqlOperationOf staged
def writeCall : DatabaseCall :=
  ⟨"invoke-stage", target, ⟨grantScope, .dbAdapter, .dbWrite⟩, sqlOperation⟩
def admission : DatabaseAdmission :=
  ⟨writeCall, observed, .anechoicLoader, .component .dbAdapter,
   ⟨observed, .component .anechoicLoader, .dbAdapter, "write_sql"⟩,
   ⟨observed, .component .dbAdapter, .dbServer, "execute_query"⟩,
   ⟨⟨grantScope, .dbAdapter, .dbWrite, .rw⟩, target, [], []⟩,
   some ⟨.anechoicLoader, grantScope, target, "load_anechoic"⟩⟩
def openingAdmission : DatabaseAdmission :=
  let operation := DatabaseOperation.openConnection .rw
  let call : DatabaseCall :=
    ⟨"invoke-open", target, ⟨grantScope, .dbAdapter, .dbWrite⟩, operation⟩
  ⟨call, observed, .anechoicLoader, .component .dbAdapter,
   ⟨observed, .component .anechoicLoader, .dbAdapter, "open_write"⟩,
   ⟨observed, .component .dbAdapter, .dbServer, "open_database"⟩,
   ⟨⟨grantScope, .dbAdapter, .dbWrite, .rw⟩, target, [], []⟩, none⟩
def opening : DatabaseOpening :=
  ⟨openingAdmission.call,
    ⟨writer.connection_id, target, scope.project, scope.runtime, scope.instanceId, .anechoicLoader, .rw⟩⟩

/-- Projection uses the actual C211 transaction passed to the commit port,
    not an independently authored surrogate. -/
def admissionFor (transaction : TransactionRequest) : DatabaseAdmission :=
  { admission with call := { writeCall with operation := sqlOperationOf transaction } }
def wrongCapability : InternalBatchCapability :=
  ⟨.anechoicLoader, grantScope, target, "other_loader_operation"⟩
def wrongOperation : DatabaseAdmission :=
  { admission with internalBatch := some wrongCapability }

end C211DatabaseAlignmentFixtures
