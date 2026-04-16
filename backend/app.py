from fastapi import FastAPI, UploadFile, File, Form
import pandas as pd
from backend.explainability.skill_statistics import SkillStatistics
from backend.ocr.ocr_reader import read_pdf, read_image
from backend.ml.skill_similarity import SkillSimilarity
from backend.recommendation.skill_gap import compute_gap
from backend.recommendation.recommender import recommend

app = FastAPI()

# =========================
# LOAD DATASETS
# =========================

job_skills_df = pd.read_csv("backend/data/processed/job_skills_dataset_cleaned.csv")
courses_df = pd.read_csv("backend/data/processed/courses_dataset_cleaned.csv")
internships_df = pd.read_csv("backend/data/processed/internships_dataset_cleaned.csv")

skill_engine = SkillSimilarity(
    "backend/data/processed/job_skills_dataset_cleaned.csv"
)

skill_stats = SkillStatistics(
    "backend/data/processed/resume_dataset_cleaned.csv",
    skill_engine
)

# =========================
# ROUTES
# =========================

@app.get("/")
def home():
    return {"message": "AI Skill Gap System Running Successfully"}


@app.get("/jobs")
def get_jobs():
    return job_skills_df["job_name"].unique().tolist()


@app.post("/analyze")
async def analyze(file: UploadFile = File(...), job_title: str = Form(...)):

    # OCR
    if file.filename.endswith(".pdf"):
        text = read_pdf(file.file)
    else:
        text = read_image(file.file)

    # Extract resume skills
    resume_skills = skill_engine.extract_skills(text)

    # Retrieve required skills for selected job
    job_data = job_skills_df[
        job_skills_df["job_name"].str.lower() == job_title.lower()
    ]

    if job_data.empty:
        return {"error": "Selected job not found"}

    required_skills = str(job_data.iloc[0]["required_skills"]).split(",")

    matched, missing, gap = compute_gap(resume_skills, required_skills)

    recommendations = recommend(
        courses_df,
        internships_df,
        job_title,
        missing,
        required_skills,
        gap,
        skill_stats
    )

    return {
        "selected_job": job_title,
        "detected_resume_skills": resume_skills,
        "required_skills": required_skills,
        "matched_skills": list(matched),
        "missing_skills": list(missing),
        "gap_percentage": gap,
        "recommendations": recommendations
    }
