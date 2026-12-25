
import os
import pandas as pd
import streamlit as st

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


def get_config(key, default=None):
    """
    Read credentials from Streamlit Cloud Secrets.
    If unavailable, read from local .env file.
    """

    try:
        value = st.secrets.get(key)
        if value is not None:
            return value
    except Exception:
        pass

    return os.getenv(key, default)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_HOST = get_config("DB_HOST", "localhost")
DB_PORT = int(get_config("DB_PORT", "5432"))
DB_NAME = get_config("DB_NAME", "pulsenexus_db")
DB_USER = get_config("DB_USER", "postgres")
DB_PASSWORD = get_config("DB_PASSWORD")

if not DB_PASSWORD:
    raise ValueError(
        "Database password missing. "
        "Configure DB_PASSWORD in Streamlit Secrets or .env"
    )


# ==========================================
# DATABASE CONNECTION
# ==========================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"sslmode": "require"}
    if "neon.tech" in DB_HOST
    else {}
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300
)


# ==========================================
# FETCH PATIENT DATA
# ==========================================

def get_patient_data():

    query = """
        SELECT *
        FROM patients
        ORDER BY patient_id
    """

    return pd.read_sql(query, engine)


# ==========================================
# LOCAL DATABASE TEST
# ==========================================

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
