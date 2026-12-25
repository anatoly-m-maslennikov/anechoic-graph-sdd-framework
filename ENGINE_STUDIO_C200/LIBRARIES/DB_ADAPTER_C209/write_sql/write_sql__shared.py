"""C209 write_sql endpoint."""

from .._c209_request import statement


def write_sql(
    adapter,
    handle,
    invocation_id,
    transaction_id,
    sql=None,
    parameters=(),
    *,
    context=None,
    statements=None,
    batch_context=None,
):
    if statements is None:
        if batch_context is not None:
            raise ValueError("C209 batch requires a statement list")
        return adapter._write(
            handle,
            invocation_id,
            transaction_id,
            [statement(sql, parameters)],
            adapter._execute_context(context),
        )
    if sql is not None or parameters or context is not None:
        raise ValueError("C209 write must select one admission path")
    admitted = adapter._execute_batch_context(batch_context)
    if not isinstance(statements, (tuple, list)) or not statements:
        raise ValueError("C209 batch requires at least one statement")
    prepared = [statement(text, bindings) for text, bindings in statements]
    return adapter._write(
        handle, invocation_id, transaction_id, prepared, admitted
    )
