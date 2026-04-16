import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.preprocessing.text_cleaner import clean_text


class SkillSimilarity:

    def __init__(self, job_skill_path):

        # Load job skills dataset
        self.df = pd.read_csv(job_skill_path)
        self.df.columns = self.df.columns.str.lower().str.strip()

        # Collect unique required skills
        skills = set()

        for s in self.df["required_skills"].dropna():
            for skill in str(s).split(","):
                cleaned = clean_text(skill.strip())
                if cleaned:
                    skills.add(cleaned)

        self.skills = list(skills)

        # TF-IDF trained ONLY on skill vocabulary
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 3))
        self.skill_vectors = self.vectorizer.fit_transform(self.skills)

    def extract_skills(self, resume_text, threshold=0.75):
        """
        Extract only skills actually present in resume
        using phrase-level TF-IDF + Cosine similarity
        """

        cleaned_resume = clean_text(resume_text)

        # Split resume into words
        words = cleaned_resume.split()

        # Generate phrase candidates (1 to 3 grams)
        phrases = []
        for n in range(1, 4):
            for i in range(len(words) - n + 1):
                phrase = " ".join(words[i:i+n])
                phrases.append(phrase)

        detected_skills = set()

        for phrase in phrases:

            # Transform phrase into TF-IDF vector
            phrase_vector = self.vectorizer.transform([phrase])

            # Compute cosine similarity with all skills
            similarities = cosine_similarity(phrase_vector, self.skill_vectors)[0]

            # Get highest similarity score
            max_index = np.argmax(similarities)
            max_score = similarities[max_index]

            # Accept only strong matches
            if max_score >= threshold:
                detected_skills.add(self.skills[max_index])

        return list(detected_skills)