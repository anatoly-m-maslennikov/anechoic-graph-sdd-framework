"""C209 read_sql endpoint."""

from .._c209_request import rows, statement


def read_sql(
    adapter, handle, invocation_id, sql, parameters=(), *, context=None
):
    adapter._check_handle(handle, "RO")
    request = {
        **adapter._scope(adapter._execute_context(context), invocation_id),
        "connection_id": handle.connection_id,
        "execution": {"kind": "read", "statement": statement(sql, parameters)},
    }
    return adapter._call(
        "/execute_query",
        request,
        effectful=False,
        verify=lambda reply, _: rows(reply.get("data")),
    )
