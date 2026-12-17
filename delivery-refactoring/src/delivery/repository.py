from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol

from delivery.constants import DEFAULT_DB_PATH
from delivery.models import Order


class OrderRepository(Protocol):
    def load_all(self) -> list[Order]: ...
    def save_all(self, orders: list[Order]) -> None: ...


class JsonOrderRepository:
    def __init__(self, file_path: Path | str = DEFAULT_DB_PATH) -> None:
        self._path = Path(file_path)

    def load_all(self) -> list[Order]:
        if not self._path.exists():
            return []
        try:
            with self._path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except (OSError, json.JSONDecodeError):
            return []
        return [Order.from_dict(item) for item in raw_data]

    def save_all(self, orders: list[Order]) -> None:
        with self._path.open("w", encoding="utf-8") as file:
            json.dump([order.to_dict() for order in orders], file, ensure_ascii=False, indent=2)