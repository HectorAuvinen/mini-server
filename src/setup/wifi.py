import os
import webrepl
import network
from network import hostname, country, phy_mode, ipconfig
from time import sleep

from setup.wifi_connection import WifiConnection


webrepl.start()

from setup.secrets import SSID, PW


conn = WifiConnection((SSID, PW))
conn._startup()
print(conn.cur_wifis)
print(conn.cur_aps)
