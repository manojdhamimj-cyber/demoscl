
import sqlite3
import os

db_path = 'db.sqlite3'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

def check_table(table_name):
    print(f"Checking table: {table_name}")
    try:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        if not columns:
            print(f"  Table {table_name} DOES NOT EXIST.")
        else:
            print(f"  Table {table_name} exists with columns:")
            for col in columns:
                print(f"    - {col[1]} ({col[2]})")
    except Exception as e:
        print(f"  Error checking {table_name}: {e}")

check_table('cms_examroutine')
check_table('cms_resultbatch')
check_table('cms_studentresult')

conn.close()
