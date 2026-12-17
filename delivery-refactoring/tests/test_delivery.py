from __future__ import annotations

from pathlib import Path

import pytest

from delivery.models import OrderInput, OrderStatus, TariffType
from delivery.repository import JsonOrderRepository
from delivery.service import (
    DeliveryError,
    DeliveryService,
    OrderNotFoundError,
    calculate_total,
)


def test_standard_almaty_discount() -> None:
    total = calculate_total(weight=5.0, distance=10.0, city="Алматы", tariff=TariffType.STANDARD)
    # (500 + 600 + 50) * 0.9 = 1035.0
    assert total == 1035.0


def test_express_heavy_weight_surcharge() -> None:
    total = calculate_total(weight=25.0, distance=100.0, city="Астана", tariff=TariffType.EXPRESS)
    # 1200 + 6250 + 1200 + 1500 = 10150.0
    assert total == 10150.0


def test_fragile_tariff_with_weight_multiplier() -> None:
    total = calculate_total(weight=20.0, distance=50.0, city="Шымкент", tariff=TariffType.FRAGILE)
    # (1500 + 6000 + 750 + 1000) * 1.25 = 11562.5
    assert total == 11562.5


def test_international_long_distance_surcharge() -> None:
    total = calculate_total(
        weight=10.0, distance=4000.0, city="Берлин", tariff=TariffType.INTERNATIONAL
    )
    # 5000 + 8500 + 140000 + 4000 = 157500.0
    assert total == 157500.0


def test_promo_welcome_and_vip_min_floor() -> None:
    total = calculate_total(
        weight=0.5,
        distance=0.0,
        city="Алматы",
        tariff=TariffType.STANDARD,
        promo="WELCOME",
        is_vip=True,
    )
    assert total == 300.0


@pytest.mark.parametrize("bad_weight", [0.0, -5.0, 1000.1])
def test_invalid_weight_raises_error(bad_weight: float) -> None:
    with pytest.raises(DeliveryError):
        calculate_total(weight=bad_weight, distance=10.0, city="Алматы", tariff=TariffType.STANDARD)


def test_create_and_list_orders(tmp_path: Path) -> None:
    repo = JsonOrderRepository(tmp_path / "orders.json")
    service = DeliveryService(repo)
    order = service.create_order(
        OrderInput(
            client="Ероха",
            city="Алматы",
            weight=2.0,
            distance=5.0,
            tariff=TariffType.STANDARD,
            promo="SALE10",
        )
    )
    assert order.id == 1
    assert len(service.list_orders()) == 1


def test_recalculate_existing_order(tmp_path: Path) -> None:
    repo = JsonOrderRepository(tmp_path / "orders.json")
    service = DeliveryService(repo)
    order = service.create_order(
        OrderInput(
            client="Тест",
            city="Астана",
            weight=2.0,
            distance=10.0,
            tariff=TariffType.OVERNIGHT,
        )
    )
    updated = service.recalculate_order(order.id, weight=12.0, distance=10.0)
    assert updated.weight == 12.0
    assert updated.total > order.total


def test_cancel_delivered_order_forbidden(tmp_path: Path) -> None:
    repo = JsonOrderRepository(tmp_path / "orders.json")
    service = DeliveryService(repo)
    order = service.create_order(
        OrderInput(
            client="Клиент",
            city="Алматы",
            weight=1.0,
            distance=1.0,
            tariff=TariffType.STANDARD,
        )
    )
    orders = repo.load_all()
    orders[0].status = OrderStatus.DELIVERED
    repo.save_all(orders)

    with pytest.raises(DeliveryError):
        service.cancel_order(order.id)


def test_cancel_nonexistent_order_raises_not_found(tmp_path: Path) -> None:
    service = DeliveryService(JsonOrderRepository(tmp_path / "orders.json"))
    with pytest.raises(OrderNotFoundError):
        service.cancel_order(999)