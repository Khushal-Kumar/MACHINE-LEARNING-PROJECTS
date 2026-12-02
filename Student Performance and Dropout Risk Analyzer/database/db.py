"""SQLite access helpers."""
import json
import sqlite3
from contextlib import contextmanager

from config import DB_PATH


@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialize():
    with connection() as conn:
        from pathlib import Path
        conn.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(predictions)")}
        if "source_id" not in columns:
            conn.execute("ALTER TABLE predictions ADD COLUMN source_id TEXT")


def list_students():
    with connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM students ORDER BY id DESC")]


def get_student(student_id):
    with connection() as conn:
        row = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        return dict(row) if row else None


def list_student_accounts():
    with connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT id, username, source_id, created_at FROM student_accounts ORDER BY id DESC")]


def get_student_account_by_username(username):
    with connection() as conn:
        row = conn.execute("SELECT * FROM student_accounts WHERE username=?", (username,)).fetchone()
        return dict(row) if row else None


def create_student_account(username, password_hash, source_id):
    with connection() as conn:
        cur = conn.execute("INSERT INTO student_accounts(username,password_hash,source_id) VALUES(?,?,?)",
                           (username, password_hash, str(source_id)))
        return cur.lastrowid


def delete_student_account(account_id):
    with connection() as conn:
        cur = conn.execute("DELETE FROM student_accounts WHERE id=?", (account_id,))
        return cur.rowcount > 0


def update_student_account_password(account_id, password_hash):
    with connection() as conn:
        cur = conn.execute("UPDATE student_accounts SET password_hash=? WHERE id=?", (password_hash, account_id))
        return cur.rowcount > 0


def save_student(data, student_id=None, source_id=None):
    payload = json.dumps(data, ensure_ascii=False, default=str)
    with connection() as conn:
        if student_id:
            cur = conn.execute("UPDATE students SET data_json=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (payload, student_id))
            if not cur.rowcount: return None
            return student_id
        cur = conn.execute("INSERT INTO students(source_id,data_json) VALUES(?,?)", (source_id, payload))
        return cur.lastrowid


def delete_student(student_id):
    with connection() as conn:
        cur = conn.execute("DELETE FROM students WHERE id=?", (student_id,))
        return cur.rowcount > 0


def save_prediction(input_data, label, probabilities, model_name, student_id=None, source_id=None):
    with connection() as conn:
        cur = conn.execute("INSERT INTO predictions(student_id,source_id,input_json,predicted_label,probabilities_json,model_name) VALUES(?,?,?,?,?,?)",
                           (student_id, source_id, json.dumps(input_data, default=str), label,
                            json.dumps(probabilities) if probabilities is not None else None, model_name))
        return cur.lastrowid


def prediction_history(student_id=None, limit=100, source_id=None):
    with connection() as conn:
        if source_id is not None:
            rows = conn.execute("SELECT * FROM predictions WHERE source_id=? ORDER BY id DESC LIMIT ?", (str(source_id), limit))
        elif student_id is None:
            rows = conn.execute("SELECT * FROM predictions ORDER BY id DESC LIMIT ?", (limit,))
        else:
            rows = conn.execute("SELECT * FROM predictions WHERE student_id=? ORDER BY id DESC LIMIT ?", (student_id, limit))
        return [dict(r) for r in rows]

