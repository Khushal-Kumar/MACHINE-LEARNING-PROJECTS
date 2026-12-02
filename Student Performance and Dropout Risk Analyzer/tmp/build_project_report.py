from pathlib import Path
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "tmp" / "report_assets"
ASSETS.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "Project_Report.docx"
NAVY = (37, 54, 66)
BLUE = (87, 114, 139)
TEAL = (96, 142, 136)
INK = (41, 57, 67)
MUTED = (105, 120, 129)
PALE = (242, 245, 245)
LINE = (218, 224, 225)


def font(size=24, bold=False):
    path = "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def make_diagram(path, boxes, links, size=(1800, 780)):
    image = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(image)
    normal, strong = font(24), font(27, True)
    for box in boxes:
        x1, y1, x2, y2, title, lines, fill = box
        draw.rounded_rectangle((x1, y1, x2, y2), radius=20, fill=fill, outline=LINE, width=3)
        draw.text((x1 + 22, y1 + 19), title, font=strong, fill=INK)
        for idx, line in enumerate(lines):
            draw.text((x1 + 22, y1 + 64 + idx * 36), line, font=normal, fill=MUTED)
    for x1, y1, x2, y2 in links:
        draw.line((x1, y1, x2, y2), fill=TEAL, width=7)
        direction = 1 if x2 >= x1 else -1
        draw.polygon([(x2, y2), (x2 - direction * 18, y2 - 12), (x2 - direction * 18, y2 + 12)], fill=TEAL)
    image.save(path, quality=95)


def make_bar_chart(path, title, labels, values, suffix="", colors=None, width=1500, height=680):
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    draw.text((65, 35), title, font=font(34, True), fill=INK)
    label_font, value_font = font(23), font(22, True)
    left, right = 360, width - 180
    top, bottom = 120, height - 70
    draw.line((left, top - 10, left, bottom), fill=LINE, width=3)
    draw.line((left, bottom, right, bottom), fill=LINE, width=3)
    max_value = max(values) if values else 1
    row_height = (bottom - top) / max(1, len(labels))
    for i, (label, value) in enumerate(zip(labels, values)):
        y = top + i * row_height + row_height * .18
        bar_h = row_height * .54
        end = left + (right - left) * value / max_value
        draw.text((left - 20, y + bar_h / 2), label, font=label_font, fill=INK, anchor="rm")
        fill = colors[i % len(colors)] if colors else TEAL
        draw.rounded_rectangle((left, y, max(left + 4, end), y + bar_h), radius=8, fill=fill)
        shown = f"{value:,.1f}{suffix}" if isinstance(value, float) else f"{value:,}{suffix}"
        draw.text((min(end + 16, width - 170), y + bar_h / 2), shown, font=value_font, fill=INK, anchor="lm")
    image.save(path, quality=95)


architecture = ASSETS / "architecture.png"
make_diagram(architecture, [
    (45, 220, 390, 510, "Users", ["Administrator", "Student account", "Browser UI"], (245, 248, 249)),
    (510, 175, 920, 555, "Flask application", ["Authentication and sessions", "HTML routes and JSON APIs", "Input validation and logging"], (238, 243, 246)),
    (1050, 80, 1450, 315, "Analytics and ML", ["Pandas summaries", "Scikit-learn pipelines", "Recommendations and reports"], (239, 246, 244)),
    (1050, 430, 1450, 665, "Data stores", ["Kaggle CSV source", "Joblib model bundle", "SQLite application data"], (248, 245, 238)),
    (1540, 260, 1760, 490, "Results", ["Charts", "Risk estimates", "Reports"], (242, 245, 249)),
], [(390, 360, 510, 360), (920, 270, 1050, 210), (920, 440, 1050, 540), (1450, 200, 1540, 330), (1450, 540, 1540, 420)])

workflow = ASSETS / "ml_workflow.png"
make_diagram(workflow, [
    (40, 150, 340, 390, "1. Inspect data", ["CSV schema", "Target and ID", "Missing values"], (245, 248, 249)),
    (420, 150, 720, 390, "2. Select inputs", ["Failed units", "Missed deadlines", "Attendance rate"], (238, 243, 246)),
    (800, 150, 1100, 390, "3. Split data", ["80% training", "20% held-out", "Stratified split"], (239, 246, 244)),
    (1180, 150, 1480, 390, "4. Train models", ["Decision Tree", "Logistic Regression", "Same pipeline"], (248, 245, 238)),
    (1560, 150, 1760, 390, "5. Evaluate", ["F1, recall", "Confusion matrix", "Save Joblib"], (242, 245, 249)),
], [(340, 270, 420, 270), (720, 270, 800, 270), (1100, 270, 1180, 270), (1480, 270, 1560, 270)])

