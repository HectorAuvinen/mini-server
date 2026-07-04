import uasyncio as asyncio
import ntptime
import time
from machine import Pin, I2C
from ssd1306 import SSD1306_I2C

TZ_OFFSET = 2 * 60 * 60  # Austria summer time; change later properly

i2c = I2C(0, scl=Pin(5), sda=Pin(4))
display = SSD1306_I2C(128, 64, i2c)


def sync_time():
    try:
        ntptime.settime()
        print("NTP time synced")
    except Exception as exc:
        print("NTP sync failed:", exc)


async def display_clock():
    sync_time()

    while True:
        now = time.localtime(time.time() + TZ_OFFSET)

        date = "{:04d}-{:02d}-{:02d}".format(now[0], now[1], now[2])
        clock = "{:02d}:{:02d}:{:02d}".format(now[3], now[4], now[5])

        display.fill(0)
        display.text(date, 0, 0)
        display.text(clock, 0, 16)
        display.show()

        await asyncio.sleep(1)
