from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('register/hr/', views.register_hr, name='register_hr'),
    path('register/candidate/', views.register_candidate, name='register_candidate'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    
    # Specific Role Logins for Custom Page / Redirect Next Parameters
    path('login/hr/', auth_views.LoginView.as_view(
        template_name='core/login.html', 
        extra_context={'role_login': 'HR'}
    ), name='login_hr'),
    path('login/candidate/', auth_views.LoginView.as_view(
        template_name='core/login.html', 
        extra_context={'role_login': 'Candidate'}
    ), name='login_candidate'),

    path('logout/', views.custom_logout, name='logout'),
    
    # Candidate routes
    path('candidate/dashboard/', views.candidate_dashboard, name='candidate_dashboard'),
    path('candidate/profile/', views.profile_update, name='profile_update'),
    path('candidate/jobs/search/', views.job_search, name='job_search'),
    path('candidate/jobs/recommended/', views.recommended_jobs, name='recommended_jobs'),
    path('candidate/job/<int:pk>/apply/', views.apply_job, name='apply_job'),
    path('candidate/applications/', views.my_applications, name='my_applications'),
    path('candidate/ai-assistant/', views.ai_assistant, name='ai_assistant'),
    
    # HR routes
    path('hr/dashboard/', views.hr_dashboard, name='hr_dashboard'),
    path('hr/profile/', views.hr_profile_update, name='hr_profile_update'),
    path('hr/job/post/', views.post_job, name='post_job'),
    path('hr/job/<int:pk>/applicants/', views.view_applicants, name='view_applicants'),
    path('hr/application/<int:pk>/update/', views.update_application_status, name='update_application_status'),
    path('hr/application/<int:pk>/schedule-interview/', views.schedule_interview, name='schedule_interview'),
]
