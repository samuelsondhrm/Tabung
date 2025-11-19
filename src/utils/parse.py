from datetime import datetime
from typing import Optional


def parse_datetime(value: str | None) -> Optional[datetime]:
    if value:
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None
    return None
