"""C209 provision_database endpoint."""


def provision_database(adapter, invocation_id):
    request = adapter._scope(adapter._context, invocation_id)
    return adapter._call(
        "/create_database",
        request,
        effectful=True,
        verify=adapter._valid_create,
    )
