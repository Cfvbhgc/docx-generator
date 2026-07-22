from decimal import Decimal

import pytest

from app.numbers.rubles import int_to_words, plural_form, rubles_to_words

_RUBLE_FORMS = ("рубль", "рубля", "рублей")


@pytest.mark.parametrize(
    "number, expected",
    [
        (0, "ноль"),
        (1, "один"),
        (5, "пять"),
        (11, "одиннадцать"),
        (21, "двадцать один"),
        (100, "сто"),
        (123, "сто двадцать три"),
        (1000, "одна тысяча"),
        (2000, "две тысячи"),
        (5000, "пять тысяч"),
        (1234, "одна тысяча двести тридцать четыре"),
        (21000, "двадцать одна тысяча"),
        (1_000_000, "один миллион"),
        (2_000_000, "два миллиона"),
        (1_234_567, "один миллион двести тридцать четыре тысячи пятьсот шестьдесят семь"),
    ],
)
def test_int_to_words(number, expected):
    assert int_to_words(number) == expected


def test_thousands_use_feminine_gender():
    # «одна тысяча» и «две тысячи», а не «один/два тысяча».
    assert int_to_words(1000).startswith("одна")
    assert int_to_words(2000).startswith("две")


@pytest.mark.parametrize(
    "number, expected",
    [
        (1, "рубль"),
        (2, "рубля"),
        (4, "рубля"),
        (5, "рублей"),
        (11, "рублей"),
        (14, "рублей"),
        (21, "рубль"),
        (22, "рубля"),
        (25, "рублей"),
        (111, "рублей"),
        (101, "рубль"),
    ],
)
def test_plural_form_rubles(number, expected):
    assert plural_form(number, _RUBLE_FORMS) == expected


@pytest.mark.parametrize(
    "amount, expected",
    [
        (Decimal("0.00"), "Ноль рублей 00 копеек"),
        (Decimal("1.00"), "Один рубль 00 копеек"),
        (Decimal("2.05"), "Два рубля 05 копеек"),
        (Decimal("120000.50"), "Сто двадцать тысяч рублей 50 копеек"),
        (Decimal("123.45"), "Сто двадцать три рубля 45 копеек"),
        (Decimal("21.00"), "Двадцать один рубль 00 копеек"),
    ],
)
def test_rubles_to_words(amount, expected):
    assert rubles_to_words(amount) == expected


def test_rubles_rounds_half_up():
    # 10.005 → 10.01 (округление до копейки).
    assert rubles_to_words(Decimal("10.005")) == "Десять рублей 01 копейка"


def test_rubles_accepts_plain_types():
    assert rubles_to_words(100) == "Сто рублей 00 копеек"
    assert rubles_to_words("50.50") == "Пятьдесят рублей 50 копеек"
