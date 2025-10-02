from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api import flights, regions, upload, metrics, reports, exports
from app.database import engine, Base
from app.models.flight import Flight
from app.models.region import Region
from app.core.regions_loader import load_regions_if_empty
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Загрузка регионов при запуске
    print("Проверка и загрузка регионов...")
    load_regions_if_empty()
    yield
    # Здесь можно выполнить действия при остановке приложения
    print("Приложение останавливается...")

app = FastAPI(
    title="Drone Analytics Service",
    description="Сервис для анализа количества и длительности полетов гражданских беспилотников в регионах РФ",
    lifespan=lifespan
)

# Создание таблиц при запуске
Base.metadata.create_all(bind=engine)

# Настройки CORS
origins = [
    "http://frontend:80",
    "http://127.0.0.1",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(flights.router, prefix="/api")
app.include_router(regions.router, prefix="/api")
app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(metrics.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(exports.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Добро пожаловать в сервис анализа полетов БПЛА!"}