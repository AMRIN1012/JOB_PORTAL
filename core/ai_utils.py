import os


def is_openai_available():
    """Returns True if the OpenAI package is installed and API key is configured."""
    try:
        import openai  # noqa: F401
    except ImportError:
        return False

    return bool(os.environ.get('OPENAI_API_KEY'))


def generate_resume_advice(candidate_skills: str, resume_text: str, job_title: str, job_company: str,
                           job_location: str, required_skills: str, job_description: str) -> str:
    """Generate a simple AI-based resume / profile improvement suggestion.

    This uses OpenAI's ChatCompletion API if available.
    """
    try:
        import openai
    except ImportError as e:
        raise RuntimeError(
            "The OpenAI SDK is not installed. Install it with `pip install openai` to enable AI features."
        ) from e

    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Set it in your environment to enable AI features."
        )

    # Using OpenAI >=1.0 interface (OpenAI Python 1.x+)
    from openai import OpenAI

    client = OpenAI(api_key=api_key)

    system_prompt = (
        "You are a friendly career coach. Provide clear, actionable advice for a job seeker. "
        "Do not add any markdown formatting—return plain text."
    )

    user_prompt = (
        "Candidate profile:\n"
        f"- Skills: {candidate_skills or '<none>'}\n"
        f"- Resume text (excerpt): {resume_text[:3000] or '<none>'}\n"
        f"\nJob posting:\n"
        f"- Title: {job_title}\n"
        f"- Company: {job_company}\n"
        f"- Location: {job_location}\n"
        f"- Required skills: {required_skills or '<none>'}\n"
        f"- Description: {job_description or '<none>'}\n"
        "\n\nProvide:\n"
        "1) Up to 5 bullet points of improvements the candidate can make to their resume/profile to better match the job.\n"
        "2) A suggested first paragraph for a cover letter that emphasizes the best match between candidate and job.\n"
        "Keep responses concise and actionable."
    )

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=450,
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()
