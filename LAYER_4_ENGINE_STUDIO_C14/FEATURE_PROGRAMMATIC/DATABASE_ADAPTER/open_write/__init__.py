"""C209 open_write endpoint."""


def open_write(adapter, invocation_id):
    return adapter._open(invocation_id, "RW")
