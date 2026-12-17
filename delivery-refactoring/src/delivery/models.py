from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any


class OrderStatus(StrEnum):
    NEW = "NEW"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class TariffType(StrEnum):
    STANDARD = "standard"
    EXPRESS = "express"
    OVERNIGHT = "overnight"
    FRAGILE = "fragile"
    INTERNATIONAL = "international"


@dataclass(slots=True)
class OrderInput:
    client: str
    city: str
    weight: float
    distance: float
    tariff: TariffType
    promo: str = ""
    is_vip: bool = False


@dataclass(slots=True)
class Order:
    id: int
    client: str
    city: str
    weight: float
    distance: float
    tariff: TariffType
    total: float
    promo: str = ""
    is_vip: bool = False
    status: OrderStatus = OrderStatus.NEW
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["tariff"] = str(self.tariff)
        data["status"] = str(self.status)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Order:
        return cls(
            id=int(data["id"]),
            client=str(data["client"]),
            city=str(data["city"]),
            weight=float(data["weight"]),
            distance=float(data["distance"]),
            tariff=TariffType(data["tariff"]),
            total=float(data["total"]),
            promo=str(data.get("promo", "")),
            is_vip=bool(data.get("is_vip", False)),
            status=OrderStatus(data.get("status", OrderStatus.NEW)),
            created_at=str(data.get("created_at", datetime.now().isoformat())),
        )