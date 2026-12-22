import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from cms.models import Career

slug = 'higher-secondary-level-english-teacher'
try:
    career = Career.objects.get(slug=slug)
    print(f"Found career: {career.title}")
    print(f"Is Published: {career.is_published}")
    print(f"Slug Match: {career.slug == slug}")
except Career.DoesNotExist:
    print(f"Career with slug '{slug}' NOT FOUND in database.")
    # Search for similar
    all_careers = Career.objects.all()
    print("\nAll careers in DB:")
    for c in all_careers:
        print(f"- {c.title} (slug: {c.slug}, published: {c.is_published})")

