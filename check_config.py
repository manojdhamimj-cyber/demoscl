import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from cms.models import SiteConfig

config = SiteConfig.objects.first()
if config:
    print(f"Location 1 Name: {config.location_1_name}")
    print(f"Location 2 Name: {config.location_2_name}")
    print(f"Address 1: {config.address}")
    print(f"Address 2: {config.address_2}")
else:
    print("No SiteConfig found")
