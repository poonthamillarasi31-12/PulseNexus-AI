
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Load database credentials from .env
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "pulsenexus_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise ValueError(
        "Database password missing. Please configure DB_PASSWORD in .env"
    )

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


def get_patient_data():

    query = """
        SELECT *
        FROM patients
        ORDER BY patient_id
    """

    return pd.read_sql(query, engine)


if __name__ == "__main__":

    try:
        with engine.connect() as connection:
            print("Database Connected Successfully!")

        df = get_patient_data()

        print("Total Patient Records:", len(df))
        print("\nFirst 5 Records:")
        print(df.head())

    except Exception as error:
        print("Database Error:", error)

    finally:
        engine.dispose()
