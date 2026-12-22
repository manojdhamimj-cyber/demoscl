
from django.db import connection

def drop_tables():
    print("Starting database cleanup via Django connection...")
    with connection.cursor() as cursor:
        tables = ['cms_studentresult', 'cms_resultbatch', 'cms_examroutine']
        for table in tables:
            try:
                # SQLite specific check for table existence to avoid error if missing
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}';")
                if cursor.fetchone():
                    print(f"Dropping table: {table}")
                    cursor.execute(f"DROP TABLE {table}")
                else:
                    print(f"Table {table} does not exist.")
            except Exception as e:
                print(f"Error dropping {table}: {e}")
    print("Cleanup complete.")

drop_tables()
