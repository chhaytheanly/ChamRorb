import logging
import sys 
from utils.color import color

def setup_logger(name="PyFarm"):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(f'{color.OKBLUE}%(asctime)s - %(name)s - %(levelname)s - %(message)s{color.ENDC}'))
        logger.addHandler(handler)
    return logger