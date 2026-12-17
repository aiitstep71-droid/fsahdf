from __future__ import annotations

from delivery.constants import (
    MAX_DISTANCE_KM,
    MAX_WEIGHT_KG,
    MIN_DISTANCE_KM,
    MIN_ORDER_TOTAL,
    MIN_WEIGHT_KG,
    PROMO_SALE10_RATE,
    PROMO_WELCOME_AMOUNT,
    VIP_DISCOUNT_RATE,
)
from delivery.models import Order, OrderInput, OrderStatus, TariffType
from delivery.repository import OrderRepository
from delivery.strategies import PRICING_STRATEGIES, PricingStrategy


class DeliveryError(ValueError):
    """Базовая ошибка бизнес-логики доставки."""


class OrderNotFoundError(DeliveryError):
    """Заказ с указанным ID не найден."""


def validate_dimensions(weight: float, distance: float) -> None:
    if weight <= MIN_WEIGHT_KG or weight > MAX_WEIGHT_KG:
        raise DeliveryError(f"Некорректный вес: {weight} кг (допустимо (0, {MAX_WEIGHT_KG}])")
    if distance < MIN_DISTANCE_KM or distance > MAX_DISTANCE_KM:
        raise DeliveryError(
            f"Некорректное расстояние: {distance} км (допустимо [0, {MAX_DISTANCE_KM}])"
        )


def calculate_discount(base_price: float, promo: str, is_vip: bool) -> float:
    discount = 0.0
    if promo == "SALE10":
        discount = base_price * PROMO_SALE10_RATE
    elif promo == "WELCOME":
        discount = PROMO_WELCOME_AMOUNT
    if is_vip:
        discount += base_price * VIP_DISCOUNT_RATE
    return discount


def calculate_total(
    weight: float,
    distance: float,
    city: str,
    tariff: TariffType,
    promo: str = "",
    is_vip: bool = False,
    strategies: dict[TariffType, PricingStrategy] | None = None,
) -> float:
    validate_dimensions(weight, distance)
    registry = strategies or PRICING_STRATEGIES
    strategy = registry.get(tariff)
    if strategy is None:
        raise DeliveryError(f"Неизвестный тариф: {tariff}")

    base = strategy.calculate_base(weight=weight, distance=distance, city=city)
    discount = calculate_discount(base_price=base, promo=promo, is_vip=is_vip)
    return round(max(base - discount, MIN_ORDER_TOTAL), 2)


class DeliveryService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, payload: OrderInput) -> Order:
        orders = self._repository.load_all()
        total = calculate_total(
            weight=payload.weight,
            distance=payload.distance,
            city=payload.city,
            tariff=payload.tariff,
            promo=payload.promo,
            is_vip=payload.is_vip,
        )
        next_id = max((o.id for o in orders), default=0) + 1
        order = Order(
            id=next_id,
            client=payload.client.strip(),
            city=payload.city.strip(),
            weight=payload.weight,
            distance=payload.distance,
            tariff=payload.tariff,
            promo=payload.promo.strip(),
            is_vip=payload.is_vip,
            total=total,
        )
        orders.append(order)
        self._repository.save_all(orders)
        return order

    def recalculate_order(self, order_id: int, weight: float, distance: float) -> Order:
        orders = self._repository.load_all()
        order = self._find_order(orders, order_id)
        order.total = calculate_total(
            weight=weight,
            distance=distance,
            city=order.city,
            tariff=order.tariff,
            promo=order.promo,
            is_vip=order.is_vip,
        )
        order.weight = weight
        order.distance = distance
        self._repository.save_all(orders)
        return order

    def cancel_order(self, order_id: int) -> Order:
        orders = self._repository.load_all()
        order = self._find_order(orders, order_id)
        if order.status == OrderStatus.DELIVERED:
            raise DeliveryError("Нельзя отменить доставленный заказ")
        order.status = OrderStatus.CANCELLED
        self._repository.save_all(orders)
        return order

    def list_orders(self) -> list[Order]:
        return self._repository.load_all()

    @staticmethod
    def _find_order(orders: list[Order], order_id: int) -> Order:
        for order in orders:
            if order.id == order_id:
                return order
        raise OrderNotFoundError(f"Заказ #{order_id} не найден")