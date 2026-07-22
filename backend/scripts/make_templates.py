"""Сборка примеров шаблонов .docx с плейсхолдерами docxtpl.

Запуск: python -m scripts.make_templates

Скрипт создаёт три отформатированных документа (договор, счёт, акт) в
app/templates/. Плейсхолдеры — это Jinja-теги внутри обычного .docx:
{{ number }}, {{ seller.name }}, а строки таблицы повторяются тегом
{%tr for item in items %}. Word/LibreOffice видят такой файл как
нормальный документ, а docxtpl подставляет в него данные, не трогая
форматирование.

Держим шаблоны в репозитории и как готовые .docx (чтобы работало сразу),
и как код, который их собрал (чтобы было видно, откуда они взялись, и
легко поправить оформление).
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "app" / "templates"

INK = RGBColor(0x1A, 0x1A, 0x24)
MUTED = RGBColor(0x55, 0x55, 0x62)


# --- Низкоуровневые помощники оформления -----------------------------------


def _new_document(base_font: str = "Times New Roman", size: int = 12) -> Document:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = base_font
    normal.font.size = Pt(size)
    normal.font.color.rgb = INK
    # Кириллица в Word берёт шрифт из отдельного слота (cs/eastAsia).
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), base_font)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    section = doc.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(1.5)
    return doc


def _run(paragraph, text: str, *, bold=False, size=None, italic=False, color=None):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    run.font.color.rgb = color or INK
    return run


def _para(doc, text="", *, align=None, bold=False, size=None, space_before=None,
          space_after=None, italic=False, color=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if text:
        _run(p, text, bold=bold, size=size, italic=italic, color=color)
    return p


def _heading(doc, text):
    return _para(doc, text, bold=True, size=13, space_before=10, space_after=4)


def _set_table_borders(table, color="99A0AE", size=4):
    """Тонкие серые рамки по всем ячейкам таблицы."""
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def _shade_cell(cell, fill="EFEBE1"):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def _cell(cell, text, *, bold=False, align=None, size=None, color=None, valign=True):
    # Пишем в исходный пустой параграф ячейки, не создавая лишний пустой run:
    # он разрывает распознавание строкового цикла {%tr%} у docxtpl.
    p = cell.paragraphs[0]
    for run in list(p.runs):
        run._element.getparent().remove(run._element)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    _run(p, text, bold=bold, size=size or 11, color=color)
    if valign:
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def _items_table(doc):
    """Таблица позиций с повторяемой строкой (docxtpl {%tr%}).

    docxtpl заменяет ВСЮ строку таблицы, содержащую тег {%tr ... %}, на голый
    jinja-тег. Поэтому открывающий {%tr for%} и закрывающий {%tr endfor%} вынесены
    в отдельные строки-обёртки: они «схлопываются» в теги цикла, а зажатая между
    ними строка с данными размножается по числу позиций.
    """
    table = doc.add_table(rows=4, cols=6)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _set_table_borders(table)

    widths = (Cm(1.0), Cm(8.2), Cm(2.0), Cm(1.8), Cm(2.6), Cm(2.8))
    headers = ("№", "Наименование", "Кол-во", "Ед.", "Цена", "Сумма")
    header = table.rows[0]
    for cell, text, width in zip(header.cells, headers, widths):
        _cell(cell, text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        _shade_cell(cell)
        cell.width = width

    # Строка-обёртка: превратится в {% for item in items %} и исчезнет.
    _cell(table.rows[1].cells[0], "{%tr for item in items %}")

    # Шаблонная строка с данными — именно её docxtpl размножит по позициям.
    cells = table.rows[2].cells
    _cell(cells[0], "{{ item.n }}", align=WD_ALIGN_PARAGRAPH.CENTER)
    _cell(cells[1], "{{ item.name }}")
    _cell(cells[2], "{{ item.qty }}", align=WD_ALIGN_PARAGRAPH.CENTER)
    _cell(cells[3], "{{ item.unit }}", align=WD_ALIGN_PARAGRAPH.CENTER)
    _cell(cells[4], "{{ item.price }}", align=WD_ALIGN_PARAGRAPH.RIGHT)
    _cell(cells[5], "{{ item.amount }}", align=WD_ALIGN_PARAGRAPH.RIGHT)
    for cell, width in zip(cells, widths):
        cell.width = width

    # Строка-обёртка: превратится в {% endfor %} и исчезнет.
    _cell(table.rows[3].cells[0], "{%tr endfor %}")
    return table


def _totals_block(doc):
    _para(doc, "Итого: {{ subtotal }} руб.", align=WD_ALIGN_PARAGRAPH.RIGHT, bold=True,
          space_before=6, space_after=0)
    _para(doc, "{{ vat_label }}: {{ vat_amount }} руб.", align=WD_ALIGN_PARAGRAPH.RIGHT,
          space_after=0, color=MUTED)
    _para(doc, "Всего к оплате: {{ total }} руб.", align=WD_ALIGN_PARAGRAPH.RIGHT, bold=True,
          size=12, space_after=4)
    _para(doc, "Всего наименований {{ items_count }}, на сумму {{ total }} руб.")
    _para(doc, "Сумма прописью: {{ total_in_words }}", bold=True)


def _requisites_lines(doc, role: str, who: str):
    _para(doc, role, bold=True, space_before=6, space_after=0)
    _para(doc, "{{ %s.name }}" % who, space_after=0)
    _para(doc, "ИНН {{ %s.inn }}, КПП {{ %s.kpp }}, ОГРН {{ %s.ogrn }}" % (who, who, who),
          space_after=0, color=MUTED)
    _para(doc, "Адрес: {{ %s.address }}" % who, space_after=0, color=MUTED)
    _para(doc, "Банк: {{ %s.bank_name }}, БИК {{ %s.bank_bik }}" % (who, who),
          space_after=0, color=MUTED)
    _para(doc, "Р/сч {{ %s.bank_account }}, к/сч {{ %s.corr_account }}" % (who, who),
          color=MUTED)


def _signature(doc, role: str, who: str):
    _para(doc, role, bold=True, space_before=10, space_after=0)
    p = _para(doc, "{{ %s.signatory_title }}  ______________  {{ %s.signatory }}" % (who, who),
              space_after=0)
    p.paragraph_format.space_before = Pt(14)
    _para(doc, "М.П.", color=MUTED)


# --- Шаблоны ----------------------------------------------------------------


def build_contract() -> Document:
    doc = _new_document()
    _para(doc, "ДОГОВОР № {{ number }}", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16,
          space_after=0)
    _para(doc, "на оказание услуг", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, color=MUTED,
          space_after=8)

    line = doc.add_paragraph()
    line.paragraph_format.space_after = Pt(10)
    tab = line.paragraph_format
    _run(line, "г. Москва")
    line.add_run("\t\t\t\t\t\t\t")
    _run(line, "{{ date_full }}")

    preamble = doc.add_paragraph()
    _run(preamble, "{{ seller.name }}")
    _run(preamble, ", именуемое в дальнейшем «Исполнитель», в лице "
                   "{{ seller.signatory }}, с одной стороны, и ")
    _run(preamble, "{{ buyer.name }}")
    _run(preamble, ", именуемое в дальнейшем «Заказчик», с другой стороны, "
                   "заключили настоящий договор о нижеследующем.")

    _heading(doc, "1. Предмет договора")
    _para(doc, "1.1. Исполнитель обязуется оказать Заказчику следующие услуги: "
               "{{ subject }}, а Заказчик — принять и оплатить их.")

    _heading(doc, "2. Стоимость и порядок расчётов")
    _para(doc, "2.1. Общая стоимость услуг по договору составляет {{ total }} руб. "
               "({{ total_in_words }}), {{ vat_label }}.")
    _para(doc, "2.2. Оплата производится в течение {{ payment_days }} банковских дней "
               "с момента выставления счёта.")

    _heading(doc, "3. Перечень услуг")
    _items_table(doc)
    _totals_block(doc)

    _heading(doc, "4. Реквизиты сторон")
    _requisites_lines(doc, "Исполнитель:", "seller")
    _requisites_lines(doc, "Заказчик:", "buyer")

    _heading(doc, "5. Подписи сторон")
    _signature(doc, "Исполнитель:", "seller")
    _signature(doc, "Заказчик:", "buyer")
    return doc


def build_invoice() -> Document:
    doc = _new_document(base_font="Arial", size=10)
    _para(doc, "Образец заполнения платёжного поручения", color=MUTED, size=8, space_after=2)

    # Банковская шапка получателя.
    bank = doc.add_table(rows=3, cols=3)
    _set_table_borders(bank)
    _cell(bank.rows[0].cells[0], "Банк получателя")
    _cell(bank.rows[0].cells[1], "{{ seller.bank_name }}")
    _cell(bank.rows[0].cells[2], "БИК {{ seller.bank_bik }}")
    _cell(bank.rows[1].cells[0], "Кор. счёт")
    _cell(bank.rows[1].cells[1], "{{ seller.corr_account }}")
    _cell(bank.rows[1].cells[2], "")
    _cell(bank.rows[2].cells[0], "Получатель: {{ seller.name }}, ИНН {{ seller.inn }}, КПП {{ seller.kpp }}")
    _cell(bank.rows[2].cells[1], "Сч. №")
    _cell(bank.rows[2].cells[2], "{{ seller.bank_account }}")

    _para(doc, "Счёт на оплату № {{ number }} от {{ date_full }}", bold=True, size=15,
          space_before=12, space_after=8)

    _para(doc, "Поставщик: {{ seller.name }}, ИНН {{ seller.inn }}, КПП {{ seller.kpp }}, "
               "{{ seller.address }}", space_after=2)
    _para(doc, "Покупатель: {{ buyer.name }}, ИНН {{ buyer.inn }}, КПП {{ buyer.kpp }}, "
               "{{ buyer.address }}", space_after=8)

    _items_table(doc)
    _totals_block(doc)

    _para(doc, "Оплата данного счёта означает согласие с условиями поставки. "
               "Счёт действителен {{ payment_days }} банковских дней.", color=MUTED,
          italic=True, space_before=8)

    _signature(doc, "Поставщик:", "seller")
    return doc


def build_act() -> Document:
    doc = _new_document()
    _para(doc, "АКТ № {{ number }}", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16,
          space_after=0)
    _para(doc, "сдачи-приёмки оказанных услуг от {{ date_full }}",
          align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, color=MUTED, space_after=10)

    _para(doc, "Исполнитель: {{ seller.name }}, ИНН {{ seller.inn }}", space_after=2)
    _para(doc, "Заказчик: {{ buyer.name }}, ИНН {{ buyer.inn }}", space_after=2)
    _para(doc, "Основание: {{ subject }}", space_after=8)

    _para(doc, "Исполнитель оказал, а Заказчик принял следующие услуги:")
    _items_table(doc)
    _totals_block(doc)

    _para(doc, "Вышеуказанные услуги выполнены полностью и в срок. Заказчик "
               "претензий по объёму, качеству и срокам оказания услуг не имеет.",
          space_before=8)

    _signature(doc, "Исполнитель:", "seller")
    _signature(doc, "Заказчик:", "buyer")
    return doc


BUILDERS = {
    "contract.docx": build_contract,
    "invoice.docx": build_invoice,
    "act.docx": build_act,
}


def main() -> None:
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, builder in BUILDERS.items():
        path = TEMPLATES_DIR / filename
        builder().save(str(path))
        print(f"собрал {path}")


if __name__ == "__main__":
    main()
