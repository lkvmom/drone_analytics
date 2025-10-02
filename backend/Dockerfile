# Dockerfile (для backend)
FROM python:3.11-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем requirements.txt и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код проекта внутрь контейнера
# ВАЖНО: этот контекст сборки (context: .) означает, что копируем из папки, где лежит этот Dockerfile
COPY . .

# Открываем порт 8000
EXPOSE 8000

# Запускаем uvicorn
# --host 0.0.0.0 позволяет принимать соединения снаружи контейнера
# --port 8000 - порт, на котором слушает приложение
# --reload НЕ НУЖЕН в продакшене, но можно оставить для разработки в Docker
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]