classes_chart = ASSETS / "target_distribution.png"
make_bar_chart(classes_chart, "Dropout target class counts", ["No dropout (0)", "Dropout (1)"], [67996, 32004], colors=[BLUE, TEAL], width=1400, height=510)

importance_chart = ASSETS / "tree_importance.png"
make_bar_chart(importance_chart, "Decision Tree relative feature importance", ["Units failed", "Missed deadlines", "Attendance rate"], [70.8, 16.8, 12.3], suffix="%", colors=[TEAL, BLUE, BLUE], width=1500, height=560)


doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Mm(210), Mm(297)
section.top_margin = Mm(22)
section.bottom_margin = Mm(20)
section.left_margin = Mm(24)
section.right_margin = Mm(22)
section.different_first_page_header_footer = True

styles = doc.styles
normal_style = styles["Normal"]
normal_style.font.name = "Times New Roman"
normal_style.font.size = Pt(11.5)
normal_style.font.color.rgb = RGBColor(0, 0, 0)
normal_style.paragraph_format.line_spacing = 1.25
normal_style.paragraph_format.space_after = Pt(6)
for style_name, size in [("Title", 25), ("Heading 1", 17), ("Heading 2", 13), ("Heading 3", 11.5)]:
    style = styles[style_name]
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.keep_with_next = True
    if style_name == "Heading 1":
        style.paragraph_format.space_before = Pt(8)
        style.paragraph_format.space_after = Pt(10)

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
header.add_run("Page ")
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
header._p.append(field)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell, color="D9E0E1", size="6"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def table(headers, rows, widths=None, font_size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    t.style = "Table Grid"
    for i, text in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = str(text)
        shade(cell, "253642")
        for p in cell.paragraphs:
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(font_size); r.font.bold = True; r.font.color.rgb = RGBColor(255,255,255)
    for row_idx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_idx % 2 == 1: shade(cells[i], "F2F5F5")
            for p in cells[i].paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.05
                for r in p.runs:
                    r.font.name = "Times New Roman"; r.font.size = Pt(font_size); r.font.color.rgb = RGBColor(0,0,0)
        for cell in cells:
            set_cell_border(cell)
    for row in t.rows:
        if widths:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def para(text="", bold_lead=None, align=None, italic=False):
    p = doc.add_paragraph()
    if align is not None: p.alignment = align
    if bold_lead and text.startswith(bold_lead):
        p.add_run(bold_lead).bold = True
        p.add_run(text[len(bold_lead):])
    else:
        run = p.add_run(text)
        run.italic = italic
    return p


def bullets(items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)


def numbered(items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)


def heading(text, level=1):
    doc.add_heading(text, level=level)


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text); r.italic = True; r.font.size = Pt(9.5)


def page_break(): doc.add_page_break()


def chapter(number, title):
    page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(110)
    r = p.add_run(f"CHAPTER {number}")
    r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(16)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title.upper()); r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(20)
    page_break()
    heading(f"{number}. {title}", 1)


# Cover page
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(38)
r = p.add_run("INDIVIDUAL PROJECT REPORT"); r.bold = True; r.font.size = Pt(19); r.font.name = "Times New Roman"
para("ON", align=WD_ALIGN_PARAGRAPH.CENTER)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(8)
r = p.add_run("STUDENT PERFORMANCE AND\nDROPOUT RISK ANALYSER"); r.bold=True; r.font.size=Pt(22); r.font.name="Times New Roman"
para("\nMINOR PROJECT\n[BT CS 704]", align=WD_ALIGN_PARAGRAPH.CENTER)
para("\nSubmitted in partial fulfilment of the requirements for the award of the degree of\nBachelor of Technology\nin\nComputer Science and Engineering", align=WD_ALIGN_PARAGRAPH.CENTER)
para("\nSubmitted by", align=WD_ALIGN_PARAGRAPH.CENTER)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("Khushal Kumar\nRoll No. 231626"); r.bold=True; r.font.size=Pt(14)
para("\nDepartment of Computer Science and Engineering\nSchool of Engineering and Technology\nCentral University of Haryana\nMahendragarh, Haryana", align=WD_ALIGN_PARAGRAPH.CENTER)
para("\nProject Supervisor: Dr. Kushwant Singh\nHead of Department: Dr. Vipin Kumar", align=WD_ALIGN_PARAGRAPH.CENTER)
para("\nSemester VII | Academic Session 2023-2027\nNovember 2026", align=WD_ALIGN_PARAGRAPH.CENTER)

