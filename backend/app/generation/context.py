"""Сборка контекста для подстановки в шаблон.

Здесь данные из формы превращаются в готовый набор значений для .docx:
часть полей приходит от пользователя, часть вычисляется автоматически —
суммы по позициям, НДС, итог, сумма прописью, даты в русском формате.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from app.config import settings
from app.generation import format_ru
from app.numbers.rubles import rubles_to_words
from app.schemas import Deal, GenerateRequest, Party
from app.templates_registry import DEFAULT_SELLER

_CENT = Decimal("0.01")


def _round(value: Decimal) -> Decimal:
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)


def _fallback_number(template_id: str, day: date) -> str:
    """Если пользователь не задал номер — собрать осмысленный по дате."""
    prefixes = {"contract": "Д", "invoice": "С", "act": "А"}
    prefix = prefixes.get(template_id, "")
    return f"{prefix}-{day.strftime('%Y%m%d')}"


def build_context(request: GenerateRequest, template_id: str) -> dict:
    """Собрать словарь плейсхолдеров для одного документа пакета."""
    seller: Party = request.seller or DEFAULT_SELLER
    buyer: Party = request.buyer
    deal: Deal = request.deal

    doc_date = deal.date or date.today()
    number = deal.number.strip() or _fallback_number(template_id, doc_date)

    vat_rate = deal.vat_rate if deal.vat_rate is not None else settings.vat_rate

    # Позиции: считаем сумму по каждой строке.
    items = []
    subtotal = Decimal("0")
    for index, item in enumerate(deal.items, start=1):
        amount = _round(item.quantity * item.price)
        subtotal += amount
        items.append(
            {
                "n": index,
                "name": item.name,
                "unit": item.unit,
                "qty": format_ru.quantity(item.quantity),
                "price": format_ru.money(item.price),
                "amount": format_ru.money(amount),
            }
        )

    subtotal = _round(subtotal)
    # НДС «в том числе»: выделяем из суммы, а не накручиваем сверху —
    # так работает большинство счетов в РФ.
    if vat_rate > 0:
        vat_amount = _round(subtotal * Decimal(str(vat_rate)) / (100 + Decimal(str(vat_rate))))
        vat_label = f"В том числе НДС {format_ru.quantity(Decimal(str(vat_rate)))}%"
    else:
        vat_amount = Decimal("0")
        vat_label = "Без НДС"

    total = subtotal  # сумма к оплате (НДС уже внутри)

    return {
        # Шапка документа
        "number": number,
        "date_full": format_ru.date_full(doc_date),
        "date_short": format_ru.date_short(doc_date),
        "subject": deal.subject or "Оказание услуг",
        "payment_days": deal.payment_days,
        # Стороны (в шаблоне: {{ seller.name }}, {{ buyer.inn }} …)
        "seller": seller.model_dump(),
        "buyer": buyer.model_dump(),
        # Позиции и итоги
        "items": items,
        "items_count": len(items),
        "subtotal": format_ru.money(subtotal),
        "vat_amount": format_ru.money(vat_amount),
        "vat_label": vat_label,
        "total": format_ru.money(total),
        "total_in_words": rubles_to_words(total),
        # Сырое числовое значение — пригодится для ответа API
        "_total_decimal": total,
    }
