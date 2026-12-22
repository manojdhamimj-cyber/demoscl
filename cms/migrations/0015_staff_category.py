from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('cms', '0014_siteconfig_facebook_url_2_siteconfig_instagram_url_2_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='staff',
            name='category',
            field=models.CharField(
                choices=[('upto_10', 'Up to 10'), ('plus_2', '+2')],
                default='upto_10',
                help_text='Categorize staff into Up to 10 or +2 sections',
                max_length=20
            ),
        ),
        migrations.AddField(
            model_name='staff',
            name='order',
            field=models.PositiveIntegerField(
                default=100, 
                help_text='Lower rank numbers (e.g., 1, 2, 3) appear first'
            ),
        ),
    ]