# Declaration
page_break(); heading("DECLARATION", 1)
para("I, Khushal Kumar (Roll No. 231626), declare that the minor project report titled “Student Performance and Dropout Risk Analyser” describes work carried out by me for the partial fulfilment of the Bachelor of Technology degree in Computer Science and Engineering at the Central University of Haryana.")
para("The implementation and analysis described in this report are based on the project files and the supplied Kaggle dataset. The report distinguishes measured dataset results from model estimates and does not present predictions as guaranteed outcomes.")
para("To the best of my knowledge, this report has not been submitted to another institution for the award of a degree or diploma. All external resources used are cited in the bibliography.")
para("\n\nPlace: Mahendragarh, Haryana\nDate: November 2026\n\n\nSignature of Student: ______________________________\nKhushal Kumar\nRoll No. 231626")

# Acknowledgement
page_break(); heading("ACKNOWLEDGEMENT", 1)
para("I express my sincere gratitude to the faculty members of the Department of Computer Science and Engineering, School of Engineering and Technology, Central University of Haryana, for their academic support during this minor project.")
para("I am thankful to my project supervisor, Dr. Kushwant Singh, for guidance and feedback during the development and documentation of the project. I also thank the Head of Department, Dr. Vipin Kumar, for providing an academic environment in which I could complete this work.")
para("I acknowledge the authors of the Kaggle dataset used in this project and the maintainers of the open-source Python libraries that made the application possible. Finally, I thank my family and friends for their encouragement.")
para("\n\nKhushal Kumar\nRoll No. 231626")

# Certificate
page_break(); heading("CERTIFICATE", 1)
para("This is to certify that the minor project report entitled “Student Performance and Dropout Risk Analyser” is submitted by Khushal Kumar (Roll No. 231626) in partial fulfilment of the requirements for the award of the Bachelor of Technology degree in Computer Science and Engineering at the Central University of Haryana.")
para("The project has been carried out during Semester VII of the academic session 2023-2027 under the guidance of the faculty supervisor. The work presented in this report is submitted for academic evaluation as part of Minor Project [BT CS 704].")
para("\n\n\nProject Supervisor\nDr. Kushwant Singh\nSignature: ___________________________\nDate: _______________________________\n\n\nHead of Department\nDr. Vipin Kumar\nSignature: ___________________________\nDate: _______________________________")

# Abstract
page_break(); heading("ABSTRACT", 1)
para("Student Performance and Dropout Risk Analyser is a web-based academic analytics application that organises student records, summarises dataset patterns, and estimates dropout outcomes using explainable classification models. The application uses the Kaggle Student Academic Performance and Dropout Risk dataset stored as a local CSV. The inspected source file contains 100,000 records and 34 columns. The interface presents a selected set of 22 student fields, while the dropout target remains an internal model label.")
para("The prediction pipeline uses three numerical inputs: units failed, missed deadlines, and attendance rate. A Decision Tree Classifier and Logistic Regression are trained and compared using a stratified 80:20 holdout split. The latest saved training results show weighted F1 scores of 75.1% for the Decision Tree and 75.5% for Logistic Regression. The active model can be chosen in Model Insights. Predictions and probabilities are stored in SQLite and are presented as estimates rather than certain future outcomes.")
para("The application also provides student and administrator access, dataset analytics, an at-risk estimates list, rule-based support suggestions, and individual printable reports. This project demonstrates an understandable end-to-end workflow from CSV inspection and preprocessing to model evaluation and web-based presentation. Its main limitations are the restricted three-feature model, the need to verify the target-label meaning with the dataset publisher, and the fact that estimates on source rows are exploratory rather than an independent institutional assessment.")
para("Keywords: academic analytics, student performance, dropout risk, Flask, Decision Tree, Logistic Regression, SQLite")

