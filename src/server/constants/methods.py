from enum import StrEnum, auto


class Method(StrEnum):
    # get resource
    GET = "GET"  # auto()
    # submit data for process / create resource
    POST = "POST"  # auto()
    # update resource (fully)
    PUT = "PUT"  # auto()
    # update resource (partially)
    PATCH = "PATCH"  # auto()
    # remove resource
    DELETE = "DELETE"  # auto()
    # get with just headers, no body (check metadata, if exists)
    HEAD = "HEAD"  # auto()
    # ask server what is allowed (supported methods, CORS preflight)
    OPTIONS = "OPTIONS"  # auto()
    # echo request back (debugging)
    TRACE = "TRACE"  # auto()
    # Establish tunnel to server (HTTPS via proxy).
    CONNECT = "CONNECT"  # auto()
