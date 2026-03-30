import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_job_portal.settings')
django.setup()

from core.models import User

# Make the existing test users staff members so they can log into the Django admin
hr_user = User.objects.filter(username='hr_admin').first()
if hr_user:
    hr_user.is_staff = True
    hr_user.is_superuser = True
    hr_user.save()
    print("Made hr_admin a superuser.")

cand_user = User.objects.filter(username='candidate1').first()
if cand_user:
    cand_user.is_staff = True
    cand_user.is_superuser = True
    cand_user.save()
    print("Made candidate1 a superuser.")

# Create a dedicated admin just in case
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Created dedicated 'admin' superuser.")
