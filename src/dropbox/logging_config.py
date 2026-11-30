import logging

from dropbox.config import settings


def setup_logging() ->None:
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(filename)s | "
            "%(funcName)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )