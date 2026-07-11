"""
Logging configuration.

Sets up Python's built-in logging module to write to both a file
(logs/trading.log) and the console. Logs API requests, API responses,
validation errors, and exceptions.
"""

import logging
import os

# Path to the log file relative to the project root
_project_root = os.path.dirname(os.path.dirname(__file__))
LOG_FILE = os.path.join(_project_root, "logs", "trading.log")

# Log format with timestamp, level, and message
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging():
    """
    Configure logging to write to logs/trading.log and the console.

    Ensures the logs/ directory exists. Safe to call multiple times —
    duplicate handlers are prevented by checking the logger's existing
    handlers.
    """
    # Create the logs directory if it does not exist
    log_dir = os.path.dirname(LOG_FILE)
    os.makedirs(log_dir, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Avoid adding duplicate handlers on repeated calls
    if root_logger.handlers:
        return

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # File handler — captures everything (DEBUG and above)
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Console handler — shows INFO and above for user feedback
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
