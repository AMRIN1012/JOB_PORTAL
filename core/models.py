from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('Candidate', 'Candidate'),
        ('HR', 'HR'),
    )
    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default='Candidate')

    def __str__(self):
        return f"{self.username} ({self.role})"

class CandidateProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    skills = models.TextField(help_text="Comma-separated skills. E.g. Python, Django, SQL", blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    experience = models.PositiveIntegerField(default=0, help_text="Years of experience")

    def __str__(self):
        return f"Profile of {self.user.username}"

class Job(models.Model):
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    description = models.TextField()
    required_skills = models.TextField(help_text="Comma-separated required skills.")
    location = models.CharField(max_length=200)
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Application(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Shortlisted', 'Shortlisted'),
        ('Interview', 'Interview'),
        ('Rejected', 'Rejected'),
    )
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    match_score = models.FloatField(default=0.0)
    matched_skills = models.TextField(blank=True, null=True, help_text="Skills matched with job requirements")
    missing_skills = models.TextField(blank=True, null=True, help_text="Skills missing from candidate resume")
    suggestions = models.TextField(blank=True, null=True, help_text="Suggestions for improvement")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    applied_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.candidate.username} for {self.job.title}"

class InterviewSchedule(models.Model):
    MODE_CHOICES = (
        ('Online', 'Online'),
        ('Offline', 'Offline'),
    )
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='interview_schedule')
    interview_date = models.DateField()
    interview_time = models.TimeField()
    mode = models.CharField(max_length=10, choices=MODE_CHOICES, default='Online')
    instructions = models.TextField(blank=True, help_text="Meeting link, venue address, or other details")
    scheduled_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Interview for {self.application} on {self.interview_date}"
