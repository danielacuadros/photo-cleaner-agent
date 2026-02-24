"""Application logging utilities."""

import logging
from pathlib import Path


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(level: str = "INFO") -> None:
    """Configure global logging format and level."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(level=numeric_level, format=LOG_FORMAT)


def create_run_logger(run_id: str, log_file: Path, level: str = "INFO") -> logging.Logger:
    """Create a logger for a specific scan run."""
    logger_name = f"scan.run.{run_id}"
    logger = logging.getLogger(logger_name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = True

    log_file.parent.mkdir(parents=True, exist_ok=True)

    if not any(isinstance(handler, logging.FileHandler) for handler in logger.handlers):
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(file_handler)

    return logger


def close_logger_handlers(logger: logging.Logger) -> None:
    """Close and remove logger handlers to avoid resource leaks."""
    handlers = list(logger.handlers)
    for handler in handlers:
        handler.close()
        logger.removeHandler(handler)

