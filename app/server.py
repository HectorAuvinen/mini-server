import uasyncio as asyncio


async def handler(reader, writer):
    await reader.read(1024)
    writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nServer running")
    await writer.drain()
    await writer.wait_closed()


async def start_server():
    server = await asyncio.start_server(handler, "0.0.0.0", 80)
    print("Server running")
    await server.wait_closed()
