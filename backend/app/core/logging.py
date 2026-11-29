
import logging
import sys


def setup_logging(log_level: str = "INFO"):

    logging.basicConfig(
        level=log_level.upper(),
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        handlers=[
            logging.StreamHandler(sys.stdout)
        ],
        force=True,
    )

logger = logging.getLogger(__name__)
