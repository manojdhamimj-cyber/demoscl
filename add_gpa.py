import sqlite3
import os
import time

log_file = 'debug_db.log'
db_path = 'db.sqlite3'

def log(msg):
    with open(log_file, 'a') as f:
        f.write(f"{time.ctime()}: {msg}\n")
    print(msg)

log("Starting DB fix script")

if not os.path.exists(db_path):
    log(f"db.sqlite3 not found at {os.getcwd()}")
    exit(1)

try:
    conn = sqlite3.connect(db_path, timeout=30)
    cursor = conn.cursor()
    
    # Check table info
    cursor.execute("PRAGMA table_info(cms_studentresult)")
    rows = cursor.fetchall()
    columns = [row[1] for row in rows]
    log(f"Current columns: {columns}")
    
    if 'gpa' not in columns:
        log("Adding gpa column...")
        cursor.execute("ALTER TABLE cms_studentresult ADD COLUMN gpa decimal(4, 2)")
        log("GPA column added successfully")
    else:
        log("GPA column already exists")
    
    # Also update django_migrations to stop Django from lagging
    try:
        cursor.execute("INSERT OR IGNORE INTO django_migrations (app, name, applied) VALUES ('cms', '0007_studentresult_gpa', datetime('now'))")
        log("Marked migration 0007 as applied")
    except Exception as em:
        log(f"Migration metadata update skipped: {em}")
    
    conn.commit()
    conn.close()
    log("DB connection closed")
except Exception as e:
    log(f"CRITICAL ERROR: {str(e)}")