# Contents page numbers confirmed against the rendered report.
page_break(); heading("CONTENTS", 1)
contents_rows = [
    ("Declaration", "2"), ("Acknowledgement", "3"), ("Certificate", "4"), ("Abstract", "5"),
    ("Chapter 1  Introduction", "7"), ("Chapter 2  Literature Review", "10"),
    ("Chapter 3  Methodology and System Design", "12"), ("Chapter 4  Results and Findings", "17"),
    ("Chapter 5  Conclusion and Future Scope", "21"), ("Bibliography", "23"),
]
table(["Section", "Page"], contents_rows, widths=[5.8, .7], font_size=10.5)
para("Page numbers refer to the printed report. The document includes an individual declaration and certificate page; project guide details are left for the department to complete.", italic=True)

# Chapter 1
chapter(1, "Introduction")
heading("1.1 Overview", 2)
para("Educational institutions collect academic, attendance, engagement, and demographic information, but raw tables are difficult to use for timely student support. This project turns a student dataset into a small web application that presents records, shows descriptive analytics, compares basic classifiers, and offers an estimate that can prompt a human review.")
para("The application is deliberately designed as an explainable academic project. It uses a compact feature set and familiar algorithms instead of a complex black-box model. The dashboard, student pages, model evaluation, and reports use calculations from the configured CSV and SQLite records.")
heading("1.2 Problem Statement", 2)
para("Student records often remain distributed across files and are reviewed manually. Staff may need to search many rows, understand patterns across academic indicators, and identify records that could benefit from additional attention. A raw CSV does not provide a unified workflow for these tasks. The project addresses this gap by providing dataset-aware browsing, analysis, risk estimates, and individual reports in one local web application.")
heading("1.3 Project Objectives", 2)
numbered([
    "Inspect the supplied dataset and use its actual schema and target rather than inventing fields.",
    "Present selected student attributes in searchable, paginated pages and individual profiles.",
    "Calculate distributions, averages, correlations, and missing-value summaries from available records.",
    "Train and compare a Decision Tree and Logistic Regression for the configured dropout target.",
    "Provide an individual risk estimate with class probabilities and practical rule-based suggestions.",
    "Store administrator accounts, student accounts, operational records, and prediction history in SQLite.",
    "Generate an individual printable report and a CSV export while keeping the source CSV separate from application edits.",
])
heading("1.4 Scope", 2)
para("The project is a local academic demonstration for an administrator and linked student accounts. The administrator can explore the dataset, manage application records, create or revoke student logins, select a model, and review analytics. A student account is linked to one source ID and can view only its own record, estimate, suggestions, and report. The application reads the Kaggle CSV as the historical source and stores operational data separately.")
heading("1.5 Limitations and Assumptions", 2)
bullets([
    "The target column is named dropout. The current configuration maps 0 to no dropout and 1 to dropout; this interpretation should be checked against the dataset publisher’s documentation.",
    "The prediction form uses only units_failed, missed_deadlines, and attendance_rate. It does not use every field shown in the student profile.",
    "Model estimates are statistical outputs and do not establish causation or guarantee a future outcome.",
    "The at-risk list scores source rows, including rows used during training; it is an exploratory view, while held-out metrics are the model evaluation evidence.",
    "Rule thresholds are general suggestions and have not been validated as institutional policy.",
])

# Chapter 2
chapter(2, "Literature Review")
heading("2.1 Academic Analytics", 2)
para("Academic analytics applies descriptive statistics and visual summaries to education-related data. Counts and distributions show how records are spread across categories, while means and correlations summarise numerical fields. These methods are useful for exploration, but they require attention to data type, scale, and meaning. An identifier such as person_id is not an academic measurement and should not be averaged or treated as a meaningful correlate.")
heading("2.2 Classification for Risk Estimation", 2)
para("Classification learns a mapping from input features to a known target class. In this project the configured target is dropout, with two configured labels. A classifier can estimate a class and, when supported, class probabilities. A probability is a model score conditioned on the learned patterns and dataset; it is not a certainty or a causal explanation.")
heading("2.3 Decision Tree Classifier", 2)
para("A Decision Tree divides records into groups by applying feature-based split rules. Its shallow structure can be explained by following decision paths. This project limits the tree to a maximum depth of five and requires minimum sample counts for splits and leaves to reduce excessive complexity. Tree feature importance summarises the relative contribution of input features to the fitted tree’s impurity reductions. It does not prove that an input causes dropout.")
heading("2.4 Logistic Regression", 2)
para("Logistic Regression is a linear classification method that estimates class probabilities from a weighted combination of input features. Numerical scaling is included in the preprocessing pipeline so features with different ranges do not dominate solely because of their units. The model provides a useful comparison with the rule-like Decision Tree while remaining suitable for a basic machine-learning viva.")
heading("2.5 Project Position", 2)
para("The application combines descriptive analytics, two standard classifiers, and rule-based recommendations. It does not use deep learning, generative AI, or external prediction APIs. Model choice is based on held-out weighted F1 and recall, while the interface permits an administrator to select either trained pipeline for subsequent estimates.")

