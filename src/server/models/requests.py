import inspect
import logging
from typing import Literal

from constants.headers import CLOSE, CONNECTION
from constants.methods import Method
from constants.standards import ASCII, UTF_8
from utils.logging import get_logger, setup_basic_logger

logger = setup_basic_logger(level=logging.DEBUG)


@dataclass
class RouterRequest:
    method: Method
    path: str
    body: dict[str, str | int | list[str | int]] | None | str
    error: int


@dataclass
class HttpRequest:
    method: Method  # Literal[b"GET", b"POST"]
    path: bytes
    headers: dict[bytes, bytes]
    body: bytes

    def _validate_body(self):
        if not self.body:
            self.body = b"{}"

        # TODO: at some point: fix str -> bytes inefficiencies
        if self.method.decode(ASCII) == Method.GET and self.body:
            logger.debug(f"Discarding get body {self.method} - {self.body}")
            self.body = b"{}"

    def _check_connection(self):
        if CONNECTION not in self.headers:
            self.headers[CONNECTION] = CLOSE

    def _validate_headers(self):
        self._check_connection()

    def __post_init__(self):
        # if CONNECTION not in self.headers:
        #     self.headers[CONNECTION] = CLOSE
        self._validate_headers()
        self._validate_body()
        # if not self.body:
        #     self.body = b"{}"

    def close_connection(self) -> bool:
        return self.headers[CONNECTION] == CLOSE

    def to_dispatch_args(self) -> RouterRequest:  # tuple[str, str, dict[str, str]]:
        method = Method(self.method.decode(ASCII))
        path = self.path.decode(ASCII)
        body = self.body.decode(UTF_8)
        try:
            initial_body = inspect.getmembers(body)
            print(f"Without AST? {initial_body}")
            body = inspect.getsourcelines(initial_body)
            print(f"AST still {body}")
            # body = ast.literal_eval(body)
        except ValueError as err:
            logger.error(f"Error during body parsing: {err}. Check the body {body}")
            result = RouterRequest(method=method, path=path, body=body, error=1)
            return result
        # return method, path, body
        result = RouterRequest(method=method, path=path, body=body, error=0)
        return result
