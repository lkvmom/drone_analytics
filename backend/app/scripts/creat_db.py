import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def create_database():
    conn = psycopg2.connect(
        host="localhost",
        port="5432",
        user="drone_user",  # Убедись, что у этого пользователя есть права CREATE DB
        password="drone_pass"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    db_name = "drone_analytics"
    try:
        cursor.execute(f"CREATE DATABASE {db_name};")
        print(f"База данных '{db_name}' создана.")
    except psycopg2.errors.DuplicateDatabase:
        print(f"База данных '{db_name}' уже существует.")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    create_database()