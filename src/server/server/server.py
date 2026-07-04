import asyncio

# from http import HTTPStatus
import uaiohttpclient

print(dir())
print(dir(uaiohttpclient))
import json
import logging
import socket

from server.constants.headers import (
    CONTENT_LENGTH,
    KV_SEPARATOR,
)
from server.constants.standards import UTF_8
from server.models.requests import HttpRequest, RouterRequest
from server.models.responses import (
    HttpResponse,
)
from server.router import Router
from server.constants.separators import (
    BODY_SEPARATOR,
    HEADER_SEPARATOR,
    LEN_BODY_SEPARATOR,
)
from server.utils.logging import setup_basic_logger

logger = setup_basic_logger(level=logging.DEBUG)


class HTTPServer:
    def __init__(
        self,
        host: str,
        port: int,
        router: Router,
        buffer_size: int = 4096,
        encoding: str = UTF_8,
    ):
        self.host = host
        self.port = port
        self.router = router
        self.buffer_size = buffer_size
        self.encoding = encoding
        self.socket: socket.socket | None = None
        self._running = False
        # self.timeout = timeout
        self.ready = asyncio.Event()
        self._shutdown = asyncio.Event()
        self.receive_timeout = 10.0
        self.accept_timeout = 1.0
        self.send_timeout = 1.0

    async def start_server(self):
        loop = asyncio.get_running_loop()

        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.setblocking(False)
        self.socket.bind((self.host, self.port))
        self.socket.listen()

        self._running = True
        self.ready.set()
        logger.info(f"server started at {self.host}:{self.port}")

        try:
            while not self._shutdown.is_set():
                try:
                    client, _ = await asyncio.wait_for(
                        loop.sock_accept(self.socket),
                        timeout=self.accept_timeout,
                    )
                except asyncio.TimeoutError:
                    continue

                asyncio.create_task(self._handle_client(client))
        finally:
            await self._cleanup()

    async def stop_server(self):
        logger.info("Stopping server")
        self._shutdown.set()

    async def _cleanup(self):
        self._running = False
        if self.socket:
            self.socket.close()
            self.socket = None
        logger.info("Server stopped")

    # TODO move request specific logic to the object?
    # def _close_connection(self, request: HttpRequest) -> bool:
    #     return request.headers[CONNECTION] == CLOSE

    async def _handle_client(self, client: socket.socket):
        loop = asyncio.get_running_loop()
        buffer = b""

        try:
            while True:
                try:
                    chunk = await asyncio.wait_for(
                        loop.sock_recv(client, self.buffer_size),
                        timeout=self.receive_timeout,
                    )
                    logger.debug(f"Got chunk of length {len(chunk)}")
                except asyncio.TimeoutError:
                    break

                if not chunk:
                    break

                buffer += chunk

                while buffer:
                    request, buffer = self.extract_request(buffer)
                    logger.debug(f"Extracted request {request} and buffer {buffer}")
                    if not request:
                        break

                    response = self.create_response(request)
                    logger.debug(f"Sending response {response}")

                    sent_response = await asyncio.wait_for(
                        loop.sock_sendall(client, response),
                        timeout=self.send_timeout,
                    )
                    assert sent_response is None

                    if request.close_connection():
                        return
        finally:
            client.close()

    def _find_body_start(self, buffer: bytes) -> int:
        return buffer.find(BODY_SEPARATOR)

    def _split_headers_and_body(
        self, buffer: bytes, body_separator: int
    ) -> tuple[bytes, bytes]:
        return buffer[:body_separator], buffer[body_separator + LEN_BODY_SEPARATOR :]
        # OR
        # headers, rest = buffer.split(BODY_SEPARATOR,1)

    def _split_rows(self, rows: bytes) -> list[bytes]:
        return rows.split(HEADER_SEPARATOR)

    def _extract_header_lines(self, raw_headers: list[bytes]) -> dict[bytes, bytes]:
        return {
            k.strip().lower(): v.strip()
            for line in raw_headers
            # if b":" in line
            if KV_SEPARATOR in line
            for k, v in [line.split(KV_SEPARATOR, 1)]
        }

    def _content_length_from_headers(self, headers: dict[bytes, bytes]) -> int:
        return int(headers.get(CONTENT_LENGTH, 0))

    def body_is_incomplete(self, content_length: int, body: bytes) -> bool:
        return len(body) < content_length

    def extract_request(
        self, buffer: bytes
    ) -> tuple[None, bytes] | tuple[HttpRequest, bytes]:
        logger.debug(f"Parsing buffer: {buffer}")
        body_start = self._find_body_start(buffer=buffer)
        if body_start == -1:
            logger.debug(f"No body found in buffer {buffer}")
            return None, buffer

        headers, tentative_body = self._split_headers_and_body(
            buffer=buffer, body_separator=body_start
        )

        headers = self._split_rows(headers)

        method, path, protocol = headers.pop(0).split()

        headers = self._extract_header_lines(raw_headers=headers)

        content_length = self._content_length_from_headers(headers=headers)

        if content_length > 0 and self.body_is_incomplete(
            content_length=content_length, body=tentative_body
        ):
            return None, buffer

        body = tentative_body[:content_length]
        remaining = tentative_body[content_length:]

        logger.debug(
            f"Returning method {method} path {path} protocol {protocol} and \nheaders {headers} and \nbody {body}"
        )

        return HttpRequest(
            method=method,
            path=path,
            headers=headers,
            body=body,
        ), remaining

    def handle_invalid_body_response(
        self, request: HttpRequest, router_request: RouterRequest
    ) -> bytes:
        body_content = f"body parsing failed:\nPath:{router_request.method, router_request.path}\nError:{router_request.error}\nBody:{router_request.body}"
        body_bytes = body_content.encode(UTF_8)
        response = HttpResponse.from_body(
            body_bytes=body_bytes, request=request, status=HTTPStatus.BAD_REQUEST
        )

        return response.serialize()

    def handle_router_result_response(
        self, request: HttpRequest, handler_result: dict[str, str]
    ) -> bytes:
        body_content = json.dumps(handler_result).encode(UTF_8)
        # TODO: fix content_type to actually reflect content
        response = HttpResponse.from_body(
            body_bytes=body_content, request=request, status=HTTPStatus.OK
        )
        return response.serialize()

    def create_response(self, request: HttpRequest) -> bytes:
        router_request = request.to_dispatch_args()
        if router_request.error == 1:
            result = self.handle_invalid_body_response(
                request=request, router_request=router_request
            )
            return result

        handler_result = self.router.dispatch_request(
            method=router_request.method,
            path=router_request.path,
            body=router_request.body,
        )

        response = self.handle_router_result_response(
            request=request, handler_result=handler_result
        )
        return response
