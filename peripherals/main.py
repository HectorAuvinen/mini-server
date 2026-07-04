import asyncio
import json
import time

import network
from bmp180 import BMP180
from machine import I2C, Pin
from secrets import PW, SSID

global_boo = []


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(SSID, PW)
        while not wlan.isconnected():
            time.sleep(1)

    ip = wlan.ifconfig()[0]
    print("Connected:", ip)
    return ip


async def async_http_post(host="192.168.0.56", path="/", port=80):
    if not global_boo:
        return

    body = json.dumps({"data": global_boo})

    try:
        print(f"Connecting to {host}:{port}...")
        reader, writer = await asyncio.open_connection(host, port)

        request = (
            f"POST {path} HTTP/1.1\r\n"
            f"Host: {host}\r\n"
            f"Content-Type: application/json\r\n"
            f"Content-Length: {len(body)}\r\n"
            f"Connection: close\r\n"
            f"\r\n"
            f"{body}"
        )

        writer.write(request.encode())
        await writer.drain()

        print("Response:")

        while True:
            line = await reader.readline()
            if not line:
                break
            print(line.decode().rstrip())

        await writer.close()

        # Clear sent samples
        global_boo.clear()

    except Exception as e:
        print("HTTP error:", e)


async def sensor_task():
    i2c = I2C(0, scl=Pin(7), sda=Pin(6), freq=100000)

    print("I2C devices:", i2c.scan())

    bmp = BMP180(i2c)

    while True:
        temp = bmp.temperature
        pressure = bmp.pressure
        altitude = bmp.altitude

        sample = {
            "temperature": temp,
            "pressure": pressure,
            "altitude": altitude,
        }

        global_boo.append(sample)

        print(sample)

        await asyncio.sleep(0.5)


async def uploader_task():
    while True:
        await asyncio.sleep(2)
        await async_http_post(host="192.168.0.56", port=80)


async def main():
    connect_wifi()

    asyncio.create_task(sensor_task())
    asyncio.create_task(uploader_task())

    while True:
        await asyncio.sleep(3600)


asyncio.run(main())
