import sqlite3
from pathlib import Path
from datetime import datetime

DB = Path(__file__).resolve().parent / "campaigns.db"

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            start TEXT NOT NULL,
            end TEXT NOT NULL,
            banner TEXT NOT NULL
        )""")

def all_campaigns():
    with connect() as con:
        rows = con.execute("SELECT * FROM campaigns ORDER BY start, id").fetchall()
        return [dict(r) for r in rows]

def insert_campaign(data):
    with connect() as con:
        cur = con.execute("INSERT INTO campaigns(name,start,end,banner) VALUES(?,?,?,?)",
                          (data["name"], data["start"], data["end"], data["banner"]))
        return cur.lastrowid

def delete_campaign(cid):
    with connect() as con:
        cur = con.execute("DELETE FROM campaigns WHERE id=?", (cid,))
        return cur.rowcount > 0
