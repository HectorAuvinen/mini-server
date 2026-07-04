# This file is executed on every boot (including wake-boot from deepsleep)
# import esp
# esp.osdebug(None)
import webrepl

webrepl.start()

# import os
import network
from utime import sleep


# initialise WIFI
network.country("AU")
sta_if = network.WLAN(network.STA_IF)

sta_if.active(False)
sta_if.active(True)

# sta_if.config(pm=sta_if.PM_NONE) # disable power management, seems to need active(TRUE) first
# sta_if.config(pm=sta_if.PM_PERFORMANCE) # disable power management, seems to need active(TRUE) first
sta_if.config(
    pm=sta_if.PM_POWERSAVE
)  # disable power management, seems to need active(TRUE) first


SSID = "ZTE_928345_Guest"
PW = "6Y23D44C77"
if not sta_if.isconnected():
    loopnum = 0
    try:
        sta_if.active(True)
        sta_if.config(txpower=10)
        sta_if.connect(SSID, PW)
        # print(os.environ["GUEST_WIFI_SSID"])
        # sta_if.connect(os.environ["GUEST_WIFI_SSID"], os.environ["GUEST_WIFI_P_SSID"])
        print("Maybe connected now: {}...".format(sta_if.status()))
        sleep(1)
    except:
        print("well that attempt failed")
        sta_if.disconnect()
        sta_if.active(False)

    while loopnum < 10:
        print("Got status {}...".format(sta_if.status()))
        if sta_if.status() == 1010:  # CONNECTED
            break
        loopnum = loopnum + 1
        sleep(1)
# Replace with your credentials
# connect_wifi("ZTE_928345_Guest", "6Y23D44C77")


# Wait a few seconds, then check connection status
# print(wlan.isconnected())
# SSID:	ZTE_928345
# Protocol:	Wi-Fi 5 (802.11ac)
# Security type:	WPA2-Personal
# Manufacturer:	Intel Corporation
# Description:	Intel(R) Wireless-AC 9560 160MHz
# Driver version:	23.110.0.5
# Network band (channel):	5 GHz (52)
# Aggregated link speed (Receive/Transmit):	702/866 (Mbps)
# Link-local IPv6 address:	fe80::136f:52d0:977b:c1df%27
# IPv4 address:	192.168.0.228
# IPv4 default gateway:	192.168.0.1
# IPv4 DNS servers:	192.168.0.1 (Unencrypted)
# Physical address (MAC):	4C:1D:96:7A:BA:6B
