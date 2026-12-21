"""C209 write_sql endpoint."""

from .._c209_request import statement


def write_sql(adapter, handle, invocation_id, transaction_id, sql, parameters=(), *, context=None):
    return adapter._write(handle, invocation_id, transaction_id,
                          [statement(sql, parameters)], adapter._execute_context(context))
