from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, CandidateProfile, Job, InterviewSchedule

class UserRegistrationForm(UserCreationForm):
    ROLE_CHOICES = (
        ('Candidate', 'Candidate'),
        ('HR', 'HR'),
    )
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role']

class HRRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'HR'
        if commit:
            user.save()
        return user

class CandidateRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'Candidate'
        if commit:
            user.save()
        return user

class CandidateProfileForm(forms.ModelForm):
    class Meta:
        model = CandidateProfile
        fields = ['skills', 'experience', 'resume']
        widgets = {
            'skills': forms.TextInput(attrs={'placeholder': 'Python, Django, SQL'}),
        }

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'company', 'location', 'description', 'required_skills']
        widgets = {
            'required_skills': forms.TextInput(attrs={'placeholder': 'Python, Django, REST API'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class InterviewScheduleForm(forms.ModelForm):
    class Meta:
        model = InterviewSchedule
        fields = ['interview_date', 'interview_time', 'mode', 'instructions']
        widgets = {
            'interview_date': forms.DateInput(attrs={'type': 'date'}),
            'interview_time': forms.TimeInput(attrs={'type': 'time'}),
            'instructions': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Meeting link, address, or any special instructions...'}),
        }

