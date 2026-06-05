import sqlite3


class StoreDB:
    def __init__(self, path="store.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.init_db()

    def init_db(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS stores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS trace_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            step INTEGER,
            event_type TEXT,
            payload TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS session_summaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE NOT NULL,
            summary TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        self.conn.commit()

    # -------- STORE OPS --------

    def save_store(self, name: str, phone: str):
        self.conn.execute(
            "INSERT OR REPLACE INTO stores (name, phone) VALUES (?, ?)",
            (name, phone)
        )
        self.conn.commit()

    def get_store(self, name: str):
        cur = self.conn.execute(
            "SELECT name, phone FROM stores WHERE name = ?",
            (name,)
        )
        return cur.fetchone()

    def save_session_summary(self, session_id: str, summary: str):
        self.conn.execute(
            "INSERT OR REPLACE INTO session_summaries (session_id, summary) VALUES (?, ?)",
            (session_id, summary)
        )
        self.conn.commit()
