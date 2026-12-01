
from sqlalchemy import text

from backend.app.db.database import engine


def test_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT 1")
            ).scalar_one()

            assert result == 1

            print("Connection successful!")
            print("Osakard Finance is connected to PostgreSQL.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_connection()
