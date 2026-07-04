from dataclasses import dataclass


# @dataclass(slots=True)
# class HttpResponse:
#     request_line: ResponseLine
#     headers: ResponseHeaders
#     body: dict[bytes, bytes] = field(default_factory=dict)
#
#
#
# HttpResponse
#             logger.debug(f"Handler {request.method} {request.path} not found")
#             body = b"not found"
#             content_length = len(body)
#             response_headers = HttpResponseHeaders(
#                 content_length=content_length,
#                 status_value=HTTPStatus.NOT_FOUND.value,
#                 status_phrase=HTTPStatus.NOT_FOUND.phrase,
#                 connection=str(request.headers[b"connection"]),
#             )
