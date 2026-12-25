"""Durable first-in, first-out queue stored in SQLite."""
import sqlite3


class InputQueue:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS inputs ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT,"
            " kind TEXT NOT NULL CHECK (kind IN ('text', 'json')),"
            " content TEXT NOT NULL,"
            " status TEXT NOT NULL DEFAULT 'pending'"
            "   CHECK (status IN ('pending', 'processing', 'done')),"
            " created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )

    def add(self, kind, content):
        cursor = self.db.execute(
            "INSERT INTO inputs (kind, content) VALUES (?, ?)", (kind, content)
        )
        return cursor.lastrowid

    def claim(self):
        """Take the oldest pending item. Return (id, kind, content) or None."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute(
                "SELECT id, kind, content FROM inputs"
                " WHERE status = 'pending' ORDER BY id LIMIT 1"
            ).fetchone()
            if row:
                self.db.execute(
                    "UPDATE inputs SET status = 'processing' WHERE id = ?", (row[0],)
                )
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        return row

    def done(self, item_id):
        cursor = self.db.execute(
            "UPDATE inputs SET status = 'done' WHERE id = ? AND status = 'processing'",
            (item_id,),
        )
        return cursor.rowcount == 1

    def recover(self):
        """Return unfinished items to pending. Run only when no worker is active."""
        cursor = self.db.execute(
            "UPDATE inputs SET status = 'pending' WHERE status = 'processing'"
        )
        return cursor.rowcount

    def close(self):
        self.db.close()
