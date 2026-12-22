import os
import sys

cwd = os.path.dirname(__file__)
if cwd not in sys.path:
    sys.path.insert(0, cwd)

# Ensure Phusion Passenger uses the correct Virtual Environment Python
INTERP = "/home/masterju/virtualenv/avn_app/3.11/bin/python"
if sys.executable != INTERP and os.path.exists(INTERP):
    os.execl(INTERP, INTERP, *sys.argv)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')

from project.wsgi import application
