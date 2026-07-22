"""Русское форматирование чисел и дат для документов."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

_MONTHS_GENITIVE = (
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
)


def money(value: Decimal | int | float) -> str:
    """1234567.5 → «1 234 567,50» (пробел-разделитель тысяч, запятая)."""
    value = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    integer, _, fraction = f"{value:.2f}".partition(".")
    sign = ""
    if integer.startswith("-"):
        sign, integer = "-", integer[1:]
    groups = []
    while len(integer) > 3:
        groups.insert(0, integer[-3:])
        integer = integer[:-3]
    groups.insert(0, integer)
    return f"{sign}{' '.join(groups)},{fraction}"


def quantity(value: Decimal | int | float) -> str:
    """Количество без лишних нулей: 2 → «2», 1.5 → «1,5»."""
    value = Decimal(str(value)).normalize()
    text = format(value, "f")
    return text.replace(".", ",")


def date_full(value: date) -> str:
    """22 июля 2026 → «22 июля 2026 г.»"""
    return f"{value.day} {_MONTHS_GENITIVE[value.month - 1]} {value.year} г."


def date_short(value: date) -> str:
    """22 июля 2026 → «22.07.2026»"""
    return value.strftime("%d.%m.%Y")
