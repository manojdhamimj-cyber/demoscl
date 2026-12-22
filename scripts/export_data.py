import os
import sys
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def export_data():
    """
    Exports Django data to a JSON file for migration to production.
    Excludes content types and permissions to avoid conflicts.
    """
    output_file = BASE_DIR / "production_data_backup.json"
    
    print(f"Exporting data to {output_file}...")
    
    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        
        cmd = [
            sys.executable, "-X", "utf8", "manage.py", "dumpdata",
            "--exclude", "contenttypes",
            "--exclude", "auth.permission",
            "--indent", "2",
            "--output", str(output_file)
        ]
        
        subprocess.run(cmd, check=True, env=env)
        print(f"Data exported successfully to {output_file}")
        print("In production, run: python manage.py loaddata production_data_backup.json")
        
    except subprocess.CalledProcessError as e:
        print(f"Error exporting data: {e}")

if __name__ == "__main__":
    export_data()
