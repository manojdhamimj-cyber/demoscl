import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from cms.models import Career

careers = Career.objects.all()
print(f"Total Careers: {len(careers)}")
for c in careers:
    print(f"- {c.title} (slug: {c.slug}, pub: {c.is_published})")

