from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Глобальный Base
Base = declarative_base()

# URL подключения к БД из docker-compose.yml
# В реальном приложении лучше использовать переменные окружения
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://drone_user:drone_pass@localhost:5432/drone_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Зависимость для получения сессии БД в FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()