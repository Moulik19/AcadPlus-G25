"""
AcadPulse Module 5: Main Execution Loop & Terminal Report Cards
Author: Aayush Kaushik | Enrollment No: S26CSEU0757
Group: G25 | Course: 2026CSAE100 - Computational Thinking and Programming
"""

from rishab_normalization import normalize_internal_marks, overall_normalized_average
from aarav_attendance_watchdog import DEFAULT_THRESHOLD, attendance_percentage, evaluate_attendance
from moulik_goal_seek import evaluate_all_grade_targets
from shourya_risk_classifier import classify_risk, rank_courses_by_risk


def make_bar(pct, width=20):
    filled = int(round(min(max(pct, 0.0), 100.0) / 100.0 * width))
    return "#" * filled + "." * (width - filled)


def print_diagnostic_card(name, course, threshold=DEFAULT_THRESHOLD):
    earned_wt, eval_wt, norm_pct = normalize_internal_marks(course)
    att_pct, att_status, att_msg = evaluate_attendance(course, threshold)
    badge, urgency = classify_risk(course, threshold)
    targets = evaluate_all_grade_targets(course, course.get("final_weight", 50.0), course.get("final_max", 100.0))

    print("\n" + "=" * 62)
    print(f"  ACADPULSE REPORT CARD | {name} ({course.get('credits', 4)} Credits)")
    print("=" * 62)
    print(f"  Risk Level : {badge}  [Urgency: {urgency}]")
    print(f"  Attendance : {course['attended']}/{course['conducted']} ({att_pct:.2f}%) -> {att_status}")
    print(f"  Guidance   : {att_msg}")
    print(f"  Internal   : {earned_wt:.2f}/{eval_wt:.2f} pts ({norm_pct:.2f}%) |{make_bar(norm_pct)}|")
    print("  End-Sem Goal-Seek Targets:")
    for t in targets:
        print(f"    * {t['grade_label']:<8} ({t['target_pct']:g}%): [{t['status']}] {t['advice']}")
    print("=" * 62)


def show_summary_radar(records):
    courses, threshold = records["courses"], records["threshold"]
    print(f"\n{'Course':<14}{'Norm Int%':>10}{'Attend%':>9}  Risk Classification")
    print("-" * 64)
    for name, c in courses.items():
        print(f"{name:<14}{normalize_internal_marks(c)[2]:>9.2f}%{attendance_percentage(c):>8.2f}%  {classify_risk(c, threshold)[0]}")
    print("-" * 64)
    print(f"Cohort Normalized Avg: {overall_normalized_average(records):.2f}%  (Cutoff: {threshold:g}%)")
    print("\nPriority Risk Radar:")
    for i, (name, badge, urg) in enumerate(rank_courses_by_risk(records), 1):
        print(f"  {i}. {name:<12} [{badge}] (Urgency {urg}) -> {evaluate_attendance(courses[name], threshold)[2]}")


def run_sample_tests():
    sample_records = {
        "threshold": 75.0,
        "courses": {
            "2026CSAE100": {
                "credits": 4, "attended": 34, "conducted": 40, "final_weight": 50.0, "final_max": 100.0,
                "components": [
                    {"name": "Quiz 1", "weight": 10.0, "scored": 8.5, "max_marks": 10.0},
                    {"name": "Lab", "weight": 15.0, "scored": 13.0, "max_marks": 15.0},
                    {"name": "Mid-Sem", "weight": 25.0, "scored": 20.0, "max_marks": 25.0},
                ],
            },
            "2026CHEM103": {
                "credits": 3, "attended": 20, "conducted": 30, "final_weight": 50.0, "final_max": 100.0,
                "components": [
                    {"name": "Quiz 1", "weight": 20.0, "scored": 6.0, "max_marks": 20.0},
                    {"name": "Mid-Sem", "weight": 30.0, "scored": 9.0, "max_marks": 30.0},
                ],
            },
        },
    }
    show_summary_radar(sample_records)
    for name, c in sample_records["courses"].items():
        print_diagnostic_card(name, c, sample_records["threshold"])


if __name__ == "__main__":
    run_sample_tests()
