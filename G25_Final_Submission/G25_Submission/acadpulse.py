"""
AcadPulse: Algorithmic Continuous Assessment Analyzer, Debarment Watchdog,
and Target Grade Goal-Seek Engine (Main Source Code)
Course: 2026CSAE100 - Computational Thinking and Programming | Group G25

Integrates all 5 team member modules with ../2_Data_Files:
  - rishab_normalization.py       (Rishab Kumar - S26CSEU0812)
  - aarav_attendance_watchdog.py  (Aarav Jain - S26CSEU0795)
  - moulik_goal_seek.py           (Moulik Bhatnagar - S26CSEU0724)
  - shourya_risk_classifier.py    (Shourya Verma - S26CSEU0744)
  - aayush_cli_reports.py         (Aayush Kaushik - S26CSEU0757)
"""

import csv
import os

from rishab_normalization import normalize_internal_marks, overall_normalized_average
from aarav_attendance_watchdog import DEFAULT_THRESHOLD, attendance_percentage, evaluate_attendance
from moulik_goal_seek import evaluate_all_grade_targets, goal_seek_final_exam
from shourya_risk_classifier import classify_risk, rank_courses_by_risk
from aayush_cli_reports import make_bar, print_diagnostic_card, show_summary_radar


def get_data_folder():
    """Locate 2_Data_Files automatically relative to this script."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.normpath(os.path.join(script_dir, "..", "2_Data_Files"))
    return data_dir if os.path.isdir(data_dir) else script_dir


def read_text(prompt):
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("  Error: this field cannot be empty.")


def read_number(prompt, minimum=0.0, maximum=None):
    while True:
        try:
            val = float(input(prompt).strip())
            if val < minimum or (maximum is not None and val > maximum):
                print(f"  Error: enter a value between {minimum:g} and {maximum if maximum is not None else 'inf'}.")
                continue
            return val
        except ValueError:
            print("  Error: please enter a valid number.")


def read_int(prompt, minimum=0, maximum=None):
    while True:
        try:
            val = int(input(prompt).strip())
            if val < minimum or (maximum is not None and val > maximum):
                print(f"  Error: enter a whole number >= {minimum}.")
                continue
            return val
        except ValueError:
            print("  Error: please enter a whole number.")


def load_records(folder=None):
    folder = folder or get_data_folder()
    records = {"threshold": DEFAULT_THRESHOLD, "courses": {}}
    set_p = os.path.join(folder, "settings.txt")
    att_p = os.path.join(folder, "attendance.csv")
    ass_p = os.path.join(folder, "assessments.csv")

    if os.path.exists(set_p):
        try:
            with open(set_p, encoding="utf-8") as f:
                for line in f:
                    if line.startswith("threshold="):
                        records["threshold"] = float(line.split("=", 1)[1].strip())
        except (OSError, ValueError):
            pass

    if os.path.exists(att_p):
        with open(att_p, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    name = row["course"].strip()
                    att, cond = int(row["attended"]), int(row["conducted"])
                    if name and 0 <= att <= cond:
                        records["courses"][name] = {
                            "credits": int(row.get("credits", 4)), "attended": att, "conducted": cond,
                            "final_weight": float(row.get("final_weight", 50.0)),
                            "final_max": float(row.get("final_max", 100.0)), "components": [],
                        }
                except (ValueError, KeyError):
                    pass

    if os.path.exists(ass_p):
        with open(ass_p, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    name = row["course"].strip()
                    if name in records["courses"]:
                        raw_s = row["scored"].strip()
                        scored = None if raw_s == "" else float(raw_s)
                        records["courses"][name]["components"].append({
                            "name": row["component"].strip(), "weight": float(row["weight"]),
                            "scored": scored, "max_marks": float(row["max_marks"]),
                        })
                except (ValueError, KeyError):
                    pass
    return records


def save_records(records, folder=None):
    folder = folder or get_data_folder()
    with open(os.path.join(folder, "attendance.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["course", "credits", "attended", "conducted", "final_weight", "final_max"])
        for n, c in records["courses"].items():
            w.writerow([n, c["credits"], c["attended"], c["conducted"], c.get("final_weight", 50.0), c.get("final_max", 100.0)])
    with open(os.path.join(folder, "assessments.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["course", "component", "weight", "scored", "max_marks"])
        for n, c in records["courses"].items():
            for comp in c["components"]:
                w.writerow([n, comp["name"], comp["weight"], "" if comp["scored"] is None else comp["scored"], comp["max_marks"]])
    with open(os.path.join(folder, "settings.txt"), "w", encoding="utf-8") as f:
        f.write(f"threshold={records['threshold']}\n")


def display_full_analysis(records):
    """Immediately display full AcadPulse output from loaded CSV data."""
    if not records["courses"]:
        print("\nNo course data found in 2_Data_Files.")
        return
    print("\n" + "#" * 64)
    print("  ACADPULSE LIVE ANALYSIS REPORT (LOADED FROM 2_Data_Files)")
    print("#" * 64)
    show_summary_radar(records)
    for name, course in records["courses"].items():
        print_diagnostic_card(name, course, records["threshold"])


def add_course(records):
    name = read_text("Course code / name: ")
    credits = read_int("  Credit hours: ", 1, 10)
    conducted = read_int("  Total classes conducted: ", 0)
    attended = read_int("  Classes attended: ", 0, conducted)
    count = read_int("  Number of assessment components: ", 0, 20)
    comps = []
    for _ in range(count):
        cname = read_text("  Component name: ")
        wt = read_number("    Syllabus weight %: ", 0.1, 100)
        mx = read_number("    Max marks: ", 0.1)
        sc = read_number("    Marks scored: ", 0, mx)
        comps.append({"name": cname, "weight": wt, "scored": sc, "max_marks": mx})
    records["courses"][name] = {
        "credits": credits, "attended": attended, "conducted": conducted,
        "final_weight": 50.0, "final_max": 100.0, "components": comps,
    }
    print_diagnostic_card(name, records["courses"][name], records["threshold"])


def main(folder=None):
    data_folder = folder or get_data_folder()
    records = load_records(data_folder)

    # Immediately show complete data-driven analysis on run
    display_full_analysis(records)

    # Interactive options for live demo / viva
    while True:
        print("\n[Options] 1. Add course  |  2. Re-run full analysis  |  3. Set cutoff  |  4. Exit")
        try:
            ch = input("Enter choice (1-4): ").strip()
        except EOFError:
            break
        if ch == "1":
            add_course(records)
            save_records(records, data_folder)
        elif ch == "2":
            display_full_analysis(records)
        elif ch == "3":
            records["threshold"] = read_number("New attendance cutoff (0-100): ", 0, 100)
            save_records(records, data_folder)
            display_full_analysis(records)
        elif ch == "4":
            save_records(records, data_folder)
            print("All data saved to 2_Data_Files. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1 to 4.")


if __name__ == "__main__":
    main()
