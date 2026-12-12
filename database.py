import sqlite3

DB_NAME = "app.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # lets us write row["ward_name"]
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS beds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ward_name TEXT NOT NULL UNIQUE,
            total_beds INTEGER NOT NULL CHECK (total_beds > 0),
            occupied_beds INTEGER NOT NULL DEFAULT 0
                CHECK (occupied_beds >= 0 AND occupied_beds <= total_beds)
        )
    """)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Table created")