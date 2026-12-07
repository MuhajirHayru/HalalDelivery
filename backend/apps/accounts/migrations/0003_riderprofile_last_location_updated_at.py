from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_alter_user_role_auditlog'),
    ]

    operations = [
        migrations.AddField(
            model_name='riderprofile',
            name='last_location_updated_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
