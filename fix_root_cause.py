
import sqlite3
import time
import os
import sys

# Hardcoded absolute path to avoid ambiguity
db_path = r'd:\Master Junction\projects\school_cms\db.sqlite3'

print(f"Targeting Database: {db_path}")

def drop_tables_with_retry():
    tables_to_drop = ['cms_studentresult', 'cms_resultbatch', 'cms_examroutine']
    
    conn = None
    try:
        # Connect with a long timeout to wait for locks
        conn = sqlite3.connect(db_path, timeout=30)
        cursor = conn.cursor()
        
        for table in tables_to_drop:
            print(f"Attempting to drop {table}...")
            try:
                cursor.execute(f"DROP TABLE IF EXISTS {table}")
                print(f"  Dropped {table}")
            except Exception as e:
                print(f"  Error dropping {table}: {e}")
        
        conn.commit()
        
        # Verify removal
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='cms_examroutine'")
        if cursor.fetchone():
            print("FATAL ERROR: cms_examroutine still exists! The drop failed.")
            sys.exit(1)
        else:
            print("VERIFICATION SUCCESS: cms_examroutine is gone.")
            
    except Exception as e:
        print(f"Database Error: {e}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        # Assuming Django will create it, but we can't drop tables from non-existent DB
        sys.exit(0)
        
    drop_tables_with_retry()
