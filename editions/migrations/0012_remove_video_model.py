# Generated manually to remove Video model

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('editions', '0011_fix_external_url_null'),
    ]

    operations = [
        migrations.DeleteModel(
            name='Video',
        ),
    ]
