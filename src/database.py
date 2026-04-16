import sqlite3

DB_PATH = "db/medmap.db"

def connect_db():
    return sqlite3.connect(DB_PATH)

def create_table():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS weekly_services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        week INTEGER,
        month TEXT,
        service TEXT,
        available_beds INTEGER,
        patients_request INTEGER,
        patients_admitted INTEGER,
        patients_refused INTEGER,
        patient_satisfaction REAL,
        staff_morale REAL,
        event TEXT
    )
    """)

    conn.commit()
    conn.close()

def insert_record(r):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO weekly_services (
        week, month, service, available_beds,
        patients_request, patients_admitted, patients_refused,
        patient_satisfaction, staff_morale, event
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        r["week"], r["month"], r["service"], r["available_beds"],
        r["patients_request"], r["patients_admitted"], r["patients_refused"],
        r["patient_satisfaction"], r["staff_morale"], r["event"]
    ))

    conn.commit()
    conn.close()

def get_all_records():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM weekly_services")
    rows = cur.fetchall()

    conn.close()
    return rows