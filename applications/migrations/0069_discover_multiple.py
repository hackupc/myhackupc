from django.db import migrations
import multiselectfield.db.fields


def clear_no_answer(apps, schema_editor):
    """The old default, 0 (False), means that the question was not answered."""
    model = apps.get_model("applications", "HackerApplication")
    model.objects.filter(discover="0").update(discover="")


def keep_first_answer(apps, schema_editor):
    """The old integer field only fits one answer, and 0 when there is none."""
    model = apps.get_model("applications", "HackerApplication")
    for pk, keys in model.objects.values_list("pk", "discover"):
        # keys is the parsed list of stored keys; write back a plain DB string.
        model.objects.filter(pk=pk).update(discover=keys[0] if keys else "0")


class Migration(migrations.Migration):

    dependencies = [
        ('applications', '0068_favourite_emoji'),
    ]

    operations = [
        migrations.AlterField(
            model_name='hackerapplication',
            name='discover',
            field=multiselectfield.db.fields.MultiSelectField(blank=True, choices=[(1, "HackUPC's social media"), (2, 'Through your university (social media, emails...)'), (3, 'Friends'), (4, 'Posters'), (5, 'Other hackathons'), (6, 'Online ads'), (7, 'Past editions'), (8, 'Other')], max_length=15),
        ),
        migrations.RunPython(clear_no_answer, keep_first_answer),
    ]
