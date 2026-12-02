"""Simple recommendations only for indicators that exist in the dataset."""
def recommendations(values):
    tips = []
    def number(name):
        try: return float(values[name])
        except (KeyError, TypeError, ValueError): return None
    attendance = number("attendance_rate")
    if attendance is not None and attendance < 75:
        tips.append(f"Attendance is {attendance:g}%. Review attendance barriers and agree on a practical support plan.")
    assignments = number("assignments_submitted_rate")
    if assignments is not None and assignments < 75:
        tips.append(f"Assignment submission is {assignments:g}%. Break upcoming work into smaller milestones and track due dates.")
    passed, enrolled = number("units_passed"), number("units_enrolled")
    failed = number("units_failed")
    if failed is not None and failed > 0:
        tips.append(f"{failed:g} unit(s) are recorded as failed. Review those subjects and discuss tutoring or a retake plan.")
    if passed is not None and enrolled and passed / enrolled < .7:
        tips.append("Fewer than 70% of enrolled units are recorded as passed. Review course progress with an academic adviser.")
    deadlines = number("missed_deadlines")
    if deadlines is not None and deadlines >= 3:
        tips.append(f"{deadlines:g} missed deadlines are recorded. Set interim reminders and check in before the next due date.")
    hours = number("weekly_work_hours")
    if hours is not None and hours >= 20:
        tips.append(f"The record shows {hours:g} work hours per week. Discuss workload balance and study time if the student wants support.")
    stress = number("stress_level")
    if stress is not None and stress >= 8:
        tips.append("The recorded stress score is high. Offer a confidential check-in and share available wellbeing support options.")
    sleep = number("sleep_hours")
    if sleep is not None and sleep < 6:
        tips.append(f"The record shows about {sleep:g} hours of sleep. If the student raises fatigue, discuss practical wellbeing support.")
    if len(tips) >= 2:
        tips.append("Several indicators may need support; consider a meeting with an academic mentor.")
    return list(dict.fromkeys(tips)) or ["No rule-based concerns were identified from the available numeric indicators. Review the full profile with the student."]

