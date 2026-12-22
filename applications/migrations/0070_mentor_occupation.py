from django.db import migrations, models


def study_work_to_occupation(apps, schema_editor):
    model = apps.get_model("applications", "MentorApplication")
    model.objects.filter(study_work=True).update(occupation="STUDYING")
    model.objects.filter(study_work=False).update(occupation="WORKING")


def occupation_to_study_work(apps, schema_editor):
    model = apps.get_model("applications", "MentorApplication")
    model.objects.filter(occupation="WORKING").update(study_work=False)
    # The old field has no "both": keep the studies, as it asked for the degree.
    model.objects.exclude(occupation="WORKING").update(study_work=True)


class Migration(migrations.Migration):

    dependencies = [
        ('applications', '0069_discover_multiple'),
    ]

    operations = [
        migrations.AddField(
            model_name='mentorapplication',
            name='occupation',
            field=models.CharField(choices=[('WORKING', 'Working'), ('STUDYING', 'Studying'), ('BOTH', 'Both')], default='WORKING', max_length=10),
            preserve_default=False,
        ),
        migrations.RunPython(study_work_to_occupation, occupation_to_study_work),
        # Only needed to reverse: without a default, study_work can't be added back to existing rows.
        migrations.AlterField(
            model_name='mentorapplication',
            name='study_work',
            field=models.BooleanField(default=False),
        ),
        migrations.RemoveField(
            model_name='mentorapplication',
            name='study_work',
        ),
    ]
