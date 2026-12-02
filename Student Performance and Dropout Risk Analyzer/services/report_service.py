"""Small printable HTML report, suitable for browser Save as PDF."""
from datetime import datetime
from flask import render_template


def student_report(student, prediction=None, suggestions=None):
    return render_template("report_print.html", student=student, prediction=prediction,
                           recommendations=suggestions or [],
                           generated=datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z"))

