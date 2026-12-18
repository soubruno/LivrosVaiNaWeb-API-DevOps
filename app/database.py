
import os
import sqlite3

DATABASE = os.getenv("DATABASE_PATH", "database.db")


def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        import psycopg
        from psycopg.rows import dict_row

        return psycopg.connect(
            database_url,
            row_factory=dict_row
        )

    database = os.getenv("DATABASE_PATH", DATABASE)
    conn = sqlite3.connect(database)
    conn.row_factory = sqlite3.Row
    return conn


def execute(conn, query, params=()):
    if isinstance(conn, sqlite3.Connection):
        return conn.execute(query, params)

    query = query.replace("?", "%s")
    return conn.execute(query, params)


def init_db():
    database_url = os.getenv("DATABASE_URL")

    with get_connection() as conn:
        if database_url:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS LIVROS (
                    id SERIAL PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    image_url TEXT NOT NULL
                )
            """)
        else:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS LIVROS (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titulo TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    image_url TEXT NOT NULL
                )
            """)
