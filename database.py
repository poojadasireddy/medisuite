import sqlite3
from datetime import datetime

DB_NAME = "medisuite.db"

def init_db():
    """Initializes the database and creates the claims table if it doesn't exist."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT,
            diagnosis TEXT,
            icd_code TEXT,
            mode TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_claim(patient_name, diagnosis, icd_code, mode):
    """Saves a finalized claim into the database."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO claims (patient_name, diagnosis, icd_code, mode) 
        VALUES (?, ?, ?, ?)
    ''', (patient_name, diagnosis, icd_code, mode))
    conn.commit()
    conn.close()

def get_all_claims():
    """Fetches all past claims for the History tab."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Returns dict-like objects
    c = conn.cursor()
    c.execute("SELECT * FROM claims ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_analytics():
    """Calculates statistics for the Admin Dashboard."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Total claims
    c.execute("SELECT COUNT(*) FROM claims")
    total_claims = c.fetchone()[0]
    
    # Top Diagnosis
    c.execute("SELECT diagnosis, COUNT(diagnosis) as count FROM claims GROUP BY diagnosis ORDER BY count DESC LIMIT 5")
    top_diagnoses = [{"diagnosis": row[0], "count": row[1]} for row in c.fetchall()]
    
    # Assuming each automated claim saves $25 in manual processing time
    savings = total_claims * 25 
    
    conn.close()
    return {
        "total_claims": total_claims,
        "savings": f"${savings}",
        "top_diagnoses": top_diagnoses
    }
