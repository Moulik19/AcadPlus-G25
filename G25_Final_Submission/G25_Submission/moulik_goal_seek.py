"""
AcadPulse Module 3: Target Grade Goal-Seek Engine
Author: Moulik Bhatnagar | Enrollment No: S26CSEU0724
Group: G25 | Course: 2026CSAE100 - Computational Thinking and Programming
Bennett University (2026-27)

Solves the reverse grade boundary equation to compute the exact End-Sem
examination marks and percentage required to achieve Pass (40%), Grade B (65%),
Grade A (80%), or any custom overall target percentage.
"""

from rishab_normalization import normalize_internal_marks

GRADE_TARGETS = [
    ("Pass", 40.0),
    ("Grade B", 65.0),
    ("Grade A", 80.0),
]


def goal_seek_final_exam(course, target_overall_pct, final_weight=50.0, final_max=100.0):
    """Solve remaining grade boundary equation for the End-Sem examination:
    Required Final Score % = ((Target Overall Score - Earned Internal Score) / Final Weight) * 100
    """
    earned_internal, _, _ = normalize_internal_marks(course)
    remaining_weight_needed = target_overall_pct - earned_internal

    if remaining_weight_needed <= 0:
        return {
            "target_pct": target_overall_pct,
            "required_pct": 0.0,
            "required_marks": 0.0,
            "final_max": final_max,
            "status": "SECURED",
            "advice": "Target grade already secured from internal assessments.",
        }

    if final_weight <= 0:
        return {
            "target_pct": target_overall_pct,
            "required_pct": None,
            "required_marks": None,
            "final_max": final_max,
            "status": "IMPOSSIBLE",
            "advice": "No remaining final exam weight available.",
        }

    req_pct = (remaining_weight_needed / final_weight) * 100.0
    req_marks = (req_pct / 100.0) * final_max

    if req_pct > 100.0:
        return {
            "target_pct": target_overall_pct,
            "required_pct": round(req_pct, 2),
            "required_marks": round(req_marks, 1),
            "final_max": final_max,
            "status": "IMPOSSIBLE",
            "advice": f"Mathematically impossible (needs {req_marks:.1f}/{final_max:g}); aim for next lower bracket.",
        }

    return {
        "target_pct": target_overall_pct,
        "required_pct": round(req_pct, 2),
        "required_marks": round(req_marks, 1),
        "final_max": final_max,
        "status": "ACHIEVABLE",
        "advice": f"Score at least {req_marks:.1f}/{final_max:g} ({req_pct:.1f}%) in End-Sem.",
    }


def evaluate_all_grade_targets(course, final_weight=50.0, final_max=100.0):
    """Compute goal-seek breakdown for Pass (40%), Grade B (65%), and Grade A (80%)."""
    results = []
    for label, pct in GRADE_TARGETS:
        res = goal_seek_final_exam(course, pct, final_weight, final_max)
        res["grade_label"] = label
        results.append(res)
    return results


if __name__ == "__main__":
    sample_course = {
        "components": [
            {"name": "Quiz 1", "weight": 10.0, "scored": 8.5, "max_marks": 10.0},
            {"name": "Lab Evaluation", "weight": 15.0, "scored": 13.0, "max_marks": 15.0},
            {"name": "Mid-Sem Exam", "weight": 25.0, "scored": 20.0, "max_marks": 25.0},
        ]
    }
    print("[Moulik Bhatnagar - Target Grade Goal-Seek Demo]")
    for t in evaluate_all_grade_targets(sample_course, final_weight=50.0, final_max=100.0):
        print(f"  {t['grade_label']:<8} ({t['target_pct']:g}%): [{t['status']}] {t['advice']}")
