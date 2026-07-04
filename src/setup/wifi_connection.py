from time import sleep
from network import STAT_GOT_IP, WLAN, AP_IF, STA_IF, country, ipconfig, phy_mode
import network


# ap = network.WLAN(network.AP_IF)
# foo = network.WLAN(network.STA_IF)


class WifiConnection:
    def __init__(self, creds) -> None:
        self.ap = WLAN(AP_IF)
        self.sta = WLAN(STA_IF)
        self.creds = creds
        self.status_map = {v: k for k, v in network.__dict__.items()}

    def _get_config(self) -> dict[str, str]:
        print(f"config {country()}{phy_mode()}{dir(ipconfig)}{self.creds}")

    def _get_state(self, client: WLAN) -> bool:
        return client.active()

    def _toggle(self) -> None:
        self.ap.active(not self._get_state(client=self.ap))
        self.sta.active(not self._get_state(client=self.sta))

    def _toggle_off(self) -> None:
        self.ap.active(False)
        self.sta.active(False)

    def _toggle_on(self) -> None:
        self.ap.active(True)
        self.sta.active(True)

    def both_active(self) -> None:
        return self.ap.active() and self.sta.active()

    def _startup(self) -> None:
        self._toggle_on()
        self.cur_wifis = self.scan_wifi()
        self.cur_aps = self.scan_access_points()
        self._login()

    def _scan(self, result: tuple[bytes, int, str]) -> dict[str, str]:
        keys = ["ssid", "ssid_b", "channel", "something", "sec", "hidden"]
        res_dict = {}
        # result = wifi.scan()
        keys = [{i: j for i, j in zip(keys, res)} for res in result]
        return keys

    def scan_wifi(self) -> str:
        scan_result = self.sta.scan()
        # res = self._scan(wifi=self.sta)
        res = self._scan(result=scan_result)
        return res

    def scan_access_points(self) -> str:
        scan_result = self.ap.scan()
        res = self._scan(result=scan_result)
        return res

    def _login(self):
        while True:
            self.sta.connect(self.creds[0], self.creds[1])
            sta_status = self.sta.status()
            if self.sta.status() == STAT_GOT_IP:
                print(f"{self.status_map.get(sta_status)} {self.sta.isconnected()}")
                break
            sleep(1)
