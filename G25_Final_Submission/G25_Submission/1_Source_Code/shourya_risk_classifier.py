"""
AcadPulse Module 4: Multi-Tier Early-Warning Risk Classifier
Author: Shourya Verma | Enrollment No: S26CSEU0744
Group: G25 | Course: 2026CSAE100 - Computational Thinking and Programming
Bennett University (2026-27)

Evaluates normalized internal scores and attendance compliance against a
deterministic priority matrix to flag courses under RED: DEBARMENT RISK,
RED: FAILING TRAJECTORY, AMBER: MODERATE DEFICIT, or GREEN: ON TRACK.
"""

from rishab_normalization import normalize_internal_marks
from aarav_attendance_watchdog import DEFAULT_THRESHOLD, evaluate_attendance

PASS_THRESHOLD = 40.0
MODERATE_THRESHOLD = 60.0


def classify_risk(course, threshold=DEFAULT_THRESHOLD):
    """Assign priority warning badge and numeric urgency index to a course."""
    att_pct, att_status, _ = evaluate_attendance(course, threshold)
    _, eval_wt, norm_pct = normalize_internal_marks(course)

    if att_status == "CRITICAL: DEBARMENT DANGER":
        badge = "RED: DEBARMENT RISK"
    elif eval_wt > 0 and norm_pct < PASS_THRESHOLD:
        badge = "RED: FAILING TRAJECTORY"
    elif eval_wt > 0 and norm_pct < MODERATE_THRESHOLD:
        badge = "AMBER: MODERATE DEFICIT"
    else:
        badge = "GREEN: ON TRACK"

    att_gap = max(0.0, threshold - att_pct) if course["conducted"] > 0 else 0.0
    marks_gap = max(0.0, MODERATE_THRESHOLD - norm_pct) if eval_wt > 0 else 0.0
    urgency = round(att_gap * 1.5 + marks_gap, 1)
    return badge, urgency


def rank_courses_by_risk(records):
    """Sort all courses from highest risk urgency to lowest."""
    threshold = records["threshold"]
    ranked = []
    for code, course in records["courses"].items():
        badge, urgency = classify_risk(course, threshold)
        ranked.append((code, badge, urgency))
    ranked.sort(key=lambda item: item[2], reverse=True)
    return ranked


if __name__ == "__main__":
    sample_records = {
        "threshold": 75.0,
        "courses": {
            "2026CSAE100": {
                "attended": 34, "conducted": 40,
                "components": [{"name": "Mid-Sem", "weight": 50.0, "scored": 41.5, "max_marks": 50.0}]
            },
            "2026CHEM103": {
                "attended": 20, "conducted": 30,
                "components": [{"name": "Mid-Sem", "weight": 50.0, "scored": 15.0, "max_marks": 50.0}]
            },
        },
    }
    print("[Shourya Verma - Early-Warning Risk Classifier Demo]")
    for pos, (code, badge, urgency) in enumerate(rank_courses_by_risk(sample_records), 1):
        print(f"  {pos}. {code} -> [{badge}] (Urgency Index: {urgency})")
