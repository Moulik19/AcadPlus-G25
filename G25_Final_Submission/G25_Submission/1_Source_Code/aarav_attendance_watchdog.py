"""
AcadPulse Module 2: 75% Attendance Debarment Watchdog
Author: Aarav Jain | Enrollment No: S26CSEU0795
Group: G25 | Course: 2026CSAE100 - Computational Thinking and Programming
Bennett University (2026-27)

Monitors university-mandated attendance cutoffs (default 75%), computing exact
safe skip limits when compliant and mandatory consecutive recovery lecture
streaks when below the debarment threshold.
"""

DEFAULT_THRESHOLD = 75.0


def attendance_percentage(course):
    """Calculate attendance percentage = (attended / conducted) * 100."""
    conducted = course["conducted"]
    if conducted <= 0:
        return 0.0
    return round((course["attended"] / conducted) * 100.0, 2)


def safe_skips(course, threshold=DEFAULT_THRESHOLD):
    """Compute maximum upcoming lectures that can be missed without falling below threshold.
    For the 75% rule: floor((4 * attended - 3 * conducted) / 3).
    """
    attended, conducted = course["attended"], course["conducted"]
    if conducted <= 0 or (attended / conducted * 100.0) < threshold:
        return 0
    if threshold == 75.0:
        return max(0, (4 * attended - 3 * conducted) // 3)
    skips = 0
    while skips < 500 and (attended / (conducted + skips + 1) * 100.0) >= threshold:
        skips += 1
    return skips


def recovery_streak(course, threshold=DEFAULT_THRESHOLD):
    """Compute consecutive lectures required without absence to restore threshold.
    For the 75% rule: (3 * conducted) - (4 * attended). Returns None if impossible.
    """
    attended, conducted = course["attended"], course["conducted"]
    if conducted <= 0 or (attended / conducted * 100.0) >= threshold:
        return 0
    if threshold >= 100.0:
        return None
    if threshold == 75.0:
        return max(0, (3 * conducted) - (4 * attended))
    needed = 0
    while (attended + needed) / (conducted + needed) * 100.0 < threshold:
        needed += 1
    return needed


def evaluate_attendance(course, threshold=DEFAULT_THRESHOLD):
    """Return (attendance_pct, status_tag, actionable_guidance)."""
    pct = attendance_percentage(course)
    if course["conducted"] == 0:
        return 0.0, "NO CLASSES", "No lectures conducted yet."
    if pct >= threshold:
        skips = safe_skips(course, threshold)
        return pct, "SAFE", f"Can safely skip up to {skips} upcoming lecture(s)."
    streak = recovery_streak(course, threshold)
    if streak is None:
        return pct, "CRITICAL: DEBARMENT DANGER", "100% threshold cannot be recovered."
    return pct, "CRITICAL: DEBARMENT DANGER", f"Must attend {streak} consecutive lecture(s) to hit {threshold:g}%."


if __name__ == "__main__":
    print("[Aarav Jain - Attendance Debarment Watchdog Demo]")
    for name, att, cond in [("2026CSAE100", 34, 40), ("2026CHEM103", 20, 30)]:
        pct, status, msg = evaluate_attendance({"attended": att, "conducted": cond}, 75.0)
        print(f"  {name}: {att}/{cond} ({pct}%) -> [{status}] {msg}")
