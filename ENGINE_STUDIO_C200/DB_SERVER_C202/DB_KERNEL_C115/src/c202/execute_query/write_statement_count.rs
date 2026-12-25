//! Pure C202 write arity rule, called after Runtime grant admission.

pub fn write_statement_count_allowed(statement_count: u32, internal_batch_granted: bool) -> bool {
    statement_count != 0 && (statement_count == 1 || internal_batch_granted)
}
