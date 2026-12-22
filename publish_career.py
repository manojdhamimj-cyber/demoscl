import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from cms.models import Career

slug = 'higher-secondary-level-english-teacher'
try:
    career = Career.objects.get(slug=slug)
    print(f"Found career: {career.title}")
    if not career.is_published:
        career.is_published = True
        career.save()
        print("Updated career to published=True")
    else:
        print("Career was already published.")
except Career.DoesNotExist:
    print(f"Career with slug '{slug}' NOT FOUND.")
