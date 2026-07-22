"""Pydantic-схемы запроса на генерацию документов."""

from __future__ import annotations

import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class Party(BaseModel):
    """Реквизиты стороны договора (продавец или покупатель)."""

    name: str = Field(min_length=1, description="Наименование организации/ИП")
    inn: str = Field(default="", description="ИНН")
    kpp: str = Field(default="", description="КПП")
    ogrn: str = Field(default="", description="ОГРН/ОГРНИП")
    address: str = Field(default="", description="Юридический адрес")
    bank_name: str = Field(default="", description="Банк")
    bank_bik: str = Field(default="", description="БИК банка")
    bank_account: str = Field(default="", description="Расчётный счёт")
    corr_account: str = Field(default="", description="Корреспондентский счёт")
    signatory: str = Field(default="", description="Подписант (ФИО)")
    signatory_title: str = Field(default="Директор", description="Должность подписанта")
    phone: str = Field(default="", description="Телефон")
    email: str = Field(default="", description="E-mail")


class LineItem(BaseModel):
    """Позиция в счёте/акте."""

    name: str = Field(min_length=1, description="Наименование товара/услуги")
    quantity: Decimal = Field(gt=0, description="Количество")
    unit: str = Field(default="шт.", description="Единица измерения")
    price: Decimal = Field(ge=0, description="Цена за единицу без НДС")


class Deal(BaseModel):
    """Данные сделки."""

    number: str = Field(default="", description="Номер документа (если пусто — подставится)")
    date: datetime.date | None = Field(default=None, description="Дата (если пусто — сегодня)")
    subject: str = Field(default="", description="Предмет договора / назначение платежа")
    items: list[LineItem] = Field(min_length=1, description="Позиции")
    vat_rate: float | None = Field(default=None, description="Ставка НДС, % (переопределяет умолчание)")
    payment_days: int = Field(default=5, description="Срок оплаты счёта, банковских дней")


class GenerateRequest(BaseModel):
    """Запрос на генерацию пакета документов по одному набору данных."""

    documents: list[str] = Field(min_length=1, description="Какие документы сгенерировать (id шаблонов)")
    buyer: Party
    seller: Party | None = Field(default=None, description="Если пусто — берутся реквизиты по умолчанию")
    deal: Deal


class DocumentInfo(BaseModel):
    """Один готовый документ в ответе."""

    doc_type: str
    title: str
    filename: str
    size: int
    download_url: str


class GenerateResponse(BaseModel):
    package_id: str
    documents: list[DocumentInfo]
    zip_url: str
    total: Decimal
    total_in_words: str


class TemplateInfo(BaseModel):
    """Описание доступного шаблона (для фронтенда)."""

    id: str
    title: str
    description: str
