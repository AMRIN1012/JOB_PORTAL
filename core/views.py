from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import User, CandidateProfile, Job, Application, InterviewSchedule
from .forms import UserRegistrationForm, HRRegistrationForm, CandidateRegistrationForm, CandidateProfileForm, JobForm, UserUpdateForm, InterviewScheduleForm
from .utils import analyze_resume_for_ats, extract_skills, extract_text_from_resume
from .ai_utils import is_openai_available, generate_resume_advice

def custom_logout(request):
    auth_logout(request)
    return redirect('home')

def home(request):
    if request.user.is_authenticated:
        if request.user.role == 'HR':
            return redirect('hr_dashboard')
        return redirect('candidate_dashboard')
    query = request.GET.get('q')
    if query:
        jobs = Job.objects.filter(Q(title__icontains=query) | Q(required_skills__icontains=query) | Q(company__icontains=query))
    else:
        jobs = Job.objects.all().order_by('-created_at')[:10]
    return render(request, 'core/home.html', {'jobs': jobs, 'query': query})

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == 'Candidate':
                CandidateProfile.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'core/register.html', {'form': form})

def register_hr(request):
    if request.method == 'POST':
        form = HRRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your HR account has been created.")
            return redirect('hr_dashboard')
    else:
        form = HRRegistrationForm()
    return render(request, 'core/register_hr.html', {'form': form})

def register_candidate(request):
    if request.method == 'POST':
        form = CandidateRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            CandidateProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, "Welcome! Your Candidate account has been created.")
            return redirect('candidate_dashboard')
    else:
        form = CandidateRegistrationForm()
    return render(request, 'core/register_candidate.html', {'form': form})

@login_required
def candidate_dashboard(request):
    if request.user.role != 'Candidate':
        return redirect('home')
    recent_jobs = Job.objects.all().order_by('-created_at')[:5]
    # Get applications with scheduled interviews
    interview_apps = request.user.applications.filter(status='Interview').select_related('job')
    interview_data = []
    for app in interview_apps:
        try:
            schedule = app.interview_schedule
            interview_data.append({'application': app, 'schedule': schedule})
        except InterviewSchedule.DoesNotExist:
            pass
    return render(request, 'core/candidate_dashboard.html', {
        'recent_jobs': recent_jobs,
        'interview_data': interview_data,
    })

@login_required
def ai_assistant(request):
    if request.user.role != 'Candidate':
        return redirect('home')

    profile = request.user.candidate_profile
    jobs = Job.objects.all().order_by('-created_at')[:30]

    ai_available = is_openai_available()
    suggestions = None
    error = None
    selected_job = None

    if request.method == 'POST':
        job_id = request.POST.get('job_id')
        try:
            selected_job = Job.objects.get(pk=job_id)
            if not ai_available:
                raise RuntimeError(
                    "AI features are not available. Make sure `openai` is installed and `OPENAI_API_KEY` is set."
                )

            resume_text = ""
            if profile.resume:
                resume_text = extract_text_from_resume(profile.resume)

            suggestions = generate_resume_advice(
                candidate_skills=profile.skills,
                resume_text=resume_text,
                job_title=selected_job.title,
                job_company=selected_job.company,
                job_location=selected_job.location,
                required_skills=selected_job.required_skills,
                job_description=selected_job.description,
            )
        except Job.DoesNotExist:
            error = "Selected job was not found."
        except Exception as e:
            error = str(e)

    return render(request, 'core/ai_assistant.html', {
        'ai_available': ai_available,
        'suggestions': suggestions,
        'error': error,
        'jobs': jobs,
        'selected_job': selected_job,
    })

@login_required
def profile_update(request):
    if request.user.role != 'Candidate':
        return redirect('home')
    profile = request.user.candidate_profile
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = CandidateProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('candidate_dashboard')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = CandidateProfileForm(instance=profile)
    return render(request, 'core/profile_update.html', {'user_form': user_form, 'profile_form': profile_form})

@login_required
def job_search(request):
    query = request.GET.get('q')
    if query:
        jobs = Job.objects.filter(Q(title__icontains=query) | Q(required_skills__icontains=query) | Q(company__icontains=query))
    else:
        jobs = Job.objects.all()
    return render(request, 'core/job_search.html', {'jobs': jobs, 'query': query})

