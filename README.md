# Smart Job Portal with Skill Matching

A real-world Smart Job Portal web application built with Django, featuring Candidate and HR portals, resume uploads, and an intelligent skill-matching algorithm.

## Features Included
- **Role-based Access**: Custom User model supporting 'Candidate' and 'HR' roles.
- **Candidate Portal**: Registration, Dashboard, Profile Management (w/ Resume Upload), Job Search, Personalized Job Recommendations, Application Tracking.
- **HR Portal**: Dashboard, Post Jobs (with required skills), View Applicants, Skill Match Score View, Application Status Update (Pending, Shortlisted, Interview, Rejected).
- **Skill Matching Logic**: Analyzes candidate skills against job required skills to generate a dynamic Match Percentage (%) and recommend appropriate jobs.
- **Responsive UI**: Custom CSS variables, flexbox/grid layout, modern styling, without external UI frameworks (Vanilla HTML/CSS/JS).

## Folder Structure
```text
JOB_PORTAL/
├── venv/                       # Virtual environment
├── smart_job_portal/           # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── core/                       # Main application
│   ├── migrations/
│   ├── templates/core/         # HTML templates (base, auth, candidate, hr)
│   ├── admin.py                # Admin configuration
│   ├── forms.py                # Registration and Model forms
│   ├── models.py               # Database schema (User, Profile, Job, Application)
│   ├── urls.py                 # App URL routing
│   ├── utils.py                # Skill matching logic algorithm
│   └── views.py                # Business logic and views
├── db.sqlite3                  # SQLite Database
├── manage.py                   # Django management script
└── README.md
```

## Installation & Setup Instructions

1. **Open PowerShell / Terminal** in your preferred directory.
2. **Navigate to the Project Folder**:
   ```powershell
   cd d:\JOB_PORTAL
   ```
3. **Activate the Virtual Environment**:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   *(If you run into script execution policy errors, you can run: `Set-ExecutionPolicy Unrestricted -Scope CurrentUser`)*

4. **Install Requirements** (if not already installed):
   ```powershell
   pip install django pillow
   ```

   > 💡 To enable the new AI Assistant feature, also install the OpenAI SDK and set an API key:
   > ```powershell
   > pip install openai
   > setx OPENAI_API_KEY "your_api_key_here"
   > ```

5. **Apply Migrations** (already applied, but to be safe):
   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create a Superuser** (optional, for accessing `/admin/`):
   ```powershell
   python manage.py createsuperuser
   ```

7. **Run the Development Server**:
   ```powershell
   python manage.py runserver
   ```
   Access the app at `http://localhost:8000/`.

## Example Test Data Workflow

**(1) Setup HR Account & Post a Job:**
- Click **Register** on the homepage and select "HR" as the role.
- Once logged in, go to the **HR Dashboard** and click **Post New Job**.
- Create a job (e.g. Title: "Backend Developer", Skills required: "Python, Django, REST API, SQL").

**(2) Setup Candidate Account & Complete Profile:**
- Open an incognito window or log out. Click **Register** and select "Candidate".
- Once logged in, you will be prompted to update your profile.
- Enter your skills (e.g. "Python, Django, Data Analysis").
- Upload a dummy PDF resume.

**(3) Test Skill Matching & Apply:**
- Go to **Recommendations** in the candidate portal. You should see the "Backend Developer" job with a match score (e.g., 2 / 4 skills = 50% Match).
- Go to **Search Jobs** and Apply for the job.

**(4) HR Review & Status Update:**
- Log back in as the HR user.
- View applicants for the "Backend Developer" job.
- You will see the candidate's skills, the match progress bar, and their resume.
- Update their application status to "Shortlisted" or "Interview" and click **Update Status**.

Enjoy testing the platform! Let me know if you need any additional modules or adjustments.
