

#  AI Skill Gap Analyzer

###  NLP-Based Master’s Project

> An intelligent system that analyzes resumes using **Natural Language Processing (NLP)** to identify skill gaps and recommend **courses & internships** for career growth.

---

##  Overview

The **AI Skill Gap Analyzer** is an end-to-end system that helps students and job seekers understand:

*  What skills they already have
*  What skills they are missing
*  How far they are from their target job
*  How to bridge the gap effectively

Built using **NLP, Machine Learning**, this project was developed as part of a **Master’s academic project**.

---

##  Key Highlights

*  NLP-based resume analysis
*  Skill extraction using **TF-IDF + Cosine Similarity**
*  Explainable recommendations with industry insights
*  Course & internship suggestions
*  Interactive UI with real-time results
*  Supports PDF & Image resumes (OCR enabled)

---

##  System Architecture

```id="f91hx1"
User Resume → OCR → Text Cleaning → Skill Extraction (TF-IDF)
         → Skill Matching → Gap Analysis → Recommendations
```

---

##  Features

*  Resume parsing (PDF + Image)
*  NLP-based skill extraction
*  Skill gap calculation (%)
*  Course recommendations
*  Internship recommendations
*  Modern UI with Streamlit

---
## Requirements
* fastapi
* uvicorn
* pandas
* numpy
* scikit-learn
* nltk
* python-multipart
* PyPDF2
* pytesseract
* Pillow
* matplotlib
* seaborn
* streamlit
---
##  Tech Stack

| Layer    | Technology                               |
| -------- | ---------------------------------------- |
| Backend  | FastAPI                                  |
| Frontend | Streamlit                                |
| NLP      | NLTK                                     |
| ML       | Scikit-learn (TF-IDF, Cosine Similarity) |
| OCR      | Tesseract + PyPDF2                       |
| Data     | Pandas, Matplotlib                       |

---

##  Project Structure

```id="p2d7r8"
AI-Skill-Gap-System/
│
├── backend/
│   ├── app.py
│   ├── explainability/
│   ├── ml/
│   ├── ocr/
│   ├── preprocessing/
│   ├── recommendation/
│   └── data/
│
├── frontend/
│   └── app.py
│
└── README.md
```

---

##  Getting Started

###  Installation

```bash id="3i8c0f"
git clone https://github.com/anjalnapaulson/AI-Skill-Gap-System.git
cd AI-Skill-Gap-System
pip install -r requirements.txt
```

---

###  Setup

Install Tesseract OCR:

*  [https://github.com/tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract)

Update path in:

```python id="a3q8o2"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Download NLTK data:

```python id="7y7q3k"
import nltk
nltk.download('stopwords')
nltk.download('wordnet')
```

---

## Run the Project

###  Start Backend

```bash id="6g2l9z"
cd backend
uvicorn app:app --reload
```

###  Start Frontend

```bash id="c3y6y2"
cd frontend
streamlit run app.py
```

---

##  API Example

```json id="2m9g5s"
{
  "selected_job": "Data Scientist",
  "detected_resume_skills": ["python", "machine learning"],
  "missing_skills": ["deep learning", "nlp"],
  "gap_percentage": 50,
  "recommendations": [...]
}
```

---

##  Core Modules

*  **Skill Extraction** → TF-IDF + Cosine Similarity
*  **Skill Gap Engine** → Set-based comparison
*  **Recommendation Engine** → Courses + Internships
*  **OCR Module** → Resume text extraction

---

##  Datasets

Located in:

```id="0cbqvu"
backend/data/
```

Includes:

* Resume dataset
* Job skills dataset
* Courses dataset
* Internships dataset
* Job titles dataset

---

##  Future Scope

*  LLM integration (GPT-based recommendations)
*  Cloud deployment (AWS / Docker)
*  Real-time job market APIs
*  Vector databases (MongoDB, Pinecone, Weaviate)
*  Authentication system

---

##  Academic Context

> This project was developed as part of a **Master’s Degree Project**, focusing on:

* Natural Language Processing (NLP)
* Machine Learning


---

## ‍ Author

**AI Skill Gap Analyzer Project**
Master’s Project – NLP Domain

---

##  Show Your Support

If you found this project useful:

* Star this repository
* Fork it
* Share it

---

##  License

This project is intended for academic and research purposes.

---

