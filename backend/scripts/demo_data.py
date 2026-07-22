"""Демо-данные для примеров и тестов."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.schemas import Deal, GenerateRequest, LineItem, Party


def demo_request() -> GenerateRequest:
    buyer = Party(
        name='ООО «Ромашка»',
        inn="7809876543",
        kpp="780901001",
        ogrn="1157800000000",
        address="190000, г. Санкт-Петербург, Невский пр-т, д. 20, офис 5",
        signatory="Петрова Мария Сергеевна",
        signatory_title="Директор",
    )
    deal = Deal(
        number="2026-114",
        date=date(2026, 7, 22),
        subject="разработка и настройка корпоративного сайта",
        items=[
            LineItem(name="Дизайн корпоративного сайта", quantity=Decimal("1"), unit="усл.", price=Decimal("85000")),
            LineItem(name="Вёрстка и программирование", quantity=Decimal("1"), unit="усл.", price=Decimal("120000")),
            LineItem(name="Настройка хостинга и запуск", quantity=Decimal("2"), unit="час", price=Decimal("3500")),
        ],
    )
    return GenerateRequest(documents=["contract", "invoice", "act"], buyer=buyer, deal=deal)
