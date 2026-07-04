# server.py
import uasyncio as asyncio


async def handler(reader, writer):
    await reader.read(1024)

    writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nHello")

    await writer.drain()
    await writer.wait_closed()


def serve():
    asyncio.run(_serve())


async def _serve():
    server = await asyncio.start_server(handler, "0.0.0.0", 80)
    await server.wait_closed()
