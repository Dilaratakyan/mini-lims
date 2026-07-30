"""
Mini-LIMS veritabanı yardımcı modülü
Numune kayıtlarını SQLite veritabanında saklar ve yönetir.
"""
import sqlite3
import pandas as pd
from datetime import date
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "lims.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn


def init_db():
    """Tabloyu oluşturur (yoksa) ve örnek verilerle doldurur (tablo boşsa)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS samples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_name TEXT NOT NULL,
            sample_type TEXT,
            date_received TEXT,
            status TEXT,
            researcher TEXT,
            notes TEXT
        )
        """
    )
    conn.commit()

    cur.execute("SELECT COUNT(*) FROM samples")
    count = cur.fetchone()[0]
    if count == 0:
        seed_data = [
            ("RNA-001", "RNA", str(date.today()), "İşlemde", "A. Yılmaz", "HeLa hücre hattından izole edildi"),
            ("DNA-014", "gDNA", str(date.today()), "Tamamlandı", "B. Demir", "Kan örneğinden ekstraksiyon"),
            ("PROT-007", "Protein", str(date.today()), "Bekliyor", "A. Yılmaz", "His-tag saflaştırma için hazır"),
        ]
        cur.executemany(
            "INSERT INTO samples (sample_name, sample_type, date_received, status, researcher, notes) VALUES (?, ?, ?, ?, ?, ?)",
            seed_data,
        )
        conn.commit()
    conn.close()


def get_all_samples():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM samples ORDER BY id DESC", conn)
    conn.close()
    return df


def add_sample(sample_name, sample_type, date_received, status, researcher, notes):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO samples (sample_name, sample_type, date_received, status, researcher, notes) VALUES (?, ?, ?, ?, ?, ?)",
        (sample_name, sample_type, str(date_received), status, researcher, notes),
    )
    conn.commit()
    conn.close()


def update_sample_status(sample_id, new_status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE samples SET status = ? WHERE id = ?", (new_status, sample_id))
    conn.commit()
    conn.close()


def delete_sample(sample_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM samples WHERE id = ?", (sample_id,))
    conn.commit()
    conn.close()
