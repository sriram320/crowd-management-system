import sqlite3
import datetime
import os

DB_PATH = "sentinel.db"

def init_db():
    """Initialize the SQLite database with the required schema."""
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS volunteers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        status TEXT DEFAULT 'available'  -- available | deployed | off
    );
    CREATE TABLE IF NOT EXISTS zones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        col INTEGER, row INTEGER         -- grid coords
    );
    CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        volunteer_id INTEGER REFERENCES volunteers(id),
        zone_id INTEGER REFERENCES zones(id),
        task TEXT,
        assigned_at TEXT,
        acknowledged INTEGER DEFAULT 0
    );
    """)
    
    # Add some seed data if empty
    cur = db.execute("SELECT COUNT(*) FROM volunteers")
    if cur.fetchone()[0] == 0:
        db.execute("INSERT INTO volunteers (name, email, phone) VALUES (?, ?, ?)",
                   ("Volunteer Alpha", "alpha@sentinel.ai", "555-0101"))
        db.execute("INSERT INTO volunteers (name, email, phone) VALUES (?, ?, ?)",
                   ("Volunteer Beta", "beta@sentinel.ai", "555-0102"))
        db.execute("INSERT INTO volunteers (name, email, phone) VALUES (?, ?, ?)",
                   ("Volunteer Gamma", "gamma@sentinel.ai", "555-0103"))
        
    db.commit()
    db.close()
    reset_all_volunteers()
    print(f"[DB] Database initialized at {DB_PATH}")

def reset_all_volunteers():
    """Resets all volunteers to available and clears assignments."""
    db = sqlite3.connect(DB_PATH)
    db.execute("UPDATE volunteers SET status='available'")
    db.execute("DELETE FROM assignments")
    db.commit()
    db.close()
    print("[DB] All volunteers reset to AVAILABLE.")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def assign_volunteer(zone_id, zone_name, task_msg, volunteer_id=None):
    db = get_db_connection()
    try:
        if volunteer_id:
            cur = db.execute("SELECT id, name FROM volunteers WHERE id=?", (volunteer_id,))
        else:
            cur = db.execute("SELECT id, name FROM volunteers WHERE status='available' LIMIT 1")
            
        volunteer = cur.fetchone()
        if not volunteer:
            return None

        vol_id, vol_name = volunteer['id'], volunteer['name']
        now = datetime.datetime.utcnow().isoformat()

        db.execute("""
            INSERT INTO assignments (volunteer_id, zone_id, task, assigned_at)
            VALUES (?, ?, ?, ?)
        """, (vol_id, zone_id, task_msg, now))

        db.execute(
            "UPDATE volunteers SET status='deployed' WHERE id=?", (vol_id,)
        )
        db.commit()
        return vol_id, vol_name
    finally:
        db.close()

def acknowledge_task(assignment_id):
    db = get_db_connection()
    try:
        cur = db.execute(
            "SELECT volunteer_id FROM assignments WHERE id=?", (assignment_id,)
        )
        row = cur.fetchone()
        if not row:
            return False
            
        vol_id = row['volunteer_id']
        
        db.execute("UPDATE assignments SET acknowledged=1 WHERE id=?", (assignment_id,))
        db.execute("UPDATE volunteers SET status='available' WHERE id=?", (vol_id,))
        db.commit()
        return True
    finally:
        db.close()

def list_volunteers():
    db = get_db_connection()
    try:
        # Join with assignments to see where they are deployed
        query = """
            SELECT v.*, a.task, z.name as zone_name
            FROM volunteers v
            LEFT JOIN (
                SELECT volunteer_id, zone_id, task 
                FROM assignments 
                WHERE acknowledged = 0 
                ORDER BY assigned_at DESC 
                LIMIT 1
            ) a ON v.id = a.volunteer_id
            LEFT JOIN zones z ON a.zone_id = z.id
        """
        rows = db.execute(query).fetchall()
        return [dict(r) for r in rows]
    finally:
        db.close()
