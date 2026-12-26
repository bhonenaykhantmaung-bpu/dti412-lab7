import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def create_student_profiles(apps, schema_editor):
    CustomUser = apps.get_model(settings.AUTH_USER_MODEL.split('.')[0], settings.AUTH_USER_MODEL.split('.')[1])
    StudentProfile = apps.get_model('internships', 'StudentProfile')

    for user in CustomUser.objects.all():
        if StudentProfile.objects.filter(user_id=user.pk).exists():
            continue
        student_id = getattr(user, 'student_id', '') or f'STU-{user.pk}'
        suffix = 1
        base_student_id = student_id
        while StudentProfile.objects.filter(student_id=student_id).exists():
            student_id = f'{base_student_id}-{suffix}'
            suffix += 1
        StudentProfile.objects.create(
            user_id=user.pk,
            student_id=student_id,
            gpa='2.00',
            major='',
        )


def copy_request_student_ids(apps, schema_editor):
    InternshipRequest = apps.get_model('internships', 'InternshipRequest')
    for internship_request in InternshipRequest.objects.all():
        internship_request.legacy_student_id = internship_request.student_id
        internship_request.save(update_fields=['legacy_student_id'])


def assign_profile_students(apps, schema_editor):
    InternshipRequest = apps.get_model('internships', 'InternshipRequest')
    StudentProfile = apps.get_model('internships', 'StudentProfile')

    profiles_by_user = {
        profile.user_id: profile.pk
        for profile in StudentProfile.objects.all()
    }
    for internship_request in InternshipRequest.objects.all():
        internship_request.student_id = profiles_by_user.get(internship_request.legacy_student_id)
        internship_request.save(update_fields=['student'])


class Migration(migrations.Migration):

    dependencies = [
        ('internships', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='internshiprequest',
            name='company_name',
            field=models.CharField(max_length=150),
        ),
        migrations.AlterField(
            model_name='internshiprequest',
            name='status',
            field=models.CharField(
                choices=[('PENDING', 'Pending Approval'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected')],
                default='PENDING',
                max_length=20,
            ),
        ),
        migrations.CreateModel(
            name='StudentProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('student_id', models.CharField(max_length=20, unique=True)),
                ('gpa', models.DecimalField(decimal_places=2, max_digits=3)),
                ('major', models.CharField(max_length=100)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='student_profile', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.RunPython(create_student_profiles, migrations.RunPython.noop),
        migrations.AddField(
            model_name='internshiprequest',
            name='legacy_student_id',
            field=models.IntegerField(null=True),
        ),
        migrations.RunPython(copy_request_student_ids, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='internshiprequest',
            name='student',
        ),
        migrations.AddField(
            model_name='internshiprequest',
            name='student',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='internship_requests',
                to='internships.studentprofile',
            ),
        ),
        migrations.RunPython(assign_profile_students, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='internshiprequest',
            name='legacy_student_id',
        ),
        migrations.AlterField(
            model_name='internshiprequest',
            name='student',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='internship_requests',
                to='internships.studentprofile',
            ),
        ),
    ]
