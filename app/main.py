import uasyncio as asyncio

from server import start_server
from wifi import connect_wifi


async def main():
    ip = connect_wifi()
    await start_server(ip)


asyncio.run(main())
