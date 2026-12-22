import subprocess
import time
import os

print("Current working directory:", os.getcwd())
with open('server_log.txt', 'w') as f:
    f.write("Starting server...\n")
    try:
        proc = subprocess.Popen(['venv\\Scripts\\python.exe', 'manage.py', 'runserver'], stdout=f, stderr=f)
        time.sleep(10)
        f.write(f"\nProcess ID: {proc.pid}\n")
    except Exception as e:
        f.write(f"Error: {e}\n")
