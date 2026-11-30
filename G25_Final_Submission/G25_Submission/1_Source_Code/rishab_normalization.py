"""
AcadPulse Module 1: Internal Marks Normalization Engine
Author: Rishab Kumar | Enrollment No: S26CSEU0812
Group: G25 | Course: 2026CSAE100 - Computational Thinking and Programming
Bennett University (2026-27)

Converts heterogeneous continuous assessment components (quizzes, labs,
mid-sem exams) into syllabus-weighted earned points and a 0-100% normalized
internal performance index.
"""


def normalize_internal_marks(course):
    """Normalize heterogeneous assessments into syllabus-weighted scores.
    Pending components (scored is None) are excluded from evaluated weight.

    Returns:
        tuple: (earned_weight, evaluated_weight, normalized_pct)
    """
    earned_weight = 0.0
    evaluated_weight = 0.0
    for comp in course["components"]:
        if comp["scored"] is not None and comp["max_marks"] > 0:
            ratio = comp["scored"] / comp["max_marks"]
            earned_weight += ratio * comp["weight"]
            evaluated_weight += comp["weight"]
    normalized_pct = (earned_weight / evaluated_weight * 100.0) if evaluated_weight > 0 else 0.0
    return round(earned_weight, 2), round(evaluated_weight, 2), round(normalized_pct, 2)


def overall_normalized_average(records):
    """Compute the mean normalized internal percentage across all tracked courses."""
    if not records["courses"]:
        return 0.0
    pcts = [normalize_internal_marks(c)[2] for c in records["courses"].values()]
    return round(sum(pcts) / len(pcts), 2)


if __name__ == "__main__":
    sample_course = {
        "components": [
            {"name": "Quiz 1", "weight": 10.0, "scored": 8.5, "max_marks": 10.0},
            {"name": "Lab Evaluation", "weight": 15.0, "scored": 13.0, "max_marks": 15.0},
            {"name": "Mid-Sem Exam", "weight": 25.0, "scored": 20.0, "max_marks": 25.0},
        ]
    }
    earned, evaluated, pct = normalize_internal_marks(sample_course)
    print(f"[Rishab Kumar - Normalization Demo]")
    print(f"Earned Weight: {earned} / {evaluated} pts | Normalized Internal: {pct}%")
