import sqlite3
import os

db_path = 'db.sqlite3'
if not os.path.exists(db_path):
    print(f"Error: {db_path} not found.")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1. Add category column
try:
    cursor.execute("ALTER TABLE cms_staff ADD COLUMN category varchar(20) NOT NULL DEFAULT 'upto_10'")
    conn.commit()
    print("Column 'category' added to 'cms_staff'.")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("Column 'category' already exists.")
    else:
        print(f"Error adding category: {e}")

# 2. Add order column
try:
    cursor.execute("ALTER TABLE cms_staff ADD COLUMN 'order' integer unsigned NOT NULL DEFAULT 100")
    conn.commit()
    print("Column 'order' added to 'cms_staff'.")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("Column 'order' already exists.")
    else:
        print(f"Error adding order: {e}")

# 3. Mark migration as applied
try:
    cursor.execute("INSERT INTO django_migrations (app, name, applied) VALUES ('cms', '0015_staff_category', datetime('now'))")
    conn.commit()
    print("Migration '0015_staff_category' marked as applied.")
except sqlite3.IntegrityError:
    print("Migration '0015_staff_category' was already applied.")
except Exception as e:
    print(f"Error marking migration: {e}")

conn.close()
