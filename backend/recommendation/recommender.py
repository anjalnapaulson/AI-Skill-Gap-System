import pandas as pd


def recommend(courses_df, internships_df, job_title,
              missing_skills, required_skills, current_gap,skill_stats):

    recommendations = []

    courses_df.columns = courses_df.columns.str.lower().str.strip()
    internships_df.columns = internships_df.columns.str.lower().str.strip()

    total_required = len(required_skills)

    if total_required == 0:
        skill_weight = 0
    else:
        skill_weight = round(100 / total_required, 2)

    # =========================
    # COURSE RECOMMENDATIONS
    # =========================

    added_courses = set()

    for skill in missing_skills:

        skill = skill.strip().lower()

        matches = courses_df[
            courses_df["skill_covered"]
            .astype(str)
            .str.lower()
            .str.contains(skill, na=False)
        ].copy()


        difficulty_order = ["beginner", "intermediate", "advanced"]
        matches["difficulty"] = matches["difficulty"].astype(str).str.lower()

        matches = matches.sort_values(
            by="difficulty",
            key=lambda x: x.map(
                {d: i for i, d in enumerate(difficulty_order)}
            )
        )

        count = 0

        for _, row in matches.iterrows():

            if count >= 2:
                break

            course_name = row.get("course_name")

            if pd.notna(course_name) and course_name not in added_courses:

                projected_gap = max(current_gap - skill_weight, 0)

                # Get frequency percentage
                frequency = skill_stats.get_skill_importance(job_title, skill)

                explanation = (
                    f"{skill.title()} is one of the essential skills required "
                    f"for the role of {job_title}.\n\n"
                )

                if frequency > 0:
                    explanation += (
                        f"📊 Industry Insight: {frequency}% of successful "
                        f"{job_title} resumes contain {skill.title()}.\n\n"
                    )

                explanation += (
                    f"Currently, this skill is missing in your profile, "
                    f"which contributes to your overall skill gap "
                    f"of {current_gap}%.\n\n"
                    f"The course '{course_name}' focuses on developing "
                    f"practical knowledge in {skill.title()}, helping you:\n"
                    f"• Strengthen technical expertise\n"
                    f"• Improve job-role alignment\n"
                    f"• Increase employability\n\n"
                    f"After completing this course, your projected skill gap "
                    f"may reduce significantly."
                )

                recommendations.append({
                    "type": "course",
                    "skill": skill,
                    "course_name": course_name,
                    "platform": row.get("platform"),
                    "difficulty": row.get("difficulty"),
                    "reason": explanation
                })

                added_courses.add(course_name)
                count += 1

    # =========================
    # INTERNSHIP RECOMMENDATION
    # =========================

    matches = internships_df[
        internships_df["job_role_target"]
        .astype(str)
        .str.lower() == job_title.lower()
    ]

    if not matches.empty:

        row = matches.iloc[0]

        internship_explanation = (
            f"The internship '{row.get('role')}' provides real-world exposure "
            f"relevant to the {job_title} role. It allows you to apply "
            f"important skills such as {', '.join(required_skills)} "
            f"in practical industry scenarios.\n\n"
            f"This hands-on experience strengthens technical competency, "
            f"improves confidence, and enhances your professional readiness "
            f"for full-time opportunities in {job_title}."
        )

        recommendations.append({
            "type": "internship",
            "role": row.get("role"),
            "mode": row.get("mode"),
            "reason": internship_explanation
        })

    return recommendations