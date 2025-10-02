from app.database import engine, Base

if __name__ == "__main__":
    print("Создание таблиц...")
    Base.metadata.create_all(bind=engine)
    print("Таблицы созданы.")