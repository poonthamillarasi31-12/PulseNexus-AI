
import os
import pandas as pd
import streamlit as st

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# CONFIGURATION
# ==========================================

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
# DATABASE URL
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


# ==========================================
# DATABASE ENGINE
# ==========================================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=5,
    max_overflow=2
)


# ==========================================
# DATABASE CONNECTION VERIFICATION
# ==========================================

def check_database_connection():

    try:
        with engine.connect() as connection:

            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar()

            username = connection.execute(
                text("SELECT current_user")
            ).scalar()

            schema_name = connection.execute(
                text("SELECT current_schema()")
            ).scalar()

            doctors_table = connection.execute(
                text("SELECT to_regclass('public.doctors')")
            ).scalar()

            patients_table = connection.execute(
                text("SELECT to_regclass('public.patients')")
            ).scalar()

            return {
                "connected": True,
                "database": database_name,
                "username": username,
                "schema": schema_name,
                "doctors_table": doctors_table,
                "patients_table": patients_table
            }

    except Exception as error:

        return {
            "connected": False,
            "error": str(error)
        }


# ==========================================
# FETCH PATIENT DATA
# ==========================================

def get_patient_data():

    query = """
        SELECT *
        FROM public.patients
        ORDER BY patient_id
    """

    return pd.read_sql_query(query, engine)


# ==========================================
# FETCH DOCTORS DATA
# ==========================================

def get_doctors_data():

    query = """
        SELECT *
        FROM public.doctors
        ORDER BY doctor_id
    """

    return pd.read_sql_query(query, engine)


# ==========================================
# FETCH HOSPITAL BEDS DATA
# ==========================================

def get_hospital_beds_data():

    query = """
        SELECT *
        FROM public.hospital_beds
    """

    return pd.read_sql_query(query, engine)


# ==========================================
# LOCAL DATABASE TEST
# ==========================================

if __name__ == "__main__":

    try:

        result = check_database_connection()

        print("\n========== DATABASE STATUS ==========")

        if result["connected"]:

            print("Database Connected Successfully!")

            print("Database:", result["database"])
            print("Username:", result["username"])
            print("Schema:", result["schema"])

            print("Doctors Table:", result["doctors_table"])
            print("Patients Table:", result["patients_table"])

            patients = get_patient_data()
            doctors = get_doctors_data()
            beds = get_hospital_beds_data()

            print("\n========== RECORD COUNTS ==========")

            print("Total Patients:", len(patients))
            print("Total Doctors:", len(doctors))
            print("Total Hospital Beds:", len(beds))

        else:

            print("Database Connection Failed!")
            print(result["error"])

    except Exception as error:

        print("Database Error:", error)

    finally:

        engine.dispose()