# Chapter 3
chapter(3, "Methodology and System Design")
heading("3.1 Dataset Inspection", 2)
para("The source is the Kaggle dataset Student Academic Performance and Dropout Risk. The local CSV was inspected before the model was configured. It contains 100,000 rows and 34 columns, including person_id and dropout. person_id is unique across the observed rows. The source file contains no missing cells and no duplicate rows in this inspection.")
para("The interface uses the project-approved 22-field view. The remaining source columns stay out of the student-facing table. The dropout field remains separate from the displayed profile and is used as the target during training and evaluation.")
heading("3.2 Data Dictionary", 2)
data_dictionary = [
    ("person_id", "Identifier", "Unique source-record ID; excluded from model inputs."),
    ("age", "Numeric", "Student age in years."),
    ("gender", "Category", "Gender value recorded in the dataset."),
    ("nationality", "Category", "Nationality value recorded in the dataset."),
    ("disability_status", "Flag", "Disability-status flag, rendered as Yes/No."),
    ("family_income_level", "Category", "Recorded family income category."),
    ("scholarship_holder", "Flag", "Scholarship-holder flag, rendered as Yes/No."),
    ("part_time_job", "Flag", "Part-time job flag, rendered as Yes/No."),
    ("weekly_work_hours", "Numeric", "Recorded work hours per week."),
    ("course_type", "Category", "Course type recorded for the student."),
    ("study_mode", "Category", "Study mode recorded for the student."),
    ("semester", "Numeric", "Semester number recorded in the source."),
    ("units_enrolled", "Numeric", "Units enrolled in the recorded period."),
    ("units_passed", "Numeric", "Units passed in the recorded period."),
    ("units_failed", "Numeric", "Units failed; used as a model input."),
    ("attendance_rate", "Numeric", "Attendance percentage; used as a model input."),
    ("assignments_submitted_rate", "Numeric", "Assignment-submission rate."),
    ("library_visits_per_month", "Numeric", "Recorded library visits per month."),
    ("extracurricular_activities", "Flag", "Extracurricular-activity flag, rendered as Yes/No."),
    ("missed_deadlines", "Numeric", "Missed-deadline count; used as a model input."),
    ("stress_level", "Numeric", "Stress-level value as encoded in the source."),
    ("sleep_hours", "Numeric", "Recorded sleep hours."),
]
table(["Field", "Type", "Meaning in this project"], data_dictionary, widths=[1.65, 1.0, 4.05], font_size=8.6)
para("Internal target: dropout. The current configuration treats 0 as no dropout and 1 as dropout. The source target is not included in the 22-field student view or student CSV export.", bold_lead="Internal target:")

heading("3.3 System Architecture", 2)
para("The browser renders HTML and CSS, runs vanilla JavaScript, and draws interactive charts with Chart.js. Flask serves pages and JSON APIs. Analytics functions read and summarise the CSV, machine-learning modules load and run the saved Joblib pipeline, service modules generate recommendations and printable reports, and SQLite stores operational records and prediction history.")
doc.add_picture(str(architecture), width=Inches(6.55)); caption("Figure 3.1. Application architecture and data stores")

