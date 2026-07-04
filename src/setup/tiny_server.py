# main.py
import socket
import network
import time

SSID = "ZTE_928345_Guest"
PW = "6Y23D44C77"


def connect_wifi():
    network.country("AU")
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.config(pm=wlan.PM_POWERSAVE)
    wlan.config(txpower=10)

    if not wlan.isconnected():
        wlan.connect(SSID, PW)

        for _ in range(15):
            if wlan.isconnected():
                break
            print("WiFi status:", wlan.status())
            time.sleep(1)

    if not wlan.isconnected():
        raise RuntimeError("WiFi connection failed")

    print("Connected:", wlan.ifconfig())
    return wlan


def http_response(body):
    return (
        "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n" + body
    )


def start_server():
    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]

    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(1)

    print("Server listening on http://<esp-ip>/")

    while True:
        client, addr = s.accept()
        print("Client:", addr)

        request = client.recv(1024)
        print(request)

        body = """
        <html>
          <head><title>Bean Server</title></head>
          <body>
            <h1>How many cool things can we do with something like this??? Server</h1>
            <p>It works.</p>
          </body>
        </html>
        """

        client.send(http_response(body))
        client.close()


wlan = connect_wifi()
start_server()
