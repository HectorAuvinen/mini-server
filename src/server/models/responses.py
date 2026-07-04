from dataclasses import dataclass
from http import HTTPStatus
from typing import Literal, Self

from constants.headers import CONNECTION, CONTENT_LENGTH, CONTENT_TYPE, KV_SEPARATOR, TEXT_SIMPLE
from constants.separators import BODY_SEPARATOR, HEADER_SEPARATOR
from constants.standards import ASCII, HTTP_1
from models.requests import HttpRequest


@dataclass
class ResponseLine:
    status: HTTPStatus
    protocol: Literal["HTTP/1.1", "HTTP/2", "HTTP/3"] = HTTP_1

    def to_response_format(self) -> bytes:
        line = f"{self.protocol} {self.status.value} {self.status.phrase}"
        line = line.encode(ASCII) + HEADER_SEPARATOR
        return line


@dataclass(slots=True)
class ResponseHeaders:
    content_length: int
    content_type: bytes
    connection: bytes

    def to_response_format(self) -> bytes:
        header_dict = self.to_headers_dict()
        header_lines = [k + KV_SEPARATOR + v for k, v in header_dict.items()]
        return HEADER_SEPARATOR.join(header_lines) + BODY_SEPARATOR

    def to_headers_dict(self) -> dict[bytes, bytes]:
        return {
            CONTENT_LENGTH: str(self.content_length).encode(ASCII),
            CONTENT_TYPE: self.content_type,
            CONNECTION: self.connection,
        }


# TODO: seems like this object is not necessary
@dataclass
class ResponseBody:
    body: bytes

    def to_response_format(self) -> bytes:
        return self.body


@dataclass(slots=True)
class HttpResponse:
    response_line: ResponseLine
    headers: ResponseHeaders
    body: ResponseBody

    def serialize(self) -> bytes:
        response_line_bytes = self.response_line.to_response_format()
        headers_bytes = self.headers.to_response_format()
        body_bytes = self.body.to_response_format()
        return response_line_bytes + headers_bytes + body_bytes

    @classmethod
    def from_body(cls, body_bytes: bytes, request: HttpRequest, status: HTTPStatus) -> Self:
        body = ResponseBody(body=body_bytes)

        response_line = ResponseLine(status=status, protocol=HTTP_1)  # status=HTTPStatus.OK, protocol=HTTP_1)
        response_headers = ResponseHeaders(
            # TODO: fix content_type to actually reflect content
            content_type=TEXT_SIMPLE,
            content_length=len(body_bytes),
            connection=request.headers[CONNECTION],
        )

        response = cls(
            response_line=response_line, headers=response_headers, body=body
        )  # HttpResponse(response_line=response_line, headers=response_headers, body=body)
        return response
