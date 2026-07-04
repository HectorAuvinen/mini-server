from server.server import HTTPServer


async def start_server(server: HTTPServer):
    server_task = asyncio.create_task(server.start_server())
    _ = await asyncio.wait_for(server.ready.wait(), timeout=1)

    return server_task


async def close_server(server: HTTPServer, server_task: asyncio.Task):
    await server.stop_server()
    await server_task


async def test_get_valid_empty_body(test_client: HTTPConnection):
    router = Router()
    router.add_route_handler("GET", "/", get_handler)

    server = HTTPServer("localhost", 8080, router)

    server_task = await start_server(
        server=server
    )  # asyncio.create_task(server.start_server())

    # await asyncio.wait_for(server.ready.wait(), timeout=2)

    resp = await asyncio.to_thread(get, client=test_client, endpoint="/")

    handler_result = get_handler()
    handler_bytes = json.dumps(handler_result).encode()
    handler_len = str(len(json.dumps(handler_result)))

    assert resp.getheaders() == [
        ("content-length", handler_len),
        # TODO: this is wrong
        ("content-type", "text/simple"),
        ("connection", "close"),
    ]
    assert resp.read() == handler_bytes
    assert resp.getcode() == 200
    assert resp.reason == "OK"

    await close_server(server=server, server_task=server_task)
