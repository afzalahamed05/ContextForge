import json
import logging
import sys
from typing import Any


class JsonFormatter(logging.Formatter):
    """Simple JSON log formatter suitable for API logs."""

    def format(self, record: logging.LogRecord) -> str:  # type: ignore[override]
        payload: dict[str, Any] = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)

        # Include any custom attributes (e.g. request_id)
        for key, value in record.__dict__.items():
            if key not in logging.LogRecord.__dict__:
                payload[key] = value

        return json.dumps(payload, ensure_ascii=False)


def configure_logging(*, json_logs: bool = True, level: int = logging.INFO) -> None:
    """
    Configure root logging handlers once.

    Safe to call multiple times – if handlers are already attached it will no-op.
    """

    root = logging.getLogger()
    if root.handlers:
        # Already configured (e.g. by test runner or application)
        return

    root.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    if json_logs:
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s [%(name)s] [%(request_id)s] %(message)s"
            )
        )

    root.addHandler(handler)

