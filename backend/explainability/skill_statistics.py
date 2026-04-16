# backend/explainability/skill_statistics.py

import pandas as pd
from collections import defaultdict


class SkillStatistics:

    def __init__(self, resume_dataset_path, skill_engine):

        self.resume_df = pd.read_csv(resume_dataset_path)
        self.resume_df.columns = (
            self.resume_df.columns.str.lower().str.strip()
        )

        self.skill_engine = skill_engine
        self.job_skill_frequency = {}

        self._build_statistics()

    def _build_statistics(self):

        print("🔄 Building skill frequency statistics...")

        job_skill_counts = defaultdict(lambda: defaultdict(int))
        job_counts = defaultdict(int)

        for _, row in self.resume_df.iterrows():

            job = str(row.get("job_name", "")).strip().lower()
            resume_text = str(row.get("resume_text", "")).strip()

            if not job or not resume_text:
                continue

            # Extract skills using your TF-IDF engine
            extracted_skills = self.skill_engine.extract_skills(
                resume_text, threshold=0.75
            )

            if not extracted_skills:
                continue

            job_counts[job] += 1

            for skill in extracted_skills:
                job_skill_counts[job][skill] += 1

        # Convert counts → percentages
        for job in job_skill_counts:
            total_resumes = job_counts[job]

            self.job_skill_frequency[job] = {
                skill: round((count / total_resumes) * 100, 2)
                for skill, count in job_skill_counts[job].items()
            }

        print("✅ Skill frequency statistics built successfully.")

    def get_skill_importance(self, job_title, skill):

        job_title = job_title.strip().lower()
        skill = skill.strip().lower()

        if job_title in self.job_skill_frequency:
            return self.job_skill_frequency[job_title].get(skill, 0)

        return 0