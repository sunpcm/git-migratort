from datetime import datetime
from pathlib import Path

from loguru import logger


def setup_logging(log_dir: Path) -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}.log"
    logger.remove()
    logger.add(log_path, level="INFO", enqueue=False, backtrace=False, diagnose=False)
    return log_path

