"""Тесты генерации: подстановка реально работает, а не заглушки.

Проверяем, что из шаблонов получаются валидные .docx с подставленными данными:
все позиции (строковый цикл), итоги, сумма прописью — и что zip собирается.
"""

from __future__ import annotations

import io
import zipfile
from decimal import Decimal

import pytest
from docx import Document

from app.generation.service import UnknownTemplateError, generate_package
from app.generation.store import store
from scripts.demo_data import demo_request


def _docx_text(content: bytes) -> str:
    """Весь видимый текст документа: параграфы + ячейки таблиц."""
    doc = Document(io.BytesIO(content))
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)


@pytest.fixture
def package():
    pkg, total_in_words, total = generate_package(demo_request())
    return pkg, total_in_words, total


def test_generates_all_requested_documents(package):
    pkg, _, _ = package
    assert len(pkg.files) == 3
    assert {f.doc_type for f in pkg.files} == {"contract", "invoice", "act"}


def test_files_are_valid_docx(package):
    pkg, _, _ = package
    for file in pkg.files:
        # python-docx откроет только корректный .docx — иначе бросит исключение.
        doc = Document(io.BytesIO(file.content))
        assert doc.paragraphs
        assert file.filename.endswith(".docx")
        assert len(file.content) > 5000


def test_no_unrendered_jinja_tags(package):
    pkg, _, _ = package
    for file in pkg.files:
        text = _docx_text(file.content)
        assert "{{" not in text and "{%" not in text, f"осталась разметка в {file.filename}"


def test_all_line_items_present(package):
    """Строковый цикл {%tr%} размножил все позиции, а не одну."""
    pkg, _, _ = package
    for file in pkg.files:
        text = _docx_text(file.content)
        assert "Дизайн корпоративного сайта" in text
        assert "рстка и программирование" in text  # «Вёрстка» без буквы ё в поиске
        assert "Настройка хостинга и запуск" in text


def test_totals_and_amount_in_words(package):
    pkg, total_in_words, total = package
    assert total == Decimal("212000.00")
    assert total_in_words == "Двести двенадцать тысяч рублей 00 копеек"
    for file in pkg.files:
        text = _docx_text(file.content)
        assert "212 000" in text
        assert "Двести двенадцать тысяч рублей" in text


def test_requisites_substituted(package):
    pkg, _, _ = package
    for file in pkg.files:
        text = _docx_text(file.content)
        assert "Ромашка" in text  # покупатель из запроса
        assert "Пример" in text   # продавец по умолчанию


def test_zip_contains_all_files(package):
    pkg, _, _ = package
    archive = zipfile.ZipFile(io.BytesIO(pkg.as_zip()))
    names = archive.namelist()
    assert len(names) == 3
    assert set(names) == {f.filename for f in pkg.files}
    for file in pkg.files:
        assert archive.read(file.filename) == file.content


def test_package_retrievable_from_store(package):
    pkg, _, _ = package
    fetched = store.get(pkg.package_id)
    assert fetched is not None
    assert fetched.package_id == pkg.package_id
    assert store.get("несуществующий") is None


def test_unknown_template_raises():
    request = demo_request()
    request.documents = ["contract", "выдуманный"]
    with pytest.raises(UnknownTemplateError) as exc:
        generate_package(request)
    assert exc.value.template_id == "выдуманный"
