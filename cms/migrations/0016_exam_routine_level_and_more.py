from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('cms', '0015_staff_category'),
    ]

    operations = [
        migrations.AddField(
            model_name='examroutine',
            name='level',
            field=models.CharField(choices=[('ece', 'Early Childhood Education'), ('primary', 'Primary'), ('lower_secondary', 'Lower Secondary'), ('secondary', 'Secondary'), ('higher_secondary', 'Higher Secondary')], default='secondary', max_length=50),
        ),
        migrations.AlterField(
            model_name='course',
            name='level',
            field=models.CharField(choices=[('ece', 'Early Childhood Education'), ('primary', 'Primary'), ('lower_secondary', 'Lower Secondary'), ('secondary', 'Secondary'), ('higher_secondary', 'Higher Secondary')], default='primary', max_length=50),
        ),
        migrations.AlterField(
            model_name='resultbatch',
            name='level',
            field=models.CharField(choices=[('ece', 'Early Childhood Education'), ('primary', 'Primary'), ('lower_secondary', 'Lower Secondary'), ('secondary', 'Secondary'), ('higher_secondary', 'Higher Secondary'), ('bachelors', 'Bachelors'), ('masters', 'Masters')], default='secondary', max_length=50),
        ),
        migrations.AlterField(
            model_name='staff',
            name='category',
            field=models.CharField(choices=[('ece', 'Early Childhood Education'), ('primary', 'Primary'), ('lower_secondary', 'Lower Secondary'), ('secondary', 'Secondary'), ('higher_secondary', 'Higher Secondary'), ('plus_2', '+2'), ('admin', 'Administration'), ('support', 'Support Staff')], max_length=50, null=True, blank=True),
        ),
    ]
