namespace Anechoic.Programmatic

structure DatabaseTarget where
  name : String
  storageId : String
  deriving DecidableEq, Repr

structure TableName where
  schema : String
  name : String
  deriving DecidableEq, Repr

structure TableStructureDifference where
  expected : String
  observed : String
  deriving DecidableEq, Repr

inductive DatabaseFailureKind where
  | database_unavailable
  | table_read_failed
  | unexpected_table_structure
  | table_write_failed
  | commit_outcome_unknown
  deriving DecidableEq, Repr

inductive DatabaseFailure where
  | database_unavailable (database : DatabaseTarget)
  | table_read_failed (table : TableName)
  | unexpected_table_structure (table : TableName) (difference : TableStructureDifference)
  | table_write_failed (table : TableName) (transaction_id : String)
  | commit_outcome_unknown (transaction_id : String)
  deriving DecidableEq, Repr

def DatabaseFailure.kind : DatabaseFailure → DatabaseFailureKind
  | .database_unavailable _ => .database_unavailable
  | .table_read_failed _ => .table_read_failed
  | .unexpected_table_structure .. => .unexpected_table_structure
  | .table_write_failed .. => .table_write_failed
  | .commit_outcome_unknown _ => .commit_outcome_unknown

def DatabaseFailureKind.code : DatabaseFailureKind → String
  | .database_unavailable => "database_unavailable"
  | .table_read_failed => "table_read_failed"
  | .unexpected_table_structure => "unexpected_table_structure"
  | .table_write_failed => "table_write_failed"
  | .commit_outcome_unknown => "commit_outcome_unknown"

private def present (value : String) : Bool := !value.trimAscii.isEmpty

def TableName.valid (table : TableName) : Bool := present table.schema && present table.name

def DatabaseFailure.valid : DatabaseFailure → Bool
  | .database_unavailable database => present database.name && present database.storageId
  | .table_read_failed table => table.valid
  | .unexpected_table_structure table difference =>
    table.valid && present difference.expected && present difference.observed &&
      difference.expected != difference.observed
  | .table_write_failed table transaction_id => table.valid && present transaction_id
  | .commit_outcome_unknown transaction_id => present transaction_id

end Anechoic.Programmatic
