import uasyncio as asyncio
from wifi import connect_wifi
from server import start_server
from display import display_clock


async def main():
    connect_wifi()

    asyncio.create_task(display_clock())
    await start_server()


asyncio.run(main())
