"""HTTP-роуты сервиса генерации документов."""

from __future__ import annotations

from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Response

from app.generation.service import UnknownTemplateError, generate_package
from app.generation.store import DOCX_MIME, store
from app.schemas import (
    DocumentInfo,
    GenerateRequest,
    GenerateResponse,
    Party,
    TemplateInfo,
)
from app.templates_registry import DEFAULT_SELLER, TEMPLATES

router = APIRouter(prefix="/api")


def _content_disposition(filename: str) -> str:
    """Заголовок скачивания с корректной кириллицей (RFC 5987)."""
    return f"attachment; filename*=UTF-8''{quote(filename)}"


@router.get("/templates", response_model=list[TemplateInfo])
def list_templates() -> list[TemplateInfo]:
    """Список доступных шаблонов — фронтенд рисует по нему чекбоксы."""
    return [TemplateInfo(id=t.id, title=t.title, description=t.description) for t in TEMPLATES]


@router.get("/default-seller", response_model=Party)
def default_seller() -> Party:
    """Реквизиты продавца по умолчанию — предзаполняют форму."""
    return DEFAULT_SELLER


@router.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest) -> GenerateResponse:
    try:
        package, total_in_words, total_decimal = generate_package(request)
    except UnknownTemplateError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    documents = [
        DocumentInfo(
            doc_type=file.doc_type,
            title=file.title,
            filename=file.filename,
            size=len(file.content),
            download_url=f"/api/download/{package.package_id}/{quote(file.filename)}",
        )
        for file in package.files
    ]
    return GenerateResponse(
        package_id=package.package_id,
        documents=documents,
        zip_url=f"/api/download/{package.package_id}",
        total=total_decimal,
        total_in_words=total_in_words,
    )


@router.get("/download/{package_id}/{filename}")
def download_file(package_id: str, filename: str) -> Response:
    package = store.get(package_id)
    if package is None:
        raise HTTPException(status_code=404, detail="Пакет не найден или устарел")
    file = package.by_name(filename)
    if file is None:
        raise HTTPException(status_code=404, detail="Файл не найден в пакете")
    return Response(
        content=file.content,
        media_type=DOCX_MIME,
        headers={"Content-Disposition": _content_disposition(file.filename)},
    )


@router.get("/download/{package_id}")
def download_zip(package_id: str) -> Response:
    package = store.get(package_id)
    if package is None:
        raise HTTPException(status_code=404, detail="Пакет не найден или устарел")
    return Response(
        content=package.as_zip(),
        media_type="application/zip",
        headers={"Content-Disposition": _content_disposition("Документы.zip")},
    )
