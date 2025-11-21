import duckdb
from typing import Optional
import os


class DatabaseConnection:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = os.getenv("DB_PATH", "proximate.db")

        self.db_path = db_path
        self.connection = None

    def connect(self):
        if self.connection is None:
            self.connection = duckdb.connect(self.db_path)
            self._setup_tables()
        return self.connection

    def _setup_tables(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username VARCHAR UNIQUE NOT NULL,
                email VARCHAR UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                latitude DOUBLE NOT NULL,
                longitude DOUBLE NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None

    def execute_query(self, query: str, params: Optional[tuple] = None):
        conn = self.connect()
        if params:
            return conn.execute(query, params)
        return conn.execute(query)

    def fetch_all(self, query: str, params: Optional[tuple] = None):
        result = self.execute_query(query, params)
        return result.fetchall()

    def fetch_one(self, query: str, params: Optional[tuple] = None):
        result = self.execute_query(query, params)
        return result.fetchone()


db = DatabaseConnection()
