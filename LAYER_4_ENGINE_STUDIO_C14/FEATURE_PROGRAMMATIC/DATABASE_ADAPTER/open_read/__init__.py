"""C209 open_read endpoint."""


def open_read(adapter, invocation_id):
    return adapter._open(invocation_id, "RO")
