import logging
import sys

from src.utils.color import color


def setup_logger(name="PyFarm"):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        if sys.stdout.isatty():
            fmt = (
                f"{color.OKBLUE}[%(name)s] - [%(levelname)s] : %(message)s{color.ENDC}"
            )
        else:
            fmt = "[%(name)s] - [%(levelname)s] : %(message)s"
        handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(handler)
    return logger
