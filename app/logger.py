import functools
import logging
import time
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"  # outside app/
LOG_DIR.mkdir(exist_ok=True)
log = logging.getLogger("coach")
if not log.handlers:  # Streamlit reruns must not add duplicate handlers
    log.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    log_file = LOG_DIR / f"logs_{datetime.now():%Y%m%d_%H%M%S}.txt"
    for handler in (logging.StreamHandler(), logging.FileHandler(log_file, encoding="utf-8")):
        handler.setFormatter(fmt)
        log.addHandler(handler)


def timed(func):
    """Log how long a function takes, and the full error if it breaks."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        except Exception:
            log.exception("%s failed", func.__name__)
            raise
        finally:
            log.info("%s took %.2fs", func.__name__, time.perf_counter() - start)
    return wrapper