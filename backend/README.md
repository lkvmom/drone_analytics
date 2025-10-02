# Сервис анализа полетов БПЛА

## Описание
Этот сервис позволяет загружать файлы с данными о полетах гражданских беспилотников,
анализировать их, геопривязывать к регионам РФ и предоставлять метрики и отчеты через REST API.

## Технологии
- FastAPI
- PostgreSQL + PostGIS
- SQLAlchemy
- Pandas
- Docker

## Установка и запуск
1. Склонируйте репозиторий: `git clone <ваша_ссылка>`
2. Перейдите в папку проекта: `cd drone-analytics-service`
3. Создайте виртуальное окружение: `python -m venv venv`
4. Активируйте его: `source venv/bin/activate` (Linux/Mac) или `venv\Scripts\activate` (Windows)
5. Установите зависимости: `pip install -r requirements.txt`
6. Запустите БД в Docker: `docker-compose up -d db`
7. Примените миграции: `alembic upgrade head`
8. Загрузите данные регионов (если нужно): `python -m app.scripts.load_regions`
9. Запустите приложение: `uvicorn app.main:app --reload`
10. Откройте `http://127.0.0.1:8000/docs` для документации API.

## Использование
- Загрузка файла: `POST /upload/`
- Получение метрик: `GET /metrics/basic`
- Получение графика: `GET /reports/chart/flights_per_region`