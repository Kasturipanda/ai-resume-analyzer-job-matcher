import os
import re
import sqlite3
import uuid

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from werkzeug.utils import secure_filename


# =========================
# APPLICATION CONFIGURATION
# =========================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "resume-analyzer-development-secret"
)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

UPLOAD_FOLDER = os.environ.get(
    "UPLOAD_FOLDER",
    os.path.join(BASE_DIR, "uploads")
)

DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(BASE_DIR, "resume_analyzer.db")
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =========================
# SUPPORTED SKILLS
# =========================

SKILLS = {
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Flask": ["flask"],
    "Django": ["django"],
    "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "SQLite": ["sqlite"],
    "MongoDB": ["mongodb"],
    "Git": ["git"],
    "GitHub": ["github"],
    "REST API": [
        "rest api",
        "restful api",
        "restful services"
    ],
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "NLP": [
        "nlp",
        "natural language processing"
    ],
    "Computer Vision": ["computer vision"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Scikit-learn": [
        "scikit-learn",
        "sklearn"
    ],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "AWS": [
        "aws",
        "amazon web services"
    ],
    "Docker": ["docker"],
    "Data Structures": [
        "data structures",
        "dsa"
    ],
    "OOP": [
        "oop",
        "object-oriented programming",
        "object oriented programming"
    ],
    "Communication": [
        "communication",
        "communication skills"
    ],
    "Problem Solving": [
        "problem solving",
        "problem-solving"
    ],
}


# =========================
# DATABASE FUNCTIONS
# =========================

def initialize_database():
    connection = sqlite3.connect(DATABASE)

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_name TEXT NOT NULL,
            job_title TEXT NOT NULL,
            match_score REAL NOT NULL,
            matched_skills TEXT,
            missing_skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()
    connection.close()


