import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_job_portal.settings')
django.setup()

from core.models import User, CandidateProfile

# Create HR User
if not User.objects.filter(username='hr_admin').exists():
    User.objects.create_user('hr_admin', 'hr@example.com', 'admin123', role='HR')
    print("Created HR user")

# Create Candidate User
if not User.objects.filter(username='candidate1').exists():
    user = User.objects.create_user('candidate1', 'candidate@example.com', 'admin123', role='Candidate')
    CandidateProfile.objects.create(user=user)
    print("Created Candidate user")

print("Done")
