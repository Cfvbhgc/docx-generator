"""Оркестрация генерации пакета документов."""

from __future__ import annotations

from app.generation.context import build_context
from app.generation.renderer import output_filename, render_document
from app.generation.store import GeneratedFile, Package, store
from app.schemas import GenerateRequest
from app.templates_registry import get_template


class UnknownTemplateError(Exception):
    def __init__(self, template_id: str) -> None:
        super().__init__(f"Неизвестный шаблон: {template_id}")
        self.template_id = template_id


def generate_package(request: GenerateRequest) -> tuple[Package, str, object]:
    """Сгенерировать выбранные документы по одному набору данных.

    Возвращает (пакет, сумма прописью, итог-Decimal) — сумма считается один
    раз и одинакова для всех документов пакета.
    """
    files: list[GeneratedFile] = []
    total_in_words = ""
    total_decimal = None

    for template_id in request.documents:
        spec = get_template(template_id)
        if spec is None:
            raise UnknownTemplateError(template_id)

        context = build_context(request, template_id)
        total_in_words = context["total_in_words"]
        total_decimal = context["_total_decimal"]

        content = render_document(template_id, context)
        files.append(
            GeneratedFile(
                doc_type=spec.id,
                title=spec.title,
                filename=output_filename(spec, context),
                content=content,
            )
        )

    package = store.create(files)
    return package, total_in_words, total_decimal
