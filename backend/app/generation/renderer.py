"""Рендер .docx-шаблона с подстановкой контекста через docxtpl.

docxtpl обрабатывает шаблон как Jinja2 прямо внутри .docx, не пересобирая
документ, — поэтому всё форматирование шаблона (шрифты, таблицы, отступы,
колонтитулы) сохраняется 1:1, меняется только текст в плейсхолдерах.
"""

from __future__ import annotations

import io

from docxtpl import DocxTemplate

from app.config import settings
from app.templates_registry import TemplateSpec, get_template


class TemplateNotFoundError(Exception):
    """Шаблон не зарегистрирован или файл отсутствует."""


def render_document(template_id: str, context: dict) -> bytes:
    """Отрендерить один документ и вернуть его как байты .docx."""
    spec = get_template(template_id)
    if spec is None:
        raise TemplateNotFoundError(f"Неизвестный шаблон: {template_id}")

    path = settings.templates_dir / spec.filename
    if not path.exists():
        raise TemplateNotFoundError(f"Файл шаблона не найден: {path}")

    doc = DocxTemplate(str(path))
    # docxtpl ждёт «чистый» Jinja-контекст — служебные ключи не мешают.
    doc.render(context)

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def output_filename(spec: TemplateSpec, context: dict) -> str:
    """Имя готового файла по шаблону из реестра."""
    return spec.output_name.format(
        number=context["number"],
        date=context["date_short"],
    )
