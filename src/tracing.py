import json


class EventLogger:
    LEVELS = {
        "debug": 10,
        "info": 20,
        "warning": 30,
        "error": 40,
    }

    def __init__(self, db, level: str = "info"):
        self.db = db
        self.step = 0
        self.level = self.LEVELS.get(level.lower(), 20)

    def get_session_events(self, session_id: str):
        cur = self.db.conn.execute(
            "SELECT event_type, payload FROM trace_events WHERE session_id = ? ORDER BY step",
            (session_id,)
        )
        return [(row[0], json.loads(row[1])) for row in cur.fetchall()]

    def log(self, session_id: str, event_type: str, payload: dict):
        self.step += 1

        self.db.conn.execute(
            """
            INSERT INTO trace_events (session_id, step, event_type, payload)
            VALUES (?, ?, ?, ?)
            """,
            (
                session_id,
                self.step,
                event_type,
                json.dumps(payload)
            )
        )
        self.db.conn.commit()

    def debug(self, session_id: str, event_type: str, payload: dict):
        self.log(session_id, event_type, payload)
        if self.level <= self.LEVELS["debug"]:
            print(f"[DEBUG] {event_type}: {json.dumps(payload, indent=2)}")

    def info(self, session_id: str, event_type: str, payload: dict):
        self.log(session_id, event_type, payload)
        if self.level <= self.LEVELS["info"]:
            print(f"[INFO] {event_type}: {json.dumps(payload)}")
