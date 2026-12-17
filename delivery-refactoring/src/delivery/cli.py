from __future__ import annotations

from delivery.models import OrderInput, TariffType
from delivery.repository import JsonOrderRepository
from delivery.service import DeliveryError, DeliveryService


def _prompt_create(service: DeliveryService) -> None:
    payload = OrderInput(
        client=input("Введите имя клиента: "),
        city=input("Введите город (Алматы/Астана/Шымкент/Другой): "),
        weight=float(input("Вес посылки (кг): ")),
        distance=float(input("Расстояние (км): ")),
        tariff=TariffType(input("Тариф (standard/express/overnight/fragile/international): ")),
        promo=input("Промокод (если есть): "),
        is_vip=input("VIP клиент? (yes/no): ").strip().lower() == "yes",
    )
    order = service.create_order(payload)
    print(f"Заказ #{order.id} создан! Итого к оплате: {order.total:.2f} тенге")


def _prompt_recalculate(service: DeliveryService) -> None:
    order_id = int(input("Введите ID заказа: "))
    weight = float(input("Новый вес (кг): "))
    distance = float(input("Новое расстояние (км): "))
    order = service.recalculate_order(order_id, weight, distance)
    print(f"Заказ #{order.id} пересчитан: {order.total:.2f} тенге")


def _prompt_list(service: DeliveryService) -> None:
    for order in service.list_orders():
        print(
            f"ID: {order.id} | Клиент: {order.client} | "
            f"Тариф: {order.tariff} | Сумма: {order.total:.2f} | Статус: {order.status}"
        )


def _prompt_cancel(service: DeliveryService) -> None:
    order_id = int(input("Введите ID заказа для отмены: "))
    order = service.cancel_order(order_id)
    print(f"Заказ #{order.id} отменён")


def main() -> None:
    service = DeliveryService(JsonOrderRepository())
    handlers = {
        "1": _prompt_create,
        "2": _prompt_recalculate,
        "3": _prompt_list,
        "4": _prompt_cancel,
    }
    while True:
        print("\n1 - Создать\n2 - Пересчитать\n3 - Список\n4 - Отменить\n5 - Выход")
        choice = input("Выбор: ").strip()
        if choice == "5":
            break
        handler = handlers.get(choice)
        if handler is None:
            print("Неверный выбор")
            continue
        try:
            handler(service)
        except (DeliveryError, ValueError) as exc:
            print(f"Ошибка: {exc}")


if __name__ == "__main__":
    main()