FROM python:3.10-slim

WORKDIR /app_code

# Установка системных зависимостей для работы с БД
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё содержимое текущей папки в контейнер
COPY . .

# Указываем PYTHONPATH, чтобы Python видел папку APP
ENV PYTHONPATH=/app_code

# Запускаем из папки APP файл main.py
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]