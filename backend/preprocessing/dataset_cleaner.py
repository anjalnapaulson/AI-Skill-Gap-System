import os
import pandas as pd
import matplotlib.pyplot as plt

RAW_FOLDER = "backend/data/rawdatasets"
OUTPUT_FOLDER = "backend/data/processed"
VIS_FOLDER = os.path.join(OUTPUT_FOLDER, "visualizations")

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(VIS_FOLDER, exist_ok=True)


def clean_and_visualize(file_name, critical_cols):

    print(f"\nProcessing {file_name}...")

    df = pd.read_excel(os.path.join(RAW_FOLDER, file_name))

    # ------------------------
    # STANDARDIZE COLUMNS
    # ------------------------
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    original_shape = df.shape
    null_before = df.isnull().sum().sum()
    dup_before = df.duplicated().sum()

    # ------------------------
    # BASIC CLEANING
    # ------------------------

    # Remove completely empty rows
    df.dropna(how="all", inplace=True)

    # Replace empty strings with NaN
    df.replace(r'^\s*$', pd.NA, regex=True, inplace=True)

    # Remove duplicates
    df.drop_duplicates(inplace=True)

    # Remove rows missing critical columns
    df.dropna(subset=critical_cols, inplace=True)

    # ------------------------
    # DATASET SPECIFIC CLEANING
    # ------------------------

    # Courses dataset → split skills
    if file_name == "courses_dataset.xlsx" and "skill_covered" in df.columns:
        df["skill_covered"] = (
            df["skill_covered"]
            .astype(str)
            .str.lower()
        )

        df = df.assign(
            skill_covered=df["skill_covered"].str.split(",")
        ).explode("skill_covered")

        df["skill_covered"] = df["skill_covered"].str.strip()

    # Job skills dataset
    if file_name == "job_skills_dataset.xlsx" and "required_skills" in df.columns:
        df["required_skills"] = (
            df["required_skills"]
            .astype(str)
            .str.lower()
            .str.strip()
        )

    # Resume dataset
    if "resume_text" in df.columns:
        df["resume_text"] = df["resume_text"].astype(str).str.strip()

    # Normalize job names
    if "job_name" in df.columns:
        df["job_name"] = df["job_name"].astype(str).str.strip()

    if "job_role_target" in df.columns:
        df["job_role_target"] = df["job_role_target"].astype(str).str.strip()

    df.reset_index(drop=True, inplace=True)

    null_after = df.isnull().sum().sum()
    dup_after = df.duplicated().sum()

    print(f"Before Shape: {original_shape}")
    print(f"After Shape: {df.shape}")
    print(f"Null Before: {null_before} | Null After: {null_after}")
    print(f"Dup Before: {dup_before} | Dup After: {dup_after}")

    # ------------------------
    # SAVE CLEANED DATASET
    # ------------------------
    output_name = file_name.replace(".xlsx", "_cleaned.csv")
    df.to_csv(os.path.join(OUTPUT_FOLDER, output_name), index=False)

    # ------------------------
    # VISUALIZATIONS
    # ------------------------

    # Null comparison
    plt.figure()
    plt.bar(["Null Before", "Null After"], [null_before, null_after])
    plt.title(f"{file_name} - Null Comparison")
    plt.savefig(os.path.join(VIS_FOLDER, f"{file_name}_null.png"))
    plt.close()

    # Duplicate comparison
    plt.figure()
    plt.bar(["Dup Before", "Dup After"], [dup_before, dup_after])
    plt.title(f"{file_name} - Duplicate Comparison")
    plt.savefig(os.path.join(VIS_FOLDER, f"{file_name}_duplicate.png"))
    plt.close()

    # Job distribution
    if "job_name" in df.columns:
        plt.figure(figsize=(8, 4))
        df["job_name"].value_counts().head(10).plot(kind="bar")
        plt.title(f"{file_name} - Job Distribution")
        plt.tight_layout()
        plt.savefig(os.path.join(VIS_FOLDER, f"{file_name}_job_distribution.png"))
        plt.close()

    # Skill distribution (courses)
    if "skill_covered" in df.columns:
        plt.figure(figsize=(8, 4))
        df["skill_covered"].value_counts().head(10).plot(kind="bar")
        plt.title(f"{file_name} - Top Skills Covered")
        plt.tight_layout()
        plt.savefig(os.path.join(VIS_FOLDER, f"{file_name}_skills_distribution.png"))
        plt.close()

    print(f"✅ {file_name} cleaned and visualized successfully.")


def preprocess_all():

    clean_and_visualize("resume_dataset.xlsx", ["resume_text"])
    clean_and_visualize("job_skills_dataset.xlsx", ["job_name", "required_skills"])
    clean_and_visualize("job_titles_dataset.xlsx", ["job_name"])
    clean_and_visualize("courses_dataset.xlsx", ["course_name", "skill_covered"])
    clean_and_visualize("internships_dataset.xlsx", ["role", "job_role_target"])

    print("\n🎯 All datasets processed successfully with cleaning + visualization.")


if __name__ == "__main__":
    preprocess_all()