@login_required
def recommended_jobs(request):
    if request.user.role != 'Candidate':
        return redirect('home')
    profile = request.user.candidate_profile
    candidate_skills = profile.skills
    resume = profile.resume
    
    all_jobs = Job.objects.all()
    recommended = []
    for job in all_jobs:
        score, _, _, _ = analyze_resume_for_ats(resume, candidate_skills, job.required_skills, job.description)
        if score > 60:
            recommended.append({'job': job, 'score': score})
    
    # Sort by score descending
    recommended.sort(key=lambda x: x['score'], reverse=True)
    return render(request, 'core/recommended_jobs.html', {'recommended': recommended})

@login_required
def apply_job(request, pk):
    if request.user.role != 'Candidate':
        return redirect('home')
    job = get_object_or_404(Job, pk=pk)
    
    # Check if already applied
    if Application.objects.filter(candidate=request.user, job=job).exists():
        messages.warning(request, "You have already applied for this job.")
        return redirect('my_applications')
        
    profile = request.user.candidate_profile
    if not profile.resume:
        messages.error(request, "Please upload a resume in your Profile before applying to jobs.")
        return redirect('profile_update')
        
    score, matched_skills, missing_skills, suggestions = analyze_resume_for_ats(
        profile.resume, profile.skills, job.required_skills, job.description
    )
    
    Application.objects.create(
        candidate=request.user,
        job=job,
        match_score=score,
        matched_skills=",".join(matched_skills),
        missing_skills=",".join(missing_skills),
        suggestions=suggestions,
        status='Pending'
    )
    messages.success(request, f"Successfully applied to {job.title}. Passed ATS parsing.")
    
    # Optional Real-World Feature: Print email to console
    print(f"EMAIL NOTIFICATION: {request.user.username} applied for {job.title} at {job.company}.")
    
    return redirect('my_applications')

@login_required
def my_applications(request):
    if request.user.role != 'Candidate':
        return redirect('home')
    apps = request.user.applications.all().order_by('-applied_date')
    return render(request, 'core/my_applications.html', {'apps': apps})

@login_required
def hr_dashboard(request):
    if request.user.role != 'HR':
        return redirect('home')
    jobs = request.user.posted_jobs.all().order_by('-created_at')
    return render(request, 'core/hr_dashboard.html', {'jobs': jobs})

@login_required
def hr_profile_update(request):
    if request.user.role != 'HR':
        return redirect('home')
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        if user_form.is_valid():
            user_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('hr_dashboard')
    else:
        user_form = UserUpdateForm(instance=request.user)
    return render(request, 'core/hr_profile_update.html', {'user_form': user_form})

@login_required
def post_job(request):
    if request.user.role != 'HR':
        return redirect('home')
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            job.save()
            messages.success(request, "Job posted successfully.")
            return redirect('hr_dashboard')
    else:
        form = JobForm()
    return render(request, 'core/post_job.html', {'form': form})

@login_required
def view_applicants(request, pk):
    if request.user.role != 'HR':
        return redirect('home')
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    apps = job.applications.all().order_by('-match_score')
    return render(request, 'core/view_applicants.html', {'job': job, 'apps': apps})

@login_required
def update_application_status(request, pk):
    if request.user.role != 'HR':
        return redirect('home')
    app = get_object_or_404(Application, pk=pk, job__posted_by=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Application.STATUS_CHOICES):
            app.status = new_status
            app.save()
            messages.success(request, f"Status updated to {new_status}")
            # If Interview status selected, redirect to schedule interview page
            if new_status == 'Interview':
                return redirect('schedule_interview', pk=app.id)
    return redirect('view_applicants', pk=app.job.id)

@login_required
def schedule_interview(request, pk):
    if request.user.role != 'HR':
        return redirect('home')
    app = get_object_or_404(Application, pk=pk, job__posted_by=request.user)

    # Retrieve existing or create new instance
    try:
        existing = app.interview_schedule
    except InterviewSchedule.DoesNotExist:
        existing = None

    if request.method == 'POST':
        form = InterviewScheduleForm(request.POST, instance=existing)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.application = app
            schedule.save()
            messages.success(request, f"Interview scheduled for {app.candidate.username}.")
            print(f"INTERVIEW NOTIFICATION: Interview scheduled for {app.candidate.username} on {schedule.interview_date} at {schedule.interview_time}.")
            return redirect('view_applicants', pk=app.job.id)
    else:
        form = InterviewScheduleForm(instance=existing)

    return render(request, 'core/schedule_interview.html', {'form': form, 'app': app})
