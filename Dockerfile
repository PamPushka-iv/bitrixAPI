# 1. Базовый образ — лёгкий Python
FROM python:3.12-alpine

# 2. Устанавливаем системные зависимости (нужны для сборки некоторых пакетов)
RUN apk add --no-cache \
    gcc \
    musl-dev \
    libffi-dev

# 3. Рабочая директория внутри контейнера
WORKDIR /app

# 4. Копируем файл с зависимостями (отдельным слоем для кеширования)
COPY requirements.txt .

# 5. Устанавливаем Python-пакеты
RUN pip install --no-cache-dir -r requirements.txt

# 6. Копируем весь код проекта
COPY . .

# 7. Команда запуска
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]