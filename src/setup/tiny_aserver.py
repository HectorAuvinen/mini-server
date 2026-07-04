# main.py
import uasyncio as asyncio
import network
import json
import time

from secrets import SSID, PW

UTF_8 = "utf-8"

BODY_SEPARATOR = b"\r\n\r\n"
HEADER_SEPARATOR = b"\r\n"
KV_SEPARATOR = b":"
CONTENT_LENGTH = b"content-length"

HTTP_OK = 200
HTTP_BAD_REQUEST = 400
HTTP_NOT_FOUND = 404
HTTP_INTERNAL_ERROR = 500

STATUS_TEXT = {
    HTTP_OK: "OK",
    HTTP_BAD_REQUEST: "Bad Request",
    HTTP_NOT_FOUND: "Not Found",
    HTTP_INTERNAL_ERROR: "Internal Server Error",
}


class HttpRequest:
    def __init__(self, method, path, protocol, headers, body):
        self.method = method
        self.path = path
        self.protocol = protocol
        self.headers = headers
        self.body = body

    def close_connection(self):
        connection = self.headers.get(b"connection", b"").lower()
        return connection == b"close"


class HttpResponse:
    def __init__(self, body, status=HTTP_OK, content_type="application/json"):
        self.body = body
        self.status = status
        self.content_type = content_type

    def serialize(self):
        if isinstance(self.body, str):
            body = self.body.encode(UTF_8)
        else:
            body = self.body

        status_text = STATUS_TEXT.get(self.status, "Unknown")

        headers = (
            "HTTP/1.1 {} {}\r\n"
            "Content-Type: {}\r\n"
            "Content-Length: {}\r\n"
            "Connection: close\r\n"
            "\r\n"
        ).format(
            self.status,
            status_text,
            self.content_type,
            len(body),
        )

        return headers.encode(UTF_8) + body


class Router:
    def __init__(self):
        self.routes = {}

    def add(self, method, path, handler):
        self.routes[(method.upper(), path)] = handler

    def dispatch(self, request):
        key = (request.method, request.path)

        handler = self.routes.get(key)
        if handler is None:
            return HttpResponse(
                json.dumps(
                    {
                        "ok": False,
                        "error": "not found",
                        "method": request.method,
                        "path": request.path,
                    }
                ),
                status=HTTP_NOT_FOUND,
            )

        try:
            result = handler(request)
            return HttpResponse(json.dumps(result), status=HTTP_OK)
        except Exception as exc:
            return HttpResponse(
                json.dumps(
                    {
                        "ok": False,
                        "error": str(exc),
                    }
                ),
                status=HTTP_INTERNAL_ERROR,
            )


class HTTPServer:
    def __init__(self, host, port, router, buffer_size=1024):
        self.host = host
        self.port = port
        self.router = router
        self.buffer_size = buffer_size

    async def start_server(self):
        server = await asyncio.start_server(
            self._handle_client,
            self.host,
            self.port,
        )

        print("HTTP server running on {}:{}".format(self.host, self.port))
        await server.wait_closed()

    async def _handle_client(self, reader, writer):
        buffer = b""

        try:
            while True:
                chunk = await reader.read(self.buffer_size)

                if not chunk:
                    break

                buffer += chunk

                request, buffer = self.extract_request(buffer)

                if request is None:
                    continue

                response = self.router.dispatch(request)
                writer.write(response.serialize())
                await writer.drain()

                break

        except Exception as exc:
            response = HttpResponse(
                json.dumps(
                    {
                        "ok": False,
                        "error": str(exc),
                    }
                ),
                status=HTTP_INTERNAL_ERROR,
            )
            writer.write(response.serialize())
            await writer.drain()

        finally:
            await writer.wait_closed()

    def extract_request(self, buffer):
        body_start = buffer.find(BODY_SEPARATOR)

        if body_start == -1:
            return None, buffer

        raw_headers = buffer[:body_start]
        tentative_body = buffer[body_start + len(BODY_SEPARATOR) :]

        header_lines = raw_headers.split(HEADER_SEPARATOR)

        if not header_lines:
            return None, buffer

        request_line = header_lines[0].split()

        if len(request_line) != 3:
            raise ValueError("invalid request line")

        method = request_line[0].decode(UTF_8).upper()
        path = request_line[1].decode(UTF_8)
        protocol = request_line[2].decode(UTF_8)

        path = path.split("?", 1)[0]

        headers = {}

        for line in header_lines[1:]:
            if KV_SEPARATOR not in line:
                continue

            key, value = line.split(KV_SEPARATOR, 1)
            headers[key.strip().lower()] = value.strip()

        content_length = int(headers.get(CONTENT_LENGTH, b"0"))

        if len(tentative_body) < content_length:
            return None, buffer

        body = tentative_body[:content_length]
        remaining = tentative_body[content_length:]

        return HttpRequest(
            method=method,
            path=path,
            protocol=protocol,
            headers=headers,
            body=body,
        ), remaining


def connect_wifi():
    network.country("AU")

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.config(pm=wlan.PM_POWERSAVE)
    wlan.config(txpower=10)

    if not wlan.isconnected():
        print("Connecting to WiFi...")
        wlan.connect(SSID, PW)

        for _ in range(20):
            if wlan.isconnected():
                break
            print("WiFi status:", wlan.status())
            time.sleep(1)

    if not wlan.isconnected():
        raise RuntimeError("WiFi connection failed")

    print("WiFi connected")
    print("IP config:", wlan.ifconfig())

    return wlan


def index_handler(request):
    return {
        "ok": True,
        "message": "ESP32-C3 HTTP server is running",
    }


def status_handler(request):
    wlan = network.WLAN(network.STA_IF)

    return {
        "ok": True,
        "connected": wlan.isconnected(),
        "ifconfig": wlan.ifconfig(),
    }


def echo_handler(request):
    body = request.body.decode(UTF_8) if request.body else ""

    return {
        "ok": True,
        "method": request.method,
        "path": request.path,
        "body": body,
    }


async def main():
    connect_wifi()

    router = Router()
    router.add("GET", "/", index_handler)
    router.add("GET", "/status", status_handler)
    router.add("POST", "/echo", echo_handler)

    server = HTTPServer("0.0.0.0", 80, router)
    await server.start_server()


asyncio.run(main())
