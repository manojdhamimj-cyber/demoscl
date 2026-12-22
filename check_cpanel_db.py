import os
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
import django
django.setup()

from django.db import connection
from django.contrib.auth.models import User

def check_database():
    print("==========================================")
    print("🔍 Checking PostgreSQL Database Connection...")
    print("==========================================")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), current_user, version();")
            db_info = cursor.fetchone()
            print(f"✅ Connected to Database: {db_info[0]}")
            print(f"✅ Connected as User:     {db_info[1]}")
            print(f"ℹ️  PostgreSQL Version:   {db_info[2][:40]}...")
            
            cursor.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema='public';")
            table_count = cursor.fetchone()[0]
            print(f"📊 Total Public Tables:   {table_count}")

            user_count = User.objects.count()
            print(f"👤 Total Admin/Users:    {user_count}")
            
            print("\n🎉 Database connection and data verification successful!")
            print("==========================================")

    except Exception as e:
        print(f"❌ Database connection failed: {e}")

if __name__ == '__main__':
    check_database()
