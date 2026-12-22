from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cms', '0006_examroutine_resultbatch_alter_notice_published_date_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='studentresult',
            name='gpa',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=4, null=True),
        ),
    ]