heading("3.4 Machine-Learning Workflow", 2)
para("The CSV is loaded, the target and approved input columns are checked, and the rows with missing target labels are excluded. The chosen three numerical features are split into training and held-out subsets using an 80:20 split with stratification when class counts allow. Preprocessing is placed inside Scikit-learn Pipelines so fitted transformations learn from training data only.")
doc.add_picture(str(workflow), width=Inches(6.55)); caption("Figure 3.2. Model training and evaluation workflow")
heading("3.5 Preprocessing", 2)
bullets([
    "Numerical columns use median imputation and StandardScaler within the training pipeline.",
    "Categorical columns, if used, use most-frequent imputation and one-hot encoding with unknown categories ignored.",
    "The currently selected model inputs are all numeric, so the fitted model does not receive demographic categories.",
    "The same saved pipeline and feature order are used for inference to reduce training/inference mismatch.",
])
heading("3.6 Model Configuration", 2)
table(["Model", "Configuration", "Purpose"], [
    ("Decision Tree", "max_depth=5; min_samples_split=4; min_samples_leaf=2; class_weight=balanced", "Explainable split-based classifier; feature importance available."),
    ("Logistic Regression", "max_iter=1000; class_weight=balanced", "Linear probability-based comparison classifier."),
], widths=[1.35, 3.15, 2.2], font_size=9)
para("The candidates are compared using weighted F1 first and weighted recall second. A tie favours the Decision Tree. Both trained pipelines are stored in the Joblib bundle. An administrator may select either model in Model Insights; the selected pipeline is then used by prediction and at-risk scoring.")

heading("3.7 Evaluation Measures", 2)
table(["Measure", "Interpretation"], [
    ("Accuracy", "Share of held-out rows classified correctly."),
    ("Precision", "Among predictions for a class, the share that truly belongs to that class."),
    ("Recall", "Among actual rows of a class, the share identified by the model."),
    ("Weighted F1", "Precision-recall balance averaged with class-size weights."),
    ("Confusion matrix", "Counts for every combination of actual and predicted class."),
], widths=[1.55, 5.15], font_size=9.5)

heading("3.8 Database Design", 2)
table(["Table", "Main fields", "Use"], [
    ("admins", "id, username, password_hash, created_at", "Administrator login; password is stored as a hash."),
    ("student_accounts", "id, username, password_hash, source_id, created_at", "Student login linked to one source-record ID."),
    ("students", "id, source_id, data_json, created_at, updated_at", "Application-managed records kept separate from the source CSV."),
    ("predictions", "id, student_id/source_id, input_json, predicted_label, probabilities_json, model_name, created_at", "Prediction results and history."),
], widths=[1.25, 3.4, 2.05], font_size=8.7)

heading("3.9 Access Control and Student Portal", 2)
para("The administrator authenticates using a username and password. Password hashes are checked through Werkzeug, and protected routes use Flask sessions. Administrators create student accounts from the Students page by supplying a username, initial password, and valid source ID. Students sign in through the same login page and are directed to a separate portal. Server-side checks restrict a student to the record linked to that account; administrator APIs and other students’ reports are denied.")
heading("3.10 Recommendations and Reports", 2)
para("Recommendations are generated by explicit rules over fields that exist in the record. Examples include attendance below 75%, any failed unit, assignment submission below 75%, three or more missed deadlines, long weekly work hours, high stress values, or low sleep hours. The thresholds are general project rules and not validated institutional standards.")
para("The individual report contains selected student information, the latest saved estimate when available, class probabilities, support suggestions, and a generation timestamp. The report is rendered as HTML and can be printed or saved as PDF using the browser. CSV export provides the selected student-facing fields.")

