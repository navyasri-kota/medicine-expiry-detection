import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "medicines.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                batch_number TEXT DEFAULT '',
                manufacture_date TEXT DEFAULT '',
                expiry_date TEXT NOT NULL,
                quantity INTEGER DEFAULT 1,
                notes TEXT DEFAULT '',
                image_path TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY CHECK(id=1),
                phone TEXT DEFAULT '',
                family_phone TEXT DEFAULT '',
                language TEXT DEFAULT 'en',
                sms_enabled INTEGER DEFAULT 0,
                call_enabled INTEGER DEFAULT 0,
                family_enabled INTEGER DEFAULT 0
            )
        """)
        db.execute("""
            INSERT OR IGNORE INTO user_settings
            (id,phone,family_phone,language,sms_enabled,call_enabled,family_enabled)
            VALUES (1,'','','en',0,0,0)
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS reminder_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER,
                reminder_date TEXT NOT NULL,
                days_before INTEGER NOT NULL,
                channel TEXT NOT NULL,
                recipient TEXT NOT NULL,
                status TEXT NOT NULL,
                provider_message_id TEXT DEFAULT '',
                error TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(medicine_id, reminder_date, days_before, channel, recipient)
            )
        """)
