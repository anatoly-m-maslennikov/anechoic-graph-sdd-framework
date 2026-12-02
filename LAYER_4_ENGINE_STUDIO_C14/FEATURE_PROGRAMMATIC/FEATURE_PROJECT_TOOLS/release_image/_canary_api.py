"""Read the Tool API catalog and invoke its declared query operation."""


async def catalog_query_input(client, endpoint):
    response = await client.get(endpoint + "/")
    response.raise_for_status()
    tools = response.json()["result"]["tools"]
    for tool in tools:
        if tool["name"] == "query_run":
            return tool["inputSchema"]
    raise ValueError("API catalog does not advertise query_run")


async def invoke_query(client, endpoint, arguments, *, instance=None):
    return await client.post(
        endpoint + "/",
        headers={"X-Anechoic-Project-Instance": instance} if instance else {},
        json={
            "name": "query_run",
            "arguments": arguments,
            "session_id": None,
            "public_base_url": None,
        },
    )
