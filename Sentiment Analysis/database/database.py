"""Small SQLite persistence layer using parameterized SQL."""
import sqlite3
from contextlib import contextmanager
from config import DATABASE_PATH

@contextmanager
def connect():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    finally:
        db.close()

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT, review TEXT NOT NULL,
            sentiment TEXT NOT NULL CHECK(sentiment IN ('Positive','Negative','Neutral')),
            confidence REAL NOT NULL, category TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        )""")

def add_analysis(review, sentiment, confidence, category):
    with connect() as db:
        cur = db.execute("INSERT INTO analyses(review,sentiment,confidence,category) VALUES(?,?,?,?)",
                         (review, sentiment, float(confidence), category))
        return cur.lastrowid

def list_analyses(search="", sentiment="", category="", limit=500):
    sql = "SELECT * FROM analyses WHERE 1=1"
    args = []
    if search:
        sql += " AND review LIKE ?"; args.append(f"%{search}%")
    if sentiment in {"Positive", "Negative", "Neutral"}:
        sql += " AND sentiment=?"; args.append(sentiment)
    if category in {"Product", "Movie", "Restaurant", "Customer feedback", "General"}:
        sql += " AND category=?"; args.append(category)
    sql += " ORDER BY id DESC LIMIT ?"; args.append(limit)
    with connect() as db:
        return [dict(r) for r in db.execute(sql, args).fetchall()]

def delete_analysis(row_id):
    with connect() as db:
        db.execute("DELETE FROM analyses WHERE id=?", (row_id,))

def clear_history():
    with connect() as db:
        db.execute("DELETE FROM analyses")

def analyses_by_ids(row_ids):
    if not row_ids:
        return []
    placeholders = ",".join("?" for _ in row_ids)
    with connect() as db:
        rows = db.execute(f"SELECT id,review,sentiment,confidence,category,created_at FROM analyses WHERE id IN ({placeholders}) ORDER BY id", row_ids).fetchall()
        return [dict(row) for row in rows]

def summary():
    with connect() as db:
        total = db.execute("SELECT COUNT(*) FROM analyses").fetchone()[0]
        counts = {s: 0 for s in ("Positive", "Negative", "Neutral")}
        counts.update({r[0]: r[1] for r in db.execute("SELECT sentiment,COUNT(*) FROM analyses GROUP BY sentiment")})
        categories = {r[0]: r[1] for r in db.execute("SELECT category,COUNT(*) FROM analyses GROUP BY category")}
        recent = [dict(r) for r in db.execute("SELECT * FROM analyses ORDER BY id DESC LIMIT 6")]
        daily = [dict(date=r[0], count=r[1]) for r in db.execute("SELECT date(created_at),COUNT(*) FROM analyses GROUP BY date(created_at) ORDER BY date(created_at) DESC LIMIT 7")]
        return {"total": total, "counts": counts, "categories": categories, "recent": recent, "daily": list(reversed(daily))}
