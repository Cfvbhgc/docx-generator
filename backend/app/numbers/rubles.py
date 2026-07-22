"""Число → сумма прописью на русском языке.

Ключевая «фишка» для документов: превратить 120000.50 в
«Сто двадцать тысяч рублей 50 копеек» с правильными склонениями.

Русский язык требует согласовывать слова с числом по трём формам
(1 рубль / 2 рубля / 5 рублей) и учитывать женский род для тысяч
(«одна тысяча», «две тысячи», а не «один тысяча»). Всё это здесь
реализовано вручную, без внешних зависимостей — чтобы поведение было
предсказуемым и его можно было объяснить заказчику.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

# Единицы в мужском роде (для сотен/десятков и старших разрядов).
_UNITS_MALE = (
    "", "один", "два", "три", "четыре",
    "пять", "шесть", "семь", "восемь", "девять",
)
# Единицы в женском роде — нужны для тысяч: «одна тысяча», «две тысячи».
_UNITS_FEMALE = (
    "", "одна", "две", "три", "четыре",
    "пять", "шесть", "семь", "восемь", "девять",
)
_TEENS = (
    "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать",
    "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать",
)
_TENS = (
    "", "", "двадцать", "тридцать", "сорок", "пятьдесят",
    "шестьдесят", "семьдесят", "восемьдесят", "девяносто",
)
_HUNDREDS = (
    "", "сто", "двести", "триста", "четыреста",
    "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот",
)

# Названия разрядов: три формы склонения + грамматический род.
# (форма для 1, форма для 2-4, форма для 5-20, женский_род?)
_SCALES = (
    (("", "", ""), False),                              # разряд единиц
    (("тысяча", "тысячи", "тысяч"), True),              # тысячи — женский род
    (("миллион", "миллиона", "миллионов"), False),
    (("миллиард", "миллиарда", "миллиардов"), False),
    (("триллион", "триллиона", "триллионов"), False),
)

_RUBLE_FORMS = ("рубль", "рубля", "рублей")
_KOPEK_FORMS = ("копейка", "копейки", "копеек")


def plural_form(number: int, forms: tuple[str, str, str]) -> str:
    """Выбрать форму слова под число.

    forms = (для 1, для 2-4, для 5-20). Например
    (рубль, рубля, рублей) → 1 рубль, 3 рубля, 5 рублей, 21 рубль.
    """
    n = abs(number) % 100
    if 11 <= n <= 19:
        return forms[2]
    match n % 10:
        case 1:
            return forms[0]
        case 2 | 3 | 4:
            return forms[1]
        case _:
            return forms[2]


def _triplet_to_words(value: int, feminine: bool) -> list[str]:
    """Перевести число 0..999 в список слов."""
    words: list[str] = []
    hundreds, rest = divmod(value, 100)
    if hundreds:
        words.append(_HUNDREDS[hundreds])
    if 10 <= rest <= 19:
        words.append(_TEENS[rest - 10])
    else:
        tens, units = divmod(rest, 10)
        if tens:
            words.append(_TENS[tens])
        if units:
            words.append((_UNITS_FEMALE if feminine else _UNITS_MALE)[units])
    return words


def int_to_words(number: int) -> str:
    """Целое число прописью: 1234 → «одна тысяча двести тридцать четыре»."""
    if number == 0:
        return "ноль"

    negative = number < 0
    number = abs(number)

    # Разбиваем число на тройки разрядов справа налево.
    triplets: list[int] = []
    while number > 0:
        number, triplet = divmod(number, 1000)
        triplets.append(triplet)

    words: list[str] = []
    for index in range(len(triplets) - 1, -1, -1):
        triplet = triplets[index]
        if triplet == 0:
            continue
        forms, feminine = _SCALES[index]
        words.extend(_triplet_to_words(triplet, feminine))
        scale_word = plural_form(triplet, forms) if index else ""
        if scale_word:
            words.append(scale_word)

    result = " ".join(words)
    return f"минус {result}" if negative else result


def rubles_to_words(amount: Decimal | int | float | str, *, capitalize: bool = True) -> str:
    """Денежная сумма прописью в формате бухгалтерских документов.

    120000.50 → «Сто двадцать тысяч рублей 50 копеек».

    Рубли пишутся прописью со склонением, копейки — цифрами (так принято
    в договорах и счетах: снижает риск разночтений). Копейки округляются
    до двух знаков.
    """
    amount = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    rubles = int(amount)
    kopeks = int((amount - rubles) * 100)

    ruble_word = plural_form(rubles, _RUBLE_FORMS)
    kopek_word = plural_form(kopeks, _KOPEK_FORMS)

    text = f"{int_to_words(rubles)} {ruble_word} {kopeks:02d} {kopek_word}"
    if capitalize:
        text = text[0].upper() + text[1:]
    return text
