import re
import PyPDF2
import io

def extract_skills(skill_string):
    if not skill_string:
        return set()
    return {skill.strip().lower() for skill in re.split(r'[,|;]', skill_string) if skill.strip()}

def extract_text_from_resume(resume_file):
    if not resume_file:
        return ""
    
    text = ""
    try:
        # Check if it's a PDF
        if resume_file.name.lower().endswith('.pdf'):
            reader = PyPDF2.PdfReader(resume_file)
            for page in reader.pages:
                text += page.extract_text() + " "
        else:
            # Fallback for plain text or if another parser is added later
            # Default to reading as text if not PDF
            text = resume_file.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"Error extracting text from resume: {e}")
    
    return text.lower()


def analyze_resume_for_ats(resume_file, candidate_profile_skills, required_skills_str, job_description):
    required_skills = extract_skills(required_skills_str)
    
    if not required_skills:
        return 0.0, [], [], "No specific skills required for this job."

    # Extract text block from resume
    resume_text = extract_text_from_resume(resume_file)
    
    # Base candidate profile skills
    profile_skills = extract_skills(candidate_profile_skills)
    
    # We combine candidate profile skills + whatever keywords are found in the resume. 
    # To keep it simple, we just check if the required skill appears in the resume text OR the profile skills.
    
    matched_skills = []
    missing_skills = []
    
    for req_skill in required_skills:
        # Check if the required skill is either in the user's explicit profile skills,
        # or it is mentioned as a word/phrase in their uploaded resume.
        if req_skill in profile_skills or req_skill in resume_text:
            matched_skills.append(req_skill)
        else:
            missing_skills.append(req_skill)
            
    total_required = len(required_skills)
    match_count = len(matched_skills)
    
    score = (match_count / total_required) * 100
    score = round(score, 2)
    
    # Formulate suggestions
    suggestions = []
    if missing_skills:
        suggestions.append("You are missing key skills required for this job: " + ", ".join(missing_skills).title() + ".")
        suggestions.append("Consider updating your resume or profile to include these keywords if you have the experience.")
    
    # Analyze against job description generically
    job_desc_lower = job_description.lower()
    if 'leadership' in job_desc_lower and 'leadership' not in resume_text and 'leadership' not in profile_skills:
        suggestions.append("The job emphasizes leadership. Ensure your resume highlights instances where you led a team or project.")
    if 'agile' in job_desc_lower and 'agile' not in resume_text and 'agile' not in profile_skills:
        suggestions.append("Familiarize yourself with Agile methodologies, as it seems important for this role.")
        
    if not missing_skills:
        suggestions.append("Great job! Your resume and profile perfectly match the requested skills.")
        
    suggestions_text = " ".join(suggestions)
    
    return score, matched_skills, missing_skills, suggestions_text


