"""Хранилище готовых пакетов документов в памяти процесса.

Документы генерируются на лету и живут до перезапуска или вытеснения по
лимиту. Базы данных проект не требует: результат — это файлы для скачивания,
которые незачем хранить долго. Для продакшена сюда легко подставить S3/диск.
"""

from __future__ import annotations

import uuid
import zipfile
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from io import BytesIO

from app.config import settings

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@dataclass
class GeneratedFile:
    doc_type: str
    title: str
    filename: str
    content: bytes


@dataclass
class Package:
    package_id: str
    created_at: datetime
    files: list[GeneratedFile] = field(default_factory=list)

    def by_name(self, filename: str) -> GeneratedFile | None:
        return next((f for f in self.files if f.filename == filename), None)

    def as_zip(self) -> bytes:
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            for file in self.files:
                archive.writestr(file.filename, file.content)
        return buffer.getvalue()


class PackageStore:
    """Простое LRU-хранилище: держим не больше max_packages пакетов."""

    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._packages: "OrderedDict[str, Package]" = OrderedDict()

    def create(self, files: list[GeneratedFile]) -> Package:
        package = Package(
            package_id=uuid.uuid4().hex,
            created_at=datetime.now(timezone.utc),
            files=files,
        )
        self._packages[package.package_id] = package
        self._packages.move_to_end(package.package_id)
        while len(self._packages) > self._capacity:
            self._packages.popitem(last=False)
        return package

    def get(self, package_id: str) -> Package | None:
        package = self._packages.get(package_id)
        if package is not None:
            self._packages.move_to_end(package_id)
        return package


store = PackageStore(settings.max_packages)
