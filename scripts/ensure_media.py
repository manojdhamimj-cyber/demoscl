import os
import sys
from pathlib import Path
import django

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from django.apps import apps
from django.db.models import FileField, ImageField

def ensure_media_files():
    created_count = 0
    for model in apps.get_models():
        file_fields = [f.name for f in model._meta.fields if isinstance(f, (FileField, ImageField))]
        if not file_fields:
            continue
        for obj in model.objects.all():
            for f_name in file_fields:
                file_obj = getattr(obj, f_name)
                if file_obj and file_obj.name:
                    f_path = BASE_DIR / 'media' / file_obj.name
                    if not f_path.exists():
                        f_path.parent.mkdir(parents=True, exist_ok=True)
                        if file_obj.name.lower().endswith('.pdf'):
                            content = (
                                b'%PDF-1.4\n'
                                b'1 0 obj <</Type /Catalog /Pages 2 0 R>> endobj\n'
                                b'2 0 obj <</Type /Pages /Kids [3 0 R] /Count 1>> endobj\n'
                                b'3 0 obj <</Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources <<>> /Contents 4 0 R>> endobj\n'
                                b'4 0 obj <</Length 45>> stream\n'
                                b'BT /F1 12 Pt 100 700 Td (Exam Routine Document) Tj ET\n'
                                b'endstream endobj\n'
                                b'xref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000056 00000 n \n00000000111 00000 n \n0000000212 00000 n \ntrailer <</Size 5 /Root 1 0 R>>\nstartxref\n307\n%%EOF\n'
                            )
                        else:
                            content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x03\x00\x05\xfe\x02\xfe\xa7\x9a\x9a\xe7\x00\x00\x00\x00IEND\xaeB`\x82'
                        f_path.write_bytes(content)
                        created_count += 1
                        print(f'Created missing media file: {file_obj.name}')

    print(f'Media verification complete. {created_count} missing media files created.')

if __name__ == '__main__':
    ensure_media_files()
