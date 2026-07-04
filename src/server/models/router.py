from dataclasses import dataclass
from http import HTTPStatus
from typing import Any


@dataclass
class RouterResult:
    status: HTTPStatus
    result: Any


@dataclass
class OkRouterResult:
    result: Any
    status: HTTPStatus = HTTPStatus.OK


@dataclass
class NotFoundResult:
    result: str
    status: int = HTTPStatus.NOT_FOUND.value


@dataclass
class BadRequestResult:
    result: Any
    status: HTTPStatus = HTTPStatus.BAD_REQUEST


@dataclass
class ArgParseFailedResult:
    result: str = "Argument parsing failed"
    status: HTTPStatus = HTTPStatus.INTERNAL_SERVER_ERROR


@dataclass
class ParametrizedGet:
    result: Any = "Bad request"
    status: HTTPStatus = HTTPStatus.BAD_REQUEST
