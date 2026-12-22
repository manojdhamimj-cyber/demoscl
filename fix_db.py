import sqlite3
import os

db_path = 'db.sqlite3'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE cms_studentresult ADD COLUMN gpa decimal(4, 2);")
        print("Successfully added gpa column.")
    except sqlite3.OperationalError as e:
        print(f"Error or already exists: {e}")
    
    conn.commit()
    conn.close()
else:
    print("Database file not found.")
