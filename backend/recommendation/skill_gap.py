def compute_gap(resume_skills, required_skills):

    required = set([s.strip().lower() for s in required_skills])
    resume = set([s.strip().lower() for s in resume_skills])

    matched = required.intersection(resume)
    missing = required.difference(resume)

    if len(required) == 0:
        gap_percentage = 0
    else:
        gap_percentage = round((len(missing) / len(required)) * 100, 2)

    return matched, missing, gap_percentage