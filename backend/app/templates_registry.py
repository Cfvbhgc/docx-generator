"""Реестр доступных шаблонов и реквизиты продавца по умолчанию.

Чтобы добавить свой документ, положите .docx с плейсхолдерами в
app/templates/ и допишите сюда одну запись TemplateSpec.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.schemas import Party


@dataclass(frozen=True)
class TemplateSpec:
    id: str          # идентификатор в API и имя файла без .docx
    title: str       # человекочитаемое название
    description: str  # короткое пояснение для интерфейса
    filename: str    # имя файла шаблона в app/templates/
    output_name: str  # шаблон имени готового файла (Jinja по контексту)


# Порядок здесь = порядок в интерфейсе.
TEMPLATES: tuple[TemplateSpec, ...] = (
    TemplateSpec(
        id="contract",
        title="Договор",
        description="Договор оказания услуг / поставки с реквизитами сторон.",
        filename="contract.docx",
        output_name="Договор №{number} от {date}.docx",
    ),
    TemplateSpec(
        id="invoice",
        title="Счёт на оплату",
        description="Счёт с таблицей позиций, НДС и суммой прописью.",
        filename="invoice.docx",
        output_name="Счёт №{number} от {date}.docx",
    ),
    TemplateSpec(
        id="act",
        title="Акт выполненных работ",
        description="Акт сдачи-приёмки по позициям договора.",
        filename="act.docx",
        output_name="Акт №{number} от {date}.docx",
    ),
)

_BY_ID = {spec.id: spec for spec in TEMPLATES}


def get_template(template_id: str) -> TemplateSpec | None:
    return _BY_ID.get(template_id)


# Реквизиты нашей компании — «автоподстановка реквизитов».
# В реальном проекте это профиль организации из БД/настроек. Здесь —
# демо-значения, чтобы форма работала из коробки без ввода.
DEFAULT_SELLER = Party(
    name='ООО «Пример»',
    inn="7701234567",
    kpp="770101001",
    ogrn="1157746000000",
    address="101000, г. Москва, ул. Мясницкая, д. 1, офис 10",
    bank_name='ПАО «Сбербанк»',
    bank_bik="044525225",
    bank_account="40702810400000012345",
    corr_account="30101810400000000225",
    signatory="Иванов Иван Иванович",
    signatory_title="Генеральный директор",
    phone="+7 (495) 123-45-67",
    email="info@primer.ru",
)
