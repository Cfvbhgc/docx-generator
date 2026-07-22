FROM python:3.11-slim

WORKDIR /app

# Зависимости — отдельным слоем, чтобы не пересобирались при правках кода.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Шаблоны .docx — генерируемый артефакт: собираем их на этапе сборки образа,
# чтобы не хранить бинарники в репозитории.
RUN python -m scripts.make_templates

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
