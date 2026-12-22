
import os
import django
from django.db import connection

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
django.setup()

from cms.models import ExamRoutine, ResultBatch, StudentResult

def fix():
    print("Starting schema fix...")
    with connection.schema_editor() as schema_editor:
        # 1. Fix ExamRoutine
        table_name = ExamRoutine._meta.db_table
        with connection.cursor() as cursor:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            
            if 'description' not in columns:
                print("Adding description column to ExamRoutine...")
                field = ExamRoutine._meta.get_field('description')
                schema_editor.add_field(ExamRoutine, field)
            else:
                print("ExamRoutine already has description column.")

        # 2. Create ResultBatch
        existing_tables = connection.introspection.table_names()
        
        if ResultBatch._meta.db_table not in existing_tables:
             print("Creating ResultBatch table...")
             schema_editor.create_model(ResultBatch)
        else:
             print("ResultBatch table exists.")

        # 3. Create StudentResult
        if StudentResult._meta.db_table not in existing_tables:
             print("Creating StudentResult table...")
             schema_editor.create_model(StudentResult)
        else:
             print("StudentResult table exists.")
             
    print("Schema fix complete.")

if __name__ == "__main__":
    fix()
