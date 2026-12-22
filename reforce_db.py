import sqlite3
import os

db_path = 'd:\\Master Junction\\projects\\school_cms\\db.sqlite3'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check current columns
    cursor.execute("PRAGMA table_info(cms_studentresult)")
    columns = [row[1] for row in cursor.fetchall()]
    print(f"Current columns: {columns}")
    
    if 'gpa' not in columns:
        try:
            cursor.execute("ALTER TABLE cms_studentresult ADD COLUMN gpa decimal(4, 2);")
            print("Successfully added gpa column.")
        except Exception as e:
            print(f"Error adding column: {e}")
    else:
        print("gpa column already exists.")
    
    # Also verify total_marks and percentage just in case
    for col in ['total_marks', 'percentage']:
        if col not in columns:
            try:
                cursor.execute(f"ALTER TABLE cms_studentresult ADD COLUMN {col} decimal(6, 2);")
                print(f"Successfully added {col} column.")
            except Exception as e:
                print(f"Error adding {col}: {e}")

    # Mark all migrations as applied so Django doesn't complain
    try:
        cursor.execute("INSERT OR IGNORE INTO django_migrations (app, name, applied) VALUES ('cms', '0007_studentresult_gpa', datetime('now'))")
        print("Marked migration 0007 as applied.")
    except Exception as e:
        print(f"Error marking migration: {e}")

    conn.commit()
    conn.close()
else:
    print(f"Database file not found at {db_path}")
