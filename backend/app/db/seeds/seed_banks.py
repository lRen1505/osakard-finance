
from sqlalchemy.dialects.postgresql import insert

from backend.app.db.database import SessionLocal
from backend.app.models.bank import Bank


BANKS = [
    {
        "name": "Banco de Crédito del Perú",
        "slug": "bcp",
        "website_url": "https://www.viabcp.com/",
        "is_active": True
    },
    {
        "name": "Interbank",
        "slug": "interbank",
        "website_url": "https://interbank.pe/",
        "is_active": True
    },
    {
        "name": "BBVA",
        "slug": "bbva",
        "website_url": "https://www.bbva.pe/",
        "is_active": True
    },
    {
        "name": "Scotiabank",
        "slug": "scotiabank",
        "website_url": "https://www.scotiabank.com.pe/",
        "is_active": True
    },
    {
        "name": "Banco Falabella",
        "slug": "falabella",
        "website_url": "https://www.bancofalabella.pe/",
        "is_active": True
    }
]



def seed_banks():

    with SessionLocal() as db:

        try:

            statement = insert(Bank).values(BANKS)

            statement = statement.on_conflict_do_nothing(
                index_elements=["slug"]
            ).returning(Bank.bank_id)

            inserted_ids = db.scalars(statement).all()

            db.commit()

            print("Bank seeding completed successfully.")
            print(f"New banks inserted: {len(inserted_ids)}")

        except Exception:

            db.rollback()

            print("Error while inserting banks.")

            raise


if __name__ == "__main__":
    seed_banks()
