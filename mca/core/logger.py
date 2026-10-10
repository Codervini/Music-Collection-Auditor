import logging
from datetime import date, datetime
from pathlib import Path

from colorlog import ColoredFormatter

log_file = Path("data", "log", f"{date.today()} {datetime.now().strftime("%H:%M:%S")}.log")
log_file.parent.mkdir(parents=True, exist_ok=True)

formatter = logging.Formatter(fmt="%(asctime)s %(levelname)s:%(message)s",datefmt="%d/%m/%Y %I:%M:%S %p")

# File
file_handler = logging.FileHandler(log_file,encoding="utf-8")
file_handler.setFormatter(formatter)

# Console
console_handler = logging.StreamHandler()
# console_handler.setFormatter(formatter)
console_handler.setFormatter(ColoredFormatter(
    "%(asctime)s %(log_color)s%(levelname)s:%(reset)s %(message)s",
    datefmt="%m/%d/%Y %I:%M:%S %p",
    log_colors={
        "DEBUG": "cyan",
        "INFO": "green",
        "WARNING": "yellow",
        "ERROR": "red",
        "CRITICAL": "bold_red",
    },
))

# Root logger
logging.basicConfig(level=logging.INFO,handlers=[file_handler, console_handler,])


def set_logger(name):
    return logging.getLogger(name)
