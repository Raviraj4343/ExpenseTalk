import logging


def setup_logging():
    """Set how log lines look. Call it once, when the program starts."""
    logging.basicConfig(
        level=logging.INFO,  # show INFO, WARNING and ERROR; hide DEBUG
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)  # Groq's HTTP library logs every request


if __name__ == "__main__":  # only runs with: python -m backend.core.logger
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.debug("You won't see this: DEBUG is below INFO")
    logger.info("Normal event")
    logger.warning("Something looks wrong")
