import os
import sys
import django
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from django.core.serializers import deserialize
from django.db import transaction, connection
from django.db.models.signals import post_save, pre_save, m2m_changed
from django.db.models.fields.files import FileField

# Mute all signals during data restoration (prevents notification spam and locks)
post_save.receivers = []
pre_save.receivers = []
m2m_changed.receivers = []

def restore_data():
    """
    Restores Django data from production_data_backup.json into target database (PostgreSQL/SQLite).
    Ignores missing media files on disk during DB record restoration for 100% database sync.
    """
    backup_file = BASE_DIR / "production_data_backup.json"
    
    if not backup_file.exists():
        print(f"Error: Backup file {backup_file} not found!")
        return
        
    print(f"Importing database objects from {backup_file}...")
    
    with open(backup_file, 'r', encoding='utf-8') as f:
        data_json = f.read()
        
    objects = list(deserialize('json', data_json, ignorenonexistent=True))
    total_count = len(objects)
    saved_count = 0
    
    for deserialized_obj in objects:
        obj = deserialized_obj.object
        model_cls = obj.__class__

        # 1. Try direct raw save
        try:
            with transaction.atomic():
                deserialized_obj.save(raw=True)
                saved_count += 1
                continue
        except Exception:
            pass

        # 2. Save via Django ORM update_or_create (ignoring missing local media file checks)
        try:
            with transaction.atomic():
                # Clean conflicting unique slugs if any
                if hasattr(obj, 'slug') and getattr(obj, 'slug'):
                    model_cls.objects.filter(slug=getattr(obj, 'slug')).exclude(pk=obj.pk).delete()

                field_dict = {}
                for field in obj._meta.fields:
                    if not field.primary_key:
                        val = getattr(obj, field.name)
                        # Handle file field string paths without trying to open non-existent disk files
                        if isinstance(field, FileField):
                            val = str(val) if val else ''
                        field_dict[field.name] = val
                
                model_cls.objects.update_or_create(pk=obj.pk, defaults=field_dict)
                saved_count += 1
        except Exception as e:
            print(f"Notice: Could not sync {model_cls.__name__} (ID: {obj.pk}): {e}")

    # Fix PostgreSQL primary key sequences if on PostgreSQL
    if connection.vendor == 'postgresql':
        print("Resetting PostgreSQL primary key sequences...")
        with connection.cursor() as cursor:
            seen_models = set()
            for deserialized_obj in objects:
                m_cls = deserialized_obj.object.__class__
                if m_cls not in seen_models:
                    seen_models.add(m_cls)
                    try:
                        tbl = m_cls._meta.db_table
                        cursor.execute(f"SELECT setval(pg_get_serial_sequence('{tbl}', 'id'), COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM \"{tbl}\";")
                    except Exception:
                        pass

    print(f"Data restored successfully! ({saved_count}/{total_count} objects synced).")

if __name__ == "__main__":
    restore_data()
