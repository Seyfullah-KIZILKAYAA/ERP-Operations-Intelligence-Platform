import io
import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Yapilandirilmis loglama baslat."""
    # Windows'ta UTF-8 encoding icin stream wrapper
    stream = sys.stdout
    if sys.platform == "win32" and hasattr(sys.stdout, "buffer"):
        stream = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(stream)],
    )
    # Gurultulu kutuphaneleri sustur
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
