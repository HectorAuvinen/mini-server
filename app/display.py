import json
import time

import ntptime
import uasyncio as asyncio
from machine import I2C, Pin
from ssd1306 import SSD1306_I2C

TZ_OFFSET = 2 * 60 * 60

latest_request = "Waiting for data..."

i2c = I2C(0, scl=Pin(5), sda=Pin(4), freq=100000)
display = SSD1306_I2C(128, 64, i2c)


def sync_time():
    try:
        ntptime.settime()
        print("NTP time synced")
    except Exception as exc:
        print("NTP sync failed:", exc)


def set_latest_request(raw_request):
    global latest_request

    if isinstance(raw_request, bytes):
        raw_request = raw_request.decode("utf-8", "ignore")

    body = raw_request.split("\r\n\r\n", 1)

    if len(body) == 2 and body[1]:
        latest_request = body[1]
    else:
        latest_request = raw_request[:80]


def _shorten(text, max_len=16):
    text = str(text)
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "~"


def _format_sensor_line():
    try:
        data = json.loads(latest_request)
        samples = data.get("data", [])

        if not samples:
            return "No samples"

        last = samples[-1]

        temp = last.get("temperature")
        pressure = last.get("pressure")
        altitude = last.get("altitude")

        return "T:{:.1f} P:{:.0f}".format(temp, pressure / 100)

    except Exception:
        return _shorten(latest_request, 16)


async def display_clock(ip):
    sync_time()

    while True:
        now = time.localtime(time.time() + TZ_OFFSET)

        date = "{:04d}-{:02d}-{:02d}".format(now[0], now[1], now[2])
        clock = "{:02d}:{:02d}:{:02d}".format(now[3], now[4], now[5])
        sensor_line = _format_sensor_line()

        display.fill(0)
        display.text(date, 0, 0)
        display.text(clock, 0, 12)
        display.text(ip, 0, 28)
        display.text(sensor_line, 0, 44)
        display.show()

        await asyncio.sleep(1)
