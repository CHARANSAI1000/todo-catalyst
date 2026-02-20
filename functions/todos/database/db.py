import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "todo.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            is_completed INTEGER DEFAULT 0,
            user_id INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("✅ Database ready!")
# import sqlite3

# conn = sqlite3.connect("todo.db")
# cursor = conn.cursor()

# cursor.execute("SELECT * FROM users;")
# rows = cursor.fetchall()

# for row in rows:
#     print(row)

# conn.close()