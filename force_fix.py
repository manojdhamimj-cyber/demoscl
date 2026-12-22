
import sqlite3
import os

db_path = 'db.sqlite3'
log_file = 'fix.log'

def log(msg):
    with open(log_file, 'a') as f:
        f.write(msg + '\n')
    print(msg)

if os.path.exists(log_file):
    os.remove(log_file)

log(f"Starting fix on {os.path.abspath(db_path)}")

try:
    conn = sqlite3.connect(db_path, timeout=20)
    cursor = conn.cursor()
    
    tables = ['cms_studentresult', 'cms_resultbatch', 'cms_examroutine']
    for table in tables:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            log(f"Dropped {table}")
        except Exception as e:
            log(f"Error dropping {table}: {e}")
            
    conn.commit()
    conn.close()
    log("FIX_COMPLETE")
except Exception as e:
    log(f"FATAL: {e}")
