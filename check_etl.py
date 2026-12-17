from app.database.database import BASE_DIR, SessionLocal
from app.etl.importer import run_equipment_etl


def main():
    path = BASE_DIR / "data" / "sample" / "sample_equipment.csv"

    db = SessionLocal()

    try:
        result = run_equipment_etl(db, path)

        print(f"Всего строк: {result['extracted']}")
        print(f"Загружено: {result['loaded']}")
        print(f"Пропущено: {result['rejected']}")

        print("\nОшибки:")

        for error in result['errors']:
            print(f"Строка {error['row']}: {error['message']}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