def save_analysis(
    resume_name,
    job_title,
    match_score,
    matched_skills,
    missing_skills
):
    connection = sqlite3.connect(DATABASE)

    connection.execute(
        """
        INSERT INTO analyses (
            resume_name,
            job_title,
            match_score,
            matched_skills,
            missing_skills
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            resume_name,
            job_title,
            match_score,
            ", ".join(sorted(matched_skills)),
            ", ".join(sorted(missing_skills)),
        ),
    )

    connection.commit()
    connection.close()


# =========================
# PDF AND SKILL FUNCTIONS
# =========================

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() == "pdf"
    )


def extract_pdf_text(pdf_path):
    reader = PdfReader(pdf_path)
    extracted_text = []

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            extracted_text.append(page_text)

    return " ".join(extracted_text)


def contains_skill(text, aliases):
    normalized_text = text.lower()

    for alias in aliases:
        pattern = (
            r"(?<!\w)"
            + re.escape(alias.lower())
            + r"(?!\w)"
        )

        if re.search(pattern, normalized_text):
            return True

    return False


def extract_skills(text):
    detected_skills = set()

    for skill_name, aliases in SKILLS.items():
        if contains_skill(text, aliases):
            detected_skills.add(skill_name)

    return detected_skills


# =========================
# MATCHING FUNCTIONS
# =========================

def calculate_text_similarity(
    resume_text,
    job_description
):
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        vectors = vectorizer.fit_transform(
            [resume_text, job_description]
        )

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return round(similarity * 100, 2)

    except ValueError:
        return 0.0


def calculate_final_score(
    text_similarity,
    matched_skills,
    required_skills
):
    if not required_skills:
        return round(text_similarity, 2)

    skill_score = (
        len(matched_skills)
        / len(required_skills)
    ) * 100

    final_score = (
        text_similarity * 0.60
        + skill_score * 0.40
    )

    return round(final_score, 2)


def create_suggestions(
    score,
    resume_text,
    missing_skills,
    required_skills
):
    suggestions = []

    if missing_skills:
        skills_text = ", ".join(
            sorted(missing_skills)[:8]
        )

        suggestions.append(
            "Consider adding these relevant skills "
            "if you genuinely have them: "
            f"{skills_text}."
        )

    if score < 40:
        suggestions.append(
            "Tailor your professional summary and "
            "project descriptions to the job requirements."
        )

    elif score < 70:
        suggestions.append(
            "Use more job-specific keywords naturally "
            "throughout your résumé."
        )

    else:
        suggestions.append(
            "Your résumé matches this job well. "
            "Review it for clarity and formatting "
            "before applying."
        )

    if not re.search(
        r"\d+%|\d+\+",
        resume_text
    ):
        suggestions.append(
            "Add measurable achievements, such as "
            "percentages, numbers, users served "
            "or time saved."
        )

    if len(resume_text.split()) < 150:
        suggestions.append(
            "Add more details about your projects, "
            "responsibilities and technical achievements."
        )

    if not required_skills:
        suggestions.append(
            "The job description contains few recognizable "
            "technical skills. Add a more detailed job "
            "description for better results."
        )

    return suggestions


# Initialize the database when Flask or Gunicorn loads the app.
initialize_database()


# =========================
# APPLICATION ROUTES
# =========================

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    resume_file = request.files.get("resume")

    job_title = request.form.get(
        "job_title",
        ""
    ).strip()

    job_description = request.form.get(
        "job_description",
        ""
    ).strip()

    if not resume_file or not resume_file.filename:
        flash("Please upload your résumé PDF.")
        return redirect(url_for("index"))

    if not allowed_file(resume_file.filename):
        flash("Only PDF files are supported.")
        return redirect(url_for("index"))

    if not job_title:
        flash("Please enter the job title.")
        return redirect(url_for("index"))

    if len(job_description) < 30:
        flash(
            "Please enter a more detailed "
            "job description."
        )
        return redirect(url_for("index"))

    original_filename = secure_filename(
        resume_file.filename
    )

    if not original_filename:
        original_filename = "resume.pdf"

    unique_filename = (
        f"{uuid.uuid4().hex}_{original_filename}"
    )

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        unique_filename
    )

    resume_file.save(file_path)

    try:
        resume_text = extract_pdf_text(file_path)

        if not resume_text.strip():
            flash(
                "Text could not be extracted from this PDF. "
                "Please upload a text-based PDF."
            )
            return redirect(url_for("index"))

        resume_skills = extract_skills(
            resume_text
        )

        required_skills = extract_skills(
            job_description
        )

        matched_skills = resume_skills.intersection(
            required_skills
        )

        missing_skills = required_skills.difference(
            resume_skills
        )

        text_similarity = calculate_text_similarity(
            resume_text,
            job_description
        )

        final_score = calculate_final_score(
            text_similarity,
            matched_skills,
            required_skills
        )

        suggestions = create_suggestions(
            final_score,
            resume_text,
            missing_skills,
            required_skills
        )

        save_analysis(
            original_filename,
            job_title,
            final_score,
            matched_skills,
            missing_skills
        )

        return render_template(
            "results.html",
            job_title=job_title,
            resume_name=original_filename,
            match_score=final_score,
            text_similarity=text_similarity,
            matched_skills=sorted(matched_skills),
            missing_skills=sorted(missing_skills),
            suggestions=suggestions,
        )

    except Exception:
        app.logger.exception(
            "Résumé analysis failed."
        )

        flash(
            "The résumé could not be analyzed. "
            "Please try another PDF."
        )

        return redirect(url_for("index"))

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@app.route("/history")
def history():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    analyses = connection.execute(
        """
        SELECT *
        FROM analyses
        ORDER BY created_at DESC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "history.html",
        analyses=analyses
    )


# =========================
# ERROR HANDLERS
# =========================

@app.errorhandler(413)
def file_too_large(error):
    flash(
        "The PDF is too large. "
        "Maximum file size is 5 MB."
    )

    return redirect(url_for("index"))


# =========================
# LOCAL DEVELOPMENT SERVER
# =========================

if __name__ == "__main__":
    port = int(
        os.environ.get("PORT", 5000)
    )

    app.run(
        host="0.0.0.0",
        port=port,
        debug=os.environ.get("FLASK_DEBUG") == "1"
    )