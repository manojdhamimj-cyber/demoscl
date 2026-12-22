import sqlite3
import os

db_path = 'db.sqlite3'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check current columns in StudentResult
    cursor.execute("PRAGMA table_info(cms_studentresult)")
    columns = [row[1] for row in cursor.fetchall()]
    print(f"Existing columns: {columns}")
    
    # Add GPA if missing
    if 'gpa' not in columns:
        try:
            cursor.execute("ALTER TABLE cms_studentresult ADD COLUMN gpa decimal(4, 2);")
            print("Successfully added 'gpa' column.")
        except Exception as e:
            print(f"Error adding 'gpa': {e}")
            
    # Add other missing result fields if they disappeared
    for col in ['total_marks', 'percentage']:
        if col not in columns:
            try:
                cursor.execute(f"ALTER TABLE cms_studentresult ADD COLUMN {col} decimal(6, 2);")
                print(f"Successfully added '{col}' column.")
            except Exception as e:
                print(f"Error adding '{col}': {e}")

    # Explicitly mark migration as applied to stop Django's nagging
    try:
        # Check if migration record already exists
        cursor.execute("SELECT id FROM django_migrations WHERE app='cms' AND name='0007_studentresult_gpa'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO django_migrations (app, name, applied) VALUES ('cms', '0007_studentresult_gpa', CURRENT_TIMESTAMP)")
            print("Marked migration 0007 as applied in django_migrations.")
    except Exception as e:
        print(f"Migration management notice: {e}")

    conn.commit()
    conn.close()
    print("Database schema synchronization complete.")
else:
    print("db.sqlite3 not found in current directory.")
