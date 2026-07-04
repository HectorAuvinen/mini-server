import uasyncio as asyncio

from display import display_clock, set_latest_request

global_boa = []


async def handler(reader, writer):
    request = await reader.read(1024)

    print("Request:")
    print(request)

    global_boa.append(request)

    try:
        set_latest_request(request)
    except Exception as exc:
        print("Display update failed:", exc)

    response = (
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: text/plain\r\n"
        b"Connection: close\r\n"
        b"\r\n"
        b"Server running"
    )

    writer.write(response)
    await writer.drain()
    await writer.wait_closed()


async def start_server(ip):
    asyncio.create_task(display_clock(ip))
    server = await asyncio.start_server(handler, "0.0.0.0", 80)
    print("Server running on", ip)
    await server.wait_closed()
