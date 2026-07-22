# Бланк — генератор документов Word

Сервис, который заполняет однотипные документы за вас. Вводите данные клиента и
сделки **один раз** — получаете готовый пакет `.docx` (договор, счёт, акт) с
подставленными реквизитами, посчитанными суммами и **суммой прописью**.
Форматирование шаблона сохраняется на 100%: сервис не «рисует» документ заново,
а подставляет значения прямо в ваш образец Word.

![стек](https://img.shields.io/badge/backend-FastAPI-009688) ![стек](https://img.shields.io/badge/frontend-React%20%2B%20TS-3178c6) ![docx](https://img.shields.io/badge/движок-docxtpl-1a1a24)

## Что умеет

- **Пакет из одного набора данных.** Отметили «договор + счёт + акт» — получили
  сразу три файла, посчитанных из одних и тех же позиций.
- **Сумма прописью** на русском, с правильными склонениями и родом:
  `212000.00 → «Двести двенадцать тысяч рублей 00 копеек»`.
- **Автоподстановка реквизитов** продавца (заполнены по умолчанию — можно оставить
  как есть) и покупателя; часть полей можно дописать вручную.
- **НДС «в том числе»** и корректное форматирование денег/дат по-русски
  (`1 234 567,50`, `22 июля 2026 г.`).
- **Скачивание** каждого файла по отдельности или всего пакета одним `.zip`.
- **Форматирование не ломается** — таблицы, шрифты, отступы шаблона остаются как в
  исходном Word-файле (см. [ARCHITECTURE.md](ARCHITECTURE.md)).

## Быстрый старт через Docker

```bash
docker compose up --build
```

- Веб-интерфейс: <http://localhost:8080>
- API и Swagger-документация: <http://localhost:8000/docs>

## Запуск без Docker (для разработки)

**Backend** (Python 3.11):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m scripts.make_templates    # собрать шаблоны .docx
python -m scripts.make_examples     # (необязательно) заполненные примеры в ../examples
uvicorn app.main:app --reload       # http://localhost:8000
```

**Frontend** (Node 20):

```bash
cd frontend
npm install
npm run dev                          # http://localhost:5173 (проксирует /api на :8000)
```

## Тесты

```bash
cd backend && source .venv/bin/activate
pytest                               # сумма прописью + реальная генерация docx + API
```

## Примеры

В папке [`examples/`](examples/) лежат три **уже заполненных** документа —
результат подстановки демо-данных в шаблоны. Открываются в Word / LibreOffice.
Пересобрать: `python -m scripts.make_examples`.

## Как добавить свой шаблон

1. **Нарисуйте шаблон в Word** как обычный документ и вставьте плейсхолдеры Jinja
   прямо в текст — там, где нужны данные:

   ```text
   Договор № {{ number }} от {{ date_full }}
   Заказчик: {{ buyer.name }}, ИНН {{ buyer.inn }}
   Итого: {{ total }} ({{ total_in_words }})
   ```

   Для таблицы позиций строку с данными оборачивают циклом:
   `{%tr for item in items %}` в первой строке-обёртке и `{%tr endfor %}` в
   последней (пример — в `backend/scripts/make_templates.py`). Полный список
   доступных полей — в [ARCHITECTURE.md](ARCHITECTURE.md#доступные-поля-контекста).

2. **Положите файл** `.docx` в `backend/app/templates/` (или добавьте его сборку
   в `make_templates.py`, если генерируете шаблон кодом).

3. **Зарегистрируйте шаблон** в `backend/app/templates_registry.py` — одна запись
   в кортеже `TEMPLATES`:

   ```python
   TemplateSpec(
       id="offer",
       title="Коммерческое предложение",
       description="КП с таблицей позиций и итогом.",
       filename="offer.docx",
       output_name="КП №{number} от {date}.docx",
   )
   ```

Всё — новый документ автоматически появится в списке на сайте и в API.

## Структура проекта

```
docx-generator/
├── backend/                 FastAPI: приём данных, подстановка, отдача файлов
│   ├── app/
│   │   ├── numbers/         сумма прописью (рубли/копейки, склонения)
│   │   ├── generation/      контекст → рендер docxtpl → пакет/zip → in-memory store
│   │   ├── templates/       шаблоны .docx (генерируются make_templates)
│   │   ├── templates_registry.py   реестр доступных документов
│   │   ├── schemas.py       Pydantic-модели запроса/ответа
│   │   └── api/routes.py    HTTP-эндпоинты
│   ├── scripts/             сборка шаблонов и заполненных примеров
│   └── tests/               35 тестов прописи + генерация + API
├── frontend/                React + TS: форма ввода и скачивание
├── examples/                готовые заполненные документы
├── docker-compose.yml
└── ARCHITECTURE.md          как устроена подстановка (простыми словами)
```
