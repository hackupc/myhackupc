from django.db import migrations, models

import applications.validators


def clear_lenny_faces(apps, schema_editor):
    apps.get_model("applications", "HackerApplication").objects.update(favourite_emoji="")


def restore_default_lenny_face(apps, schema_editor):
    # The original lenny faces are lost, go back to the old default.
    apps.get_model("applications", "HackerApplication").objects.update(favourite_emoji="-.-")


class Migration(migrations.Migration):

    dependencies = [
        ('applications', '0067_graduation_years_and_month'),
    ]

    operations = [
        migrations.RenameField(
            model_name='hackerapplication',
            old_name='lennyface',
            new_name='favourite_emoji',
        ),
        migrations.AlterField(
            model_name='hackerapplication',
            name='favourite_emoji',
            field=models.CharField(blank=True, default='', max_length=20, validators=[applications.validators.validate_emoji]),
        ),
        migrations.RunPython(clear_lenny_faces, restore_default_lenny_face),
    ]
