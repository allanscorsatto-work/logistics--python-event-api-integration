import logging
import os
from logging.handlers import RotatingFileHandler


def configurar_logger():

    if not os.path.exists("logs"):
        os.makedirs("logs")

    logger = logging.getLogger("simulefrete")
    logger.setLevel(logging.INFO)

    handler = RotatingFileHandler(
        "logs/simulefrete.log",
        maxBytes=5 * 1024 * 1024,  # limita o arquivo de log para 5MB, ele será rotacionado quando atingir esse tamanho
        backupCount=5,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    handler.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(handler)

    return logger