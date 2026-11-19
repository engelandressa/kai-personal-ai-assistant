
import sqlite3
from pathlib import Path


class KaiDatabase:
    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]

        self.data_folder = project_root / "data"
        self.data_folder.mkdir(exist_ok=True)

        self.db_path = self.data_folder / "kai_memory.db"

    def initialize(self):
        with sqlite3.connect(self.db_path) as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS personal_memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

        print("KAI database initialized successfully.")


if __name__ == "__main__":
    database = KaiDatabase()
    database.initialize()
