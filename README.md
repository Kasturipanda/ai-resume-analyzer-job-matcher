# AI Resume Analyzer & Job Matcher

An NLP-powered web application that compares a résumé with a job description and generates a match score, matched skills, missing skills and improvement suggestions.

## Features

- Upload a résumé in PDF format
- Extract résumé text automatically
- Compare résumé and job-description content
- Generate an overall match score
- Identify matched and missing skills
- Provide résumé improvement suggestions
- Save analysis history using SQLite
- Responsive Dark and Light modes

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- PyPDF
- Scikit-learn
- TF-IDF and Cosine Similarity

## How the Score Is Calculated

The overall score combines:

- 60% text similarity
- 40% required-skill coverage

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Kasturipanda/ai-resume-analyzer-job-matcher.git
```