# Chapter 4
chapter(4, "Results and Findings")
heading("4.1 Dataset Findings", 2)
table(["Inspection item", "Observed result"], [
    ("Source records", "100,000"), ("Original columns", "34"), ("Student-view fields", "22"),
    ("Missing cells", "0 in the inspected source CSV"), ("Duplicate rows", "0 in the inspected source CSV"),
    ("Unique person_id values", "100,000"), ("dropout = 0", "67,996 (68.0%)"),
    ("dropout = 1", "32,004 (32.0%)"),
], widths=[3.25, 3.45], font_size=9.5)
doc.add_picture(str(classes_chart), width=Inches(6.25)); caption("Figure 4.1. Observed target-label distribution in the source dataset")
para("The class distribution is imbalanced but not extremely skewed. class_weight='balanced' is used for both classifiers so that training accounts for class frequency. The labels are still estimates of the configured target and should be interpreted using the verified class meaning.")
heading("4.2 Selected Numeric Descriptives", 2)
table(["Field", "Mean in source CSV", "Unit / interpretation"], [
    ("age", "21.52", "Years"), ("attendance_rate", "75.10", "Percent as recorded"),
    ("units_failed", "2.72", "Units"), ("missed_deadlines", "2.37", "Count"),
    ("units_passed", "10.33", "Units"), ("units_enrolled", "13.05", "Units"),
    ("assignments_submitted_rate", "71.43", "Percent as recorded"),
], widths=[2.15, 1.55, 3.0], font_size=9.3)
para("These figures are descriptive summaries of the supplied CSV. They do not represent a grade-point average, and person_id is excluded from academic averages and correlations because an identifier has no meaningful numeric scale.")
heading("4.3 Model Comparison", 2)
para("Both classifiers were evaluated on the same held-out 20% subset. The latest saved training bundle reports the following weighted metrics:")
table(["Model", "Accuracy", "Weighted precision", "Weighted recall", "Weighted F1"], [
    ("Decision Tree", "74.33%", "77.31%", "74.33%", "75.05%"),
    ("Logistic Regression", "74.91%", "77.06%", "74.91%", "75.52%"),
], widths=[1.65, 1.05, 1.35, 1.25, 1.15], font_size=9)
para("Logistic Regression has a slightly higher weighted F1 in this run, so it is the automatic selection after training. The active saved selection may be changed by an administrator; the current saved bundle is set to Decision Tree. These metrics are from one fixed random holdout split and can vary if the data or split changes.")

heading("4.4 Confusion Matrix", 2)
para("For the Decision Tree, rows are actual labels and columns are predictions. With the configured interpretation of 0 as no dropout and 1 as dropout, the test-set matrix is:")
table(["Actual / predicted", "No dropout (0)", "Dropout (1)"], [
    ("No dropout (0)", "10,009", "3,590"), ("Dropout (1)", "1,544", "4,857"),
], widths=[2.35, 2.2, 2.2], font_size=10)
para("The 1,544 actual dropout cases predicted as no dropout are false negatives. This count matters because missed cases may not receive attention from a high-risk list. The 3,590 actual no-dropout cases predicted as dropout are false positives and may prompt unnecessary follow-up. The system is intended to support review, not make decisions automatically.")

heading("4.5 Decision Tree Feature Importance", 2)
doc.add_picture(str(importance_chart), width=Inches(6.3)); caption("Figure 4.2. Relative feature importance from the fitted Decision Tree")
para("The fitted tree assigns about 70.8% of its relative importance to units_failed, 16.8% to missed_deadlines, and 12.3% to attendance_rate. These values describe model behaviour within this training run. They are not dropout probabilities and do not demonstrate causality.")

heading("4.6 Application Results", 2)
table(["Page / module", "Implemented function"], [
    ("Overview", "Dataset record count, model-estimated risk counts, record distribution, academic indicator averages, observations, and recent predictions."),
    ("Students", "Searchable and paginated source records, profile links, selected-field CSV export, separate operational records, and student-login management."),
    ("Student profile", "Selected source attributes, indicator-based suggestions, and linked prediction history."),
    ("Risk prediction", "Three-field prediction form, selected model result, class probabilities, suggestions, and saved history."),
    ("Academic analytics", "Field distributions, numeric correlations excluding person_id, and missing-value quality table."),
    ("At-risk students", "Source rows predicted as high risk, ordered by estimated high-risk probability and distinguished from actual labels."),
    ("Model Insights", "Model selector, held-out comparison metrics, selected model confusion matrix, and Decision Tree feature importance."),
    ("Reports", "Individual printable student report, selected-field CSV export, analytics text summary, and model evaluation navigation."),
    ("Student portal", "Own linked record, current model estimate, general suggestions, report access, and password change."),
], widths=[1.55, 5.15], font_size=8.7)

