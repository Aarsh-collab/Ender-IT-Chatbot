import fitz  # PyMuPDF
import os

STATIC_JOBS_PATH = os.path.join(os.path.dirname(__file__), "..", "static", "current_jobs.pdf")
STATIC_JOBS_PATH = os.path.abspath(STATIC_JOBS_PATH)

def load_job_descriptions():
    """
    Loads job descriptions from the static/current_jobs.pdf file.
    Returns a list of strings (one per job).
    """

    if not os.path.exists(STATIC_JOBS_PATH):
        return []

    text_content = ""

    with fitz.open(STATIC_JOBS_PATH) as doc:
        for page in doc:
            text_content += page.get_text()

    # Split jobs by double newlines or bullet points if needed
    jobs = [section.strip() for section in text_content.split("\n\n") if section.strip()]

    return jobs
