from django.db import migrations, models


def forwards(apps, schema_editor):
    Course = apps.get_model('main', 'Course')
    Course.objects.filter(category='oil').update(category='certificate')
    Course.objects.filter(category='watercolor').update(category='certificate')
    Course.objects.filter(category='pencil').update(category='certificate')


def backwards(apps, schema_editor):
    Course = apps.get_model('main', 'Course')
    Course.objects.update(category='oil')


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0002_instructor'),
    ]

    operations = [
        migrations.RenameField(
            model_name='course',
            old_name='medium',
            new_name='category',
        ),
        migrations.AlterField(
            model_name='course',
            name='category',
            field=models.CharField(
                max_length=20,
                choices=[
                    ('masters', "Master's"),
                    ('bachelors', "Bachelor's"),
                    ('certificate', 'Certificate Course'),
                ],
            ),
        ),
        migrations.RunPython(forwards, backwards),
    ]
