# # wifi.py
from secrets import SSID, PW
import network
import time


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        wlan.connect(SSID, PW)
        while not wlan.isconnected():
            time.sleep(1)

    print(wlan.ifconfig())
    return wlan.ifconfig()[0]  # Return the IP address


# # wifi.py
# from secrets import SSID, PW
# import network
# import time
#
#
# def connect_wifi():
#     wlan = network.WLAN(network.STA_IF)
#     wlan.active(True)
#
#     if not wlan.isconnected():
#         wlan.connect(SSID, PW)
#         while not wlan.isconnected():
#             time.sleep(1)
#
#     print(wlan.ifconfig())
