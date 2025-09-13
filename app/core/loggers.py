import logging
from datetime import datetime
from app.core.config import settings
from pytz import timezone

(settings.ROOT_PATH / "logs").mkdir(exist_ok=True)


# Class for formatter
class MoscowTimeFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        # formating datetime for moscow time
        record_time = datetime.fromtimestamp(
            record.created, tz=timezone("Europe/Moscow")
        )
        if datefmt:
            return record_time.strftime(datefmt)
        return record_time.isoformat()


LOGGER_LEVEL = logging.INFO if settings.DEBUG else logging.WARNING


def create_loger(name: str) -> logging.Logger:
    filepath = settings.ROOT_PATH / "logs" / f"{name}.log"
    concrete_logger = logging.getLogger(name)
    concrete_logger.setLevel(LOGGER_LEVEL)
    concrete_file_handler = logging.FileHandler(filepath, encoding="utf-8")
    concrete_file_handler.setFormatter(
        MoscowTimeFormatter(fmt="%(asctime)s - [%(levelname)s] %(message)s")
    )
    concrete_logger.addHandler(concrete_file_handler)
    return concrete_logger


api_logger = create_loger("api")
jwt_logger = create_loger("jwt")
