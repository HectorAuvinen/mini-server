import logging


def get_logger(name: str | None = None) -> logging.Logger:
    return logging.getLogger(name if name else __name__)


def set_logger_level(logger: logging.Logger, level: int = logging.INFO) -> None:
    logger.setLevel(level)


def add_stream_handler(
    logger: logging.Logger, level: int = logging.INFO, fmt: str | None = None
) -> logging.StreamHandler:
    handler = logging.StreamHandler()
    handler.setLevel(level)
    set_formatter(handler, fmt)
    logger.addHandler(handler)
    return handler


def add_file_handler(
    logger: logging.Logger,
    filename: str,
    level: int = logging.INFO,
    fmt: str | None = None,
    mode: str = "a",
) -> logging.FileHandler:
    handler = logging.FileHandler(filename, mode=mode)
    handler.setLevel(level)
    set_formatter(handler, fmt)
    logger.addHandler(handler)
    return handler


def set_formatter(
    handler: logging.Handler, fmt: str | None = None, datefmt: str | None = None
) -> None:
    if fmt is None:
        fmt = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    formatter = logging.Formatter(fmt, datefmt)
    handler.setFormatter(formatter)


def remove_all_handlers(logger: logging.Logger) -> None:
    for handler in logger.handlers:  # [:]:
        logger.removeHandler(handler)
        handler.close()


def setup_basic_logger(
    name: str | None = None, level: int = logging.INFO, to_file: str | None = None
) -> logging.Logger:
    logger = get_logger(name)
    remove_all_handlers(logger)
    set_logger_level(logger, level)
    add_stream_handler(logger, level)
    if to_file:
        add_file_handler(logger, to_file, level)
    return logger


# def disable_propagation(logger: logging.Logger) -> None:
#     logger.propagate = False


# def replace_handlers(logger: logging.Logger, handlers: list[logging.Handler]) -> None:
#     remove_all_handlers(logger)
#     for handler in handlers:
#         logger.addHandler(handler)


# # Optional: requires colorlog package
# def set_log_colors(handler: logging.Handler) -> None:
#     try:
#         import colorlog
#
#         fmt = "%(log_color)s%(asctime)s %(levelname)s [%(name)s] %(message)s"
#         formatter = colorlog.ColoredFormatter(fmt)
#         handler.setFormatter(formatter)
#     except ImportError:
#         pass
