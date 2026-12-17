from __future__ import annotations

from typing import Protocol

from delivery.constants import CITY_ALMATY
from delivery.models import TariffType


class PricingStrategy(Protocol):
    def calculate_base(self, weight: float, distance: float, city: str) -> float: ...


class StandardPricingStrategy:
    def calculate_base(self, weight: float, distance: float, city: str) -> float:
        base = 500.0 + weight * 120.0 + distance * 5.0
        if weight > 20.0:
            base += 800.0
        if city == CITY_ALMATY:
            base *= 0.9
        return base


class ExpressPricingStrategy:
    def calculate_base(self, weight: float, distance: float, city: str) -> float:
        base = 1200.0 + weight * 250.0 + distance * 12.0
        if weight > 20.0:
            base += 1500.0
        if city == CITY_ALMATY:
            base *= 0.95
        return base


class OvernightPricingStrategy:
    def calculate_base(self, weight: float, distance: float, city: str) -> float:
        base = 2500.0 + weight * 400.0 + distance * 20.0
        if weight > 10.0:
            base += 3000.0
        return base


class FragilePricingStrategy:
    def calculate_base(self, weight: float, distance: float, city: str) -> float:
        base = 1500.0 + weight * 300.0 + distance * 15.0 + 1000.0
        if weight > 15.0:
            base *= 1.25
        return base


class InternationalPricingStrategy:
    def calculate_base(self, weight: float, distance: float, city: str) -> float:
        base = 5000.0 + weight * 850.0 + distance * 35.0
        if distance > 3000.0:
            base += 4000.0
        return base


PRICING_STRATEGIES: dict[TariffType, PricingStrategy] = {
    TariffType.STANDARD: StandardPricingStrategy(),
    TariffType.EXPRESS: ExpressPricingStrategy(),
    TariffType.OVERNIGHT: OvernightPricingStrategy(),
    TariffType.FRAGILE: FragilePricingStrategy(),
    TariffType.INTERNATIONAL: InternationalPricingStrategy(),
}