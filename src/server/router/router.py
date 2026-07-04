import inspect
from typing import Any, Callable
from constants.methods import Method
from models.router import BadRequestResult, NotFoundResult, ParametrizedGet


class MethodWrapper:
    def get(self, handler: callable) -> Any:
        def wrapper(*args, **kwargs) -> Any:
            if args or kwargs:
                return ParametrizedGet()
            return handler(*args, **kwargs)

        return wrapper

    # def load_arguments(self, arguments: str) -> dict[str, str] | ArgParseFailedResult:
    #     try:
    #         arguments = json.loads(arguments)
    #         return arguments
    #     except Exception as exc:
    #         print(f"Arg parse failed? {exc}")
    #         return ArgParseFailedResult(f"Invalid arguments {arguments}")

    def validate_arguments(
        self, handler: callable, arguments: dict[str, str]
    ) -> dict[str, str]:
        sig = inspect.signature(handler)
        bound_args = sig.bind(**arguments)
        return bound_args.arguments

    def post(self, handler: callable) -> Any:
        def wrapper(*args, **kwargs) -> Any:
            assert not args
            try:
                arguments = self.validate_arguments(handler=handler, arguments=kwargs)
                result = handler(**arguments)
            except Exception as exc:
                return BadRequestResult(
                    result=f"Calling endpoint lead to exception: {exc}"
                )
            return result

        return wrapper


class Router:
    def __init__(self):
        """
        Holds route mappings from API endpoints to handler functions.
        """
        self.routes = {method: dict() for method in map(str, Method)}  # RouterGrid()
        self.wrapper = MethodWrapper()

    def add_route_handler(self, method: str, path: str, handler: Callable) -> None:
        self.routes[method][path] = handler

    def not_found(self, method: str, path: str):
        def handler(*args, **kwargs):
            return NotFoundResult(result=f"Method {method} not found in path {path}")

        return handler

    def get_wrapper(
        self, method: str, handler: Callable[..., dict[str, str]]
    ) -> Callable:
        wrapper = getattr(self.wrapper, method.lower())  # , self.not_found)
        return wrapper(handler)

    def add_route(self, method: str, path: str) -> Callable[..., Any]:
        """
        Decorator for registering a handler function.

        Args:
            method (str): REST method
            path (str): path of the endpoint
        """

        def decorator(handler: Callable[..., Any]) -> Callable[..., Any]:
            wrapped_handler = self.get_wrapper(method=method, handler=handler)
            self.add_route_handler(method=method, path=path, handler=wrapped_handler)
            return handler

        return decorator

    def add_endpoint(self, method: str, path: str, handler: callable):
        wrapped_handler = self.get_wrapper(method=method, handler=handler)
        self.add_route_handler(method=method, path=path, handler=wrapped_handler)

    def get_handler(self, method: str | bytes, path: str | bytes) -> callable:
        """
        Access the handler function

        Args:
            method (str): REST method of the endpoint
            path (str): path of the endpoint

        Returns:
            callable: handler function
        """
        return self.routes.get(method, dict()).get(path, self.not_found(method, path))

    def dispatch_request(
        self, method: str, path: str, body: dict[str, str]
    ) -> dict[str, str]:
        handler = self.get_handler(method=method, path=path)
        result = handler(**body)
        return result
