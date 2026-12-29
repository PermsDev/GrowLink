# Logger for Terminal output

import logging
import colorlog


# Custom logging levels
FAILED = 35

logging.addLevelName(FAILED, "FAILED")


def failed(self, message, *args, **kwargs):
    if self.isEnabledFor(FAILED):
        self._log(FAILED, message, args, **kwargs)


logging.Logger.failed = failed


def setup_logger():
    handler = colorlog.StreamHandler()

    handler.setFormatter(
        colorlog.ColoredFormatter(
            "%(asctime)s | %(log_color)s%(levelname)-8s%(reset)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            log_colors={
                "DEBUG": "cyan",
                "INFO": "blue",
                "SUCCESS": "green",
                "WARNING": "yellow",
                "FAILED": "fg_208",
                "ERROR": "red",
                "CRITICAL": "bold_red",
            }
        )
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)


setup_logger()