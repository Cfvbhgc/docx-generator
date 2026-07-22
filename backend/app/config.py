"""Настройки сервиса из переменных окружения."""

from __future__ import annotations

from functools import cached_property
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Каталог с шаблонами .docx (app/templates).
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Бланк — генератор документов"
    app_version: str = "1.0.0"

    # Ставка НДС по умолчанию, %. 0 — если продавец не плательщик НДС.
    vat_rate: float = 20.0

    # Сколько готовых пакетов держать в памяти (чтобы не течь при демо).
    max_packages: int = 200

    allowed_origins: list[str] = ["*"]

    @cached_property
    def templates_dir(self) -> Path:
        return TEMPLATES_DIR


settings = Settings()