# Chapter 5
chapter(5, "Conclusion and Future Scope")
heading("5.1 Conclusion", 2)
para("The project implements a working academic analytics web application around the supplied student dataset. It combines CSV inspection, dataset-aware student records, descriptive analytics, two explainable classifiers, probability-based estimates, rule-based suggestions, role-specific access, SQLite persistence, and printable reports.")
para("The training pipeline uses an 80:20 stratified holdout where possible and compares Decision Tree with Logistic Regression using weighted metrics. In the latest run, Logistic Regression achieved a weighted F1 of 75.52%, while the Decision Tree achieved 75.05%. Administrators can still choose either model for live estimates. The Decision Tree importance results show how the selected three indicators were used by that fitted model.")
para("The work meets its purpose as an explainable B.Tech minor project, but its outputs must be treated as academic support signals. Dataset target semantics should be confirmed, and model performance should be validated on data that represents the institution and future students before operational use.")
heading("5.2 Future Scope", 2)
bullets([
    "Confirm target-label definitions with the dataset publisher and add a documented data dictionary.",
    "Evaluate with repeated stratified validation or time-based splits if chronological records become available.",
    "Add calibration and class-specific recall reporting so probability outputs can be interpreted more carefully.",
    "Use institution-reviewed thresholds and involve academic staff and students in recommendation design.",
    "Add filters for supported attributes and richer profile-level trend visualisations when longitudinal data exists.",
    "Add secure deployment settings, password reset workflow, audit logging, and access reviews for real institutional use.",
])

# Bibliography
page_break(); heading("BIBLIOGRAPHY", 1)
references = [
    "[1] Mohan Krishna Thalla, Student Academic Performance and Dropout Risk, Kaggle dataset. https://www.kaggle.com/datasets/mohankrishnathalla/student-academic-performance-and-dropout-risk",
    "[2] Scikit-learn developers, DecisionTreeClassifier documentation. https://scikit-learn.org/stable/modules/generated/sklearn.tree.DecisionTreeClassifier.html",
    "[3] Scikit-learn developers, LogisticRegression documentation. https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html",
    "[4] Scikit-learn developers, Pipeline and ColumnTransformer documentation. https://scikit-learn.org/stable/modules/compose.html",
    "[5] Scikit-learn developers, Model evaluation and metrics documentation. https://scikit-learn.org/stable/modules/model_evaluation.html",
    "[6] Pallets Projects, Flask documentation. https://flask.palletsprojects.com/",
    "[7] pandas development team, pandas documentation. https://pandas.pydata.org/docs/",
    "[8] SQLite Consortium, SQLite documentation. https://www.sqlite.org/docs.html",
    "[9] Chart.js contributors, Chart.js documentation. https://www.chartjs.org/docs/latest/",
    "[10] Joblib developers, Persistence documentation. https://joblib.readthedocs.io/en/stable/persistence.html",
    "[11] Pallets Projects, Werkzeug password utilities. https://werkzeug.palletsprojects.com/en/stable/utils/#module-werkzeug.security",
]
for ref in references:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(.28)
    p.paragraph_format.first_line_indent = Inches(-.28)
    p.paragraph_format.space_after = Pt(9)
    p.add_run(ref)

# Appendix
page_break(); heading("APPENDIX A  RUNNING THE PROJECT", 1)
para("From the project root in PowerShell, create and activate a virtual environment, install requirements, train the model against the inspected CSV, and start Flask:")
for line in [
    "python -m venv .venv",
    ".\\.venv\\Scripts\\Activate.ps1",
    "python -m pip install -r requirements.txt",
    "python -m ml.train_model --data data/student_dataset.csv --target dropout",
    "python app.py",
]:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(.25)
    r = p.add_run(line); r.font.name = "Consolas"; r.font.size = Pt(10)
para("Open http://127.0.0.1:5000 in a browser. The initial administrator account is created once through the documented local setup flow. Student accounts are created by an administrator from the Students page and linked to person_id.")

page_break(); heading("APPENDIX B  ABBREVIATIONS", 1)
table(["Term", "Meaning"], [
    ("API", "Application Programming Interface"), ("CSV", "Comma-Separated Values"),
    ("F1", "Harmonic mean of precision and recall"), ("ID", "Identifier"),
    ("ML", "Machine Learning"), ("UI", "User Interface"),
], widths=[1.25, 5.45], font_size=10)

doc.core_properties.title = "Student Performance and Dropout Risk Analyser Project Report"
doc.core_properties.subject = "B.Tech Computer Science and Engineering Minor Project"
doc.core_properties.author = "Khushal Kumar"
doc.core_properties.keywords = "academic analytics, dropout risk, machine learning, Flask"
doc.save(OUT)
print(OUT)
