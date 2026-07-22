"""Сгенерировать заполненные примеры документов в examples/.

Запуск: python -m scripts.make_examples
Показывает готовый результат подстановки демо-данных в шаблоны.
"""

from __future__ import annotations

from pathlib import Path

from app.generation.service import generate_package
from scripts.demo_data import demo_request

EXAMPLES_DIR = Path(__file__).resolve().parents[2] / "examples"


def main() -> None:
    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    package, total_in_words, total = generate_package(demo_request())
    for file in package.files:
        path = EXAMPLES_DIR / file.filename
        path.write_bytes(file.content)
        print(f"пример: {path.name}  ({len(file.content)} байт)")
    print(f"\nИтого: {total} руб.")
    print(f"Прописью: {total_in_words}")


if __name__ == "__main__":
    main()
