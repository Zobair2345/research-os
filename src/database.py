
"""
ResearchOS v0.8
PostgreSQL Database Connection
"""

import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Retrieve database connection URL
DATABASE_URL = os.getenv("DATABASE_URL")


# Establish database connection
def get_connection():

    if not DATABASE_URL:
        raise ValueError(
            "DATABASE_URL is missing from the .env file."
        )

    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


# Test database connection
def test_connection():

    with get_connection() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    current_database() AS database,
                    current_user AS username,
                    version() AS version;
                """
            )

            return cursor.fetchone()
