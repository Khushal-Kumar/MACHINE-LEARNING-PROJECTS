from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.chart.data import CategoryChartData
from pptx.enum.dml import MSO_THEME_COLOR
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Project_Presentation.pptx"

# A restrained palette drawn from the application interface.
BG = "F6F4EF"
PAPER = "FFFEFB"
INK = "293B46"
MUTED = "687C85"
BLUE = "58758D"
TEAL = "628F88"
PALE_TEAL = "E8F0ED"
PALE_BLUE = "E9EEF1"
AMBER = "C18A3A"
PALE_AMBER = "F5EEDF"
RED = "B65C52"
LINE = "DCDDD7"
WHITE = "FFFFFF"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

def rgb(hexstr):
    return RGBColor.from_string(hexstr)

def textbox(slide, x, y, w, h, text, size=18, color=INK, bold=False,
            font="Aptos", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
            margin=0, italic=False, fit=False, spacing=1.06):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(5)
        p.line_spacing = spacing
        r = p.add_run(); r.text = line
        r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
        r.font.color.rgb = rgb(color)
    return shape

def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line or fill)
    if radius:
        shape.adjustments[0] = 0.08
    return shape

def rule(slide, x1, y1, x2, y2, color=LINE, width=1.0):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = rgb(color); line.line.width = Pt(width)
    return line

def add_base(section, title, number, subtitle=None, dark=False):
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = rgb(INK if dark else BG)
    color = WHITE if dark else INK
    if section:
        textbox(slide, .62, .34, 9.8, .24, section.upper(), 10, TEAL if dark else BLUE, True, font="Aptos", spacing=1)
    textbox(slide, .62, .70, 12.0, .63, title, 31, color, True, font="Georgia", spacing=1)
    if subtitle:
        textbox(slide, .65, 1.39, 11.9, .42, subtitle, 14, "CCD5D7" if dark else MUTED, False, spacing=1.05)
    if number:
        rule(slide, .62, 7.10, 12.72, 7.10, "53636C" if dark else LINE, .7)
        textbox(slide, .66, 7.16, 9.5, .18, "STUDENT PERFORMANCE & DROPOUT RISK ANALYSER   ·   KHUSHAL KUMAR", 8, "AAB8BC" if dark else MUTED, False, spacing=1)
        textbox(slide, 12.05, 7.13, .62, .22, f"{number:02d}", 9, "AAB8BC" if dark else MUTED, True, align=PP_ALIGN.RIGHT, spacing=1)
    return slide

def label(slide, x, y, text, color=BLUE):
    textbox(slide, x, y, 4.8, .24, text.upper(), 10, color, True, spacing=1)

def paragraph(slide, x, y, w, h, text, size=18, color=INK, bold=False):
    return textbox(slide, x, y, w, h, text, size, color, bold, spacing=1.13)

def add_bullet(slide, x, y, w, text, size=17, color=INK, dot=TEAL, h=.70):
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y + .10), Inches(.09), Inches(.09))
    circ.fill.solid(); circ.fill.fore_color.rgb = rgb(dot); circ.line.color.rgb = rgb(dot)
    return textbox(slide, x + .22, y, w - .22, h, text, size, color, spacing=1.12)

def chart_style(chart, title=None, legend=False):
    chart.has_title = bool(title)
    if title:
        chart.chart_title.text_frame.text = title
        for p in chart.chart_title.text_frame.paragraphs:
            for r in p.runs:
                r.font.name = "Aptos Display"; r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = rgb(INK)
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.name = "Aptos"; chart.legend.font.size = Pt(11); chart.legend.font.color.rgb = rgb(MUTED)
    chart.chart_style = 10

def set_series_colors(chart, colors):
    for s, color in zip(chart.series, colors):
        s.format.fill.solid(); s.format.fill.fore_color.rgb = rgb(color)
        s.format.line.color.rgb = rgb(color)

def add_target_chart(slide, x, y, w, h):
    data = CategoryChartData(); data.categories = ["No dropout · 0", "Dropout · 1"]
    data.add_series("Records", [67996, 32004])
    chart = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    chart_style(chart, legend=True); chart.hole_size = 68
    set_series_colors(chart, [BLUE, AMBER])
    chart.plots[0].has_data_labels = True
    dl = chart.plots[0].data_labels; dl.show_percentage = True; dl.show_category_name = False; dl.show_value = False
    dl.position = XL_LABEL_POSITION.BEST_FIT
    dl.font.name = "Aptos"; dl.font.size = Pt(11); dl.font.color.rgb = rgb(INK)
    textbox(slide, x+w*.36, y+h*.43, w*.28, .62, "100,000\nrecords", 16, INK, True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, spacing=1)

def add_feature_chart(slide, x, y, w, h):
    data=CategoryChartData(); data.categories=["Units failed", "Missed deadlines", "Attendance rate"]
    data.add_series("Decision Tree importance", [70.8,16.8,12.3])
    chart=slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    chart_style(chart); chart.has_legend=False
    plot=chart.plots[0]; plot.gap_width=65; plot.has_data_labels=True
    plot.data_labels.show_value=True; plot.data_labels.number_format='0.0"%"'; plot.data_labels.position=XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.name="Aptos"; plot.data_labels.font.size=Pt(12); plot.data_labels.font.color.rgb=rgb(INK)
    set_series_colors(chart,[TEAL])
    chart.value_axis.minimum_scale=0; chart.value_axis.maximum_scale=80; chart.value_axis.major_unit=20
    chart.value_axis.has_major_gridlines=True; chart.value_axis.major_gridlines.format.line.color.rgb=rgb(LINE)
    chart.value_axis.tick_labels.font.name="Aptos"; chart.value_axis.tick_labels.font.size=Pt(10); chart.value_axis.tick_labels.font.color.rgb=rgb(MUTED)
    chart.category_axis.reverse_order=True; chart.category_axis.tick_labels.font.name="Aptos"; chart.category_axis.tick_labels.font.size=Pt(11); chart.category_axis.tick_labels.font.color.rgb=rgb(INK)

def add_metrics_chart(slide, x, y, w, h):
    data=CategoryChartData(); data.categories=["Decision Tree", "Logistic Regression"]
    data.add_series("Accuracy",[74.33,74.91]); data.add_series("Weighted F1",[75.05,75.52])
    chart=slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    chart_style(chart, legend=True)
    set_series_colors(chart,[BLUE,TEAL])
    chart.value_axis.minimum_scale=68; chart.value_axis.maximum_scale=80; chart.value_axis.major_unit=2
    chart.value_axis.has_major_gridlines=True; chart.value_axis.major_gridlines.format.line.color.rgb=rgb(LINE)
    chart.value_axis.tick_labels.font.name="Aptos"; chart.value_axis.tick_labels.font.size=Pt(10); chart.value_axis.tick_labels.font.color.rgb=rgb(MUTED)
    chart.category_axis.tick_labels.font.name="Aptos"; chart.category_axis.tick_labels.font.size=Pt(11); chart.category_axis.tick_labels.font.color.rgb=rgb(INK)

def add_table(slide, x,y,w,h, rows, col_widths=None, header=True, font_size=12):
    nrows=len(rows); ncols=len(rows[0])
    table=slide.shapes.add_table(nrows,ncols, Inches(x), Inches(y), Inches(w), Inches(h)).table
    if col_widths:
        for i,cw in enumerate(col_widths): table.columns[i].width=Inches(cw)
    for ri,row in enumerate(rows):
        for ci,val in enumerate(row):
            cell=table.cell(ri,ci); cell.text=str(val)
            cell.margin_left=Inches(.12); cell.margin_right=Inches(.12); cell.margin_top=Inches(.06); cell.margin_bottom=Inches(.04)
            cell.fill.solid(); cell.fill.fore_color.rgb=rgb(BLUE if header and ri==0 else (PAPER if ri%2 else "F1F0EA"))
            cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.alignment=PP_ALIGN.LEFT if ci==0 else PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.name="Aptos"; r.font.size=Pt(font_size); r.font.bold=(header and ri==0) or ci==0; r.font.color.rgb=rgb(WHITE if header and ri==0 else INK)
    return table

def add_flow_node(slide,x,y,w,h,title,body,fill=PAPER):
    rect(slide,x,y,w,h,fill,LINE,True)
    textbox(slide,x+.16,y+.15,w-.32,.38,title,17,INK,True,font="Aptos Display",spacing=1)
    textbox(slide,x+.16,y+.62,w-.32,h-.76,body,13,MUTED,False,spacing=1.1)

def arrow(slide,x1,y1,x2,y2,color=TEAL):
    line=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb=rgb(color); line.line.width=Pt(2.2); line.line.end_arrowhead=True

def add_screenshot(slide,path,x,y,w,h,caption):
    # Embed the real screen capture supplied from the running project UI.
    pic=slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    pic.line.color.rgb=rgb(LINE)
    textbox(slide,x,y+h+.07,w,.24,caption,10,MUTED,False,italic=True,spacing=1)
    return pic

SCREEN = Path(r"C:\Users\KHUSHAL KUMAR\AppData\Local\Temp")
SHOT_STUDENTS = SCREEN / "codex-clipboard-2b254311-2c20-441c-9c06-a9ba5f8d0575.png"
SHOT_RISK = SCREEN / "codex-clipboard-e115f240-c22f-4412-be6b-61f1e30ec073.png"
SHOT_MODELS = SCREEN / "codex-clipboard-f39170b5-a7a9-4b49-81b6-52765d72be89.png"

# 1. Cover
s=prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb=rgb(INK)
rect(s,0,0,.16,7.5,TEAL)
textbox(s,.82,.60,7.2,.3,"B.TECH CSE  ·  MINOR PROJECT  ·  BT CS 704",11,"B6C8CA",True,spacing=1)
rule(s,.82,1.10,2.2,1.10,TEAL,2.5)
textbox(s,.82,1.52,10.4,1.58,"Student Performance &\nDropout Risk Analyser",38,WHITE,True,font="Georgia",spacing=1.02)
textbox(s,.86,3.56,7.4,.70,"A walkthrough of the data, application and explainable risk model",19,"D0DADC",False,spacing=1.12)
rule(s,.86,5.56,12.35,5.56,"52646C",.8)
textbox(s,.86,5.82,6.0,.75,"Khushal Kumar  ·  Roll No. 231626\nCentral University of Haryana",14,WHITE,True,spacing=1.35)
textbox(s,8.7,5.82,3.65,.75,"Supervisor: Dr. Kushwant Singh\nHOD: Dr. Vipin Kumar",13,"D0DADC",False,align=PP_ALIGN.RIGHT,spacing=1.35)

# 2. Introduction
s=add_base("Project overview","What the application is built to do",2,"It brings a large academic CSV into one understandable workflow for review and early support.")
label(s,.72,2.05,"The problem")
paragraph(s,.72,2.39,5.2,1.55,"A spreadsheet can store thousands of student rows, but it is difficult to spot patterns, compare indicators, or find a particular record quickly. Staff also need a consistent way to review signs that may warrant a conversation.",19)
rule(s,6.35,2.1,6.35,6.48,LINE,1)
label(s,6.85,2.05,"The response")
paragraph(s,6.85,2.39,5.55,1.55,"This Flask application reads the real dataset, presents summaries and student records, and runs a compact classifier using selected academic indicators. The result is a support signal for a human to review, not a decision about a student.",19)
rect(s,.72,4.55,11.75,1.15,PALE_BLUE,PALE_BLUE,True)
textbox(s,1.02,4.82,11.1,.60,"The complete path: source CSV  →  analysis  →  trained model  →  browser interface  →  review and support",19,INK,True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)
paragraph(s,.9,6.05,11.4,.55,"In viva, I describe it as an academic analytics and risk-estimation tool rather than an automated dropout decision system.",15,MUTED,False)

# 3. Objective
s=add_base("Project overview","From raw records to a usable student-support view",3)
nodes=[("01  Load","Read the CSV, verify the expected target and inspect the fields."),("02  Summarise","Calculate distributions, averages for meaningful numeric fields, and data-quality checks."),("03  Estimate","Train and compare a shallow Decision Tree with Logistic Regression."),("04  Support","Show a probability, explain the model’s limits, and surface rule-based suggestions.")]
xs=[.72,3.88,7.04,10.2]
for (t,b),x in zip(nodes,xs): add_flow_node(s,x,2.25,2.42,2.15,t,b, PAPER if x in [0.72,7.04] else "F0F2EF")
for x in [3.25,6.41,9.57]: arrow(s,x,3.32,x+.47,3.32)
label(s,.82,5.05,"What success means")
paragraph(s,.82,5.38,11.6,1.05,"A reviewer can locate a record, understand a source-data pattern, see how a model was evaluated, and receive a transparent estimate with context. The system keeps the historical CSV separate from operational edits and stored prediction activity.",19)

# 4. Dataset
s=add_base("Data","Dataset scale and the fields used in the application",4,"The local Kaggle CSV is the source for historical analysis and training.")
textbox(s,.78,2.08,2.5,.75,"100,000",34,INK,True,font="Georgia")
textbox(s,.82,2.82,2.2,.34,"student records",14,MUTED)
rule(s,3.55,2.0,3.55,3.24,LINE)
textbox(s,3.93,2.08,1.5,.75,"34",34,INK,True,font="Georgia")
textbox(s,3.97,2.82,2.0,.34,"source columns",14,MUTED)
rule(s,6.42,2.0,6.42,3.24,LINE)
textbox(s,6.82,2.08,1.6,.75,"22",34,INK,True,font="Georgia")
textbox(s,6.86,2.82,2.4,.34,"student-view fields",14,MUTED)
add_target_chart(s,9.22,1.82,3.3,2.15)
rule(s,.78,3.48,12.46,3.48,LINE)
label(s,.82,3.80,"Types of information retained")
paragraph(s,.82,4.17,5.15,1.55,"Identity and context fields include person_id, age, gender, nationality, disability status, income band, scholarship, part-time work, course type and study mode.",17)
paragraph(s,6.72,4.17,5.45,1.55,"Academic and engagement fields include semester, units enrolled/passed/failed, attendance, assignment submission, library visits, extracurricular activity, missed deadlines, stress and sleep.",17)
rect(s,.82,6.12,11.6,.52,PALE_AMBER,PALE_AMBER,True)
textbox(s,1.02,6.21,11.15,.30,"The target is dropout (0/1). person_id identifies a row and is excluded from model inputs and numeric averages.",13,INK,True,valign=MSO_ANCHOR.MIDDLE)

# 5. Application roles and pages
s=add_base("Application","Two user journeys, one shared academic workspace",5,"The administrator manages the analysis; a student sees only their linked record and personal estimate.")
textbox(s,.78,2.08,3.35,.24,"ADMINISTRATOR",10,BLUE,True,spacing=1)
paragraph(s,.78,2.43,3.43,1.48,"Can inspect the full dataset, compare models, manage student portal access, and review prediction history. Admin routes require a signed-in session.",17)
rule(s,4.32,2.08,4.32,5.98,LINE,1)
textbox(s,4.72,2.08,3.20,.24,"STUDENT",10,TEAL,True,spacing=1)
paragraph(s,4.72,2.43,3.32,1.48,"Can view only the linked source record, current estimate, general suggestions, and personal report. Students cannot open admin analytics or other reports.",17)
rule(s,8.18,2.08,8.18,5.98,LINE,1)
textbox(s,8.6,2.08,3.8,.24,"SHARED APPLICATION",10,BLUE,True,spacing=1)
paragraph(s,8.6,2.43,3.67,1.45,"Both roles use one Flask application. Separate permissions shape what each account can read and change.",17)
add_flow_node(s,.84,4.48,3.13,1.10,"Source CSV","Historical rows for analysis",PALE_BLUE)
add_flow_node(s,5.08,4.48,3.13,1.10,"Model + SQLite","Saved pipeline and operational history",PALE_TEAL)
add_flow_node(s,9.30,4.48,3.13,1.10,"Browser pages","Role-aware results and reports",PALE_AMBER)
arrow(s,3.97,5.02,5.08,5.02); arrow(s,8.21,5.02,9.30,5.02)
paragraph(s,.86,6.00,11.45,.55,"Passwords are hashed. The original Kaggle CSV remains the historical source; application-managed records and predictions are stored separately.",15,MUTED)

# 6. Overview dashboard
s=add_base("Application pages","Overview dashboard",6,"A quick summary of the dataset and the latest model-generated activity.")
for x,num,caption,col in [(.86,"100,000","source records",BLUE),(4.77,"60,024","low-risk estimates",TEAL),(8.70,"39,976","high-risk estimates",AMBER)]:
    textbox(s,x,2.14,3.15,.70,num,34,INK,True,font="Georgia")
    textbox(s,x+.03,2.91,3.15,.35,caption,14,MUTED,False)
    rect(s,x,3.38,.78,.055,col,col)
rule(s,4.28,2.12,4.28,3.60,LINE); rule(s,8.22,2.12,8.22,3.60,LINE)
rule(s,.82,4.03,12.42,4.03,LINE,1)
label(s,.86,4.34,"What the data tells us")
paragraph(s,.86,4.70,5.12,1.05,"Short observations are computed from the loaded CSV. They describe visible group patterns and use source statistics rather than fixed example text.",17)
label(s,6.65,4.34,"Recent predictions")
paragraph(s,6.65,4.70,5.45,1.05,"The recent-activity list reads saved prediction events from SQLite. Each entry shows the model and recorded outcome so an administrator can review prior estimates.",17)
rect(s,.86,6.05,11.5,.60,PALE_BLUE,PALE_BLUE,True)
textbox(s,1.08,6.17,11.05,.33,"Low and high estimates are predictions across source rows; they are not the same as the historical dropout labels.",14,INK,True,valign=MSO_ANCHOR.MIDDLE)

# 7. Student management
s=add_base("Application pages","Student records and individual profiles",7,"Historical CSV rows and application-managed edits are deliberately kept separate.")
label(s,.78,2.10,"Source records")
paragraph(s,.78,2.44,5.12,1.08,"The Students page shows selected dataset fields in a searchable, paginated table. The administrator can filter records and export the selected source fields as CSV.",17)
label(s,.78,3.85,"Application-managed records")
paragraph(s,.78,4.19,5.12,1.08,"Operational additions and edits are stored in SQLite, so changing an app record does not silently rewrite the original Kaggle CSV.",17)
label(s,.78,5.56,"Profile view")
paragraph(s,.78,5.90,5.12,.80,"A student profile brings academic indicators, available estimates, history and general suggestions into one report-style page.",16)
add_screenshot(s,SHOT_STUDENTS,6.18,2.22,6.12,3.79,"Actual project screen: searchable student source records")

# 8. Analytics
s=add_base("Application pages","Academic analytics and data quality",8,"Charts are selected from fields that exist in the loaded dataset.")
label(s,.78,2.05,"Record distribution")
paragraph(s,.78,2.42,5.45,1.15,"A distribution groups records by the value of one chosen field. For age, each bar is the count of students at that age; it does not show an average or a risk score.",17)
label(s,6.72,2.05,"Data quality")
paragraph(s,6.72,2.42,5.58,1.15,"Missing count and missing share show how many cells are blank in a field. Here the inspected source has zero missing cells and zero duplicate rows, so both figures are 0.",17)
rule(s,.8,4.15,12.45,4.15,LINE)
label(s,.82,4.43,"Correlation")
paragraph(s,.82,4.78,5.37,1.15,"Correlation summarizes how two numeric fields vary together. A positive relationship means they tend to rise together; a negative one means one tends to fall as the other rises. It does not prove cause and effect.",17)
label(s,6.72,4.43,"Identifier exclusion")
paragraph(s,6.72,4.78,5.55,1.15,"person_id is an identifier, not an academic measure. Including it in average-value or correlation charts would create misleading results, so it is excluded from those summaries.",17)
rect(s,.82,6.24,11.6,.48,PALE_BLUE,PALE_BLUE,True)
textbox(s,1.04,6.31,11.1,.30,"Presentation note: show one useful comparison at a time; a very large average across unlike fields has no clear academic interpretation.",13,INK,True,valign=MSO_ANCHOR.MIDDLE)

# 9. Risk prediction
s=add_base("Risk prediction","Three inputs produce a model estimate",9,"The shorter form uses the strongest, simplest indicators retained by the fitted classifier.")
for i,(n,t,b) in enumerate([
    ("1","Units failed","Counts academic units the student did not pass."),
    ("2","Missed deadlines","Counts missed submission deadlines."),
    ("3","Attendance rate","Represents attendance as a numeric rate or percentage.")]):
    yy=2.12+i*1.13
    textbox(s,.82,yy,.45,.42,n,19,TEAL,True,font="Georgia")
    textbox(s,1.42,yy,2.45,.35,t,17,INK,True)
    textbox(s,3.87,yy,2.9,.72,b,15,MUTED,False,spacing=1.08)
rule(s,.82,5.60,6.12,5.60,LINE)
paragraph(s,.82,5.82,5.63,.77,"On submit, the backend validates values, calls the saved pipeline, shows the predicted class and probability, and records the estimate.",15)
textbox(s,.84,6.58,5.77,.25,"This is not a guaranteed future outcome or causal finding.",12,RED,True)
add_screenshot(s,SHOT_RISK,6.55,2.15,5.84,3.22,"Actual project screen: compact three-field prediction form")
paragraph(s,6.57,5.66,5.75,.88,"The result panel reports the class, its probability and any matching rule-based suggestions. A prediction describes how the saved model classifies this input using patterns learned from the training set.",15,MUTED)

# 10. Recommendations
s=add_base("Risk prediction","Suggestions explain what a student could work on",10,"Recommendations are transparent rules over available indicators, not AI-generated advice.")
add_table(s,.78,2.12,11.72,3.50,[
    ["Observed indicator", "Example rule", "General suggestion"],
    ["Attendance rate", "Below 75%", "Plan a consistent attendance routine"],
    ["Units failed", "One or more", "Review difficult subjects with a mentor"],
    ["Missed deadlines", "Three or more", "Use a weekly assignment and deadline plan"],
    ["Assignment submission", "Below 75%", "Break work into smaller submission steps"],
    ["Stress / sleep / work hours", "High stress, short sleep, or long work hours", "Discuss workload and support options"]
], col_widths=[2.5,3.0,6.22], font_size=12)
paragraph(s,.85,5.95,11.5,.6,"Each suggestion appears only when its corresponding field is present and crosses the configured rule threshold. The rules are generic project logic, not clinically or institutionally validated cutoffs.",15,MUTED)

# 11. ML workflow
s=add_base("Machine learning","A leakage-safe training workflow",11,"Both models use the same training split and preprocessing, so the comparison is fair.")
steps=[("CSV + target","Read dropout; remove unusable target rows and exact duplicates."),("Feature selection","Use units_failed, missed_deadlines and attendance_rate; exclude person_id."),("Split 80:20","Stratify by class when possible; keep the test set held out."),("Preprocess","Impute missing values; scale numeric inputs in the fitted pipeline."),("Train + compare","Fit Decision Tree and Logistic Regression; score held-out data."),("Save bundle","Store preprocessing, models, labels, metrics and feature order with Joblib.")]
positions=[(.82,2.13),(4.82,2.13),(8.82,2.13),(.82,4.34),(4.82,4.34),(8.82,4.34)]
for (title,body),(x,y) in zip(steps,positions): add_flow_node(s,x,y,3.34,1.54,title,body, PAPER)
for x in [4.29,8.29]: arrow(s,x,2.88,x+.36,2.88)
rule(s,12.38,2.93,12.56,2.93,TEAL,2)
rule(s,12.56,2.93,12.56,5.10,TEAL,2)
arrow(s,12.56,5.10,12.23,5.10)
for x in [4.29,8.29]: arrow(s,x,5.08,x+.36,5.08)
paragraph(s,.86,6.30,11.7,.42,"The preprocessing is fitted only on training data through a Scikit-learn Pipeline and ColumnTransformer; the held-out records are not used to learn imputation or scaling values.",14,MUTED)

# 12. Model evaluation
s=add_base("Model evaluation","The two classifiers perform similarly on the held-out set",12,"The training script selects by weighted F1, then weighted recall. The administrator can switch the active model.")
add_metrics_chart(s,.72,2.02,6.05,3.90)
add_table(s,7.10,2.25,5.28,2.70,[
    ["Model","Accuracy","Precision w.","Recall w.","F1 w."],
    ["Decision Tree","74.33%","77.31%","74.33%","75.05%"],
    ["Logistic Regression","74.91%","77.06%","74.91%","75.52%"]
], col_widths=[2.05,.78,.94,.74,.77], font_size=11)
label(s,7.15,5.37,"How to read it")
paragraph(s,7.15,5.71,5.05,.92,"Accuracy is the share classified correctly. Precision asks how often positive predictions were right. Recall asks how many actual positives were found. F1 balances precision and recall.",15)
textbox(s,.82,6.43,11.55,.35,"The difference is modest. Weighted metrics account for class size, so per-class results and the confusion matrix still matter.",13,AMBER,True)

# 13. Confusion matrix
s=add_base("Model evaluation","Confusion matrix: correct and missed classifications",13,"Rows are actual dataset labels; columns are model predictions. Label mapping follows the current project configuration.")
add_table(s,.82,2.23,7.0,3.13,[
    ["Decision Tree","Predicted 0","Predicted 1"],
    ["Actual 0 · no dropout","10,009","3,590"],
    ["Actual 1 · dropout","1,544","4,857"]
], col_widths=[3.1,1.95,1.95], font_size=14)
label(s,8.25,2.20,"Read the four outcomes")
add_bullet(s,8.25,2.61,4.05,"10,009 actual 0 records were correctly predicted as 0.",15,h=.66)
add_bullet(s,8.25,3.35,4.05,"4,857 actual 1 records were correctly predicted as 1.",15,h=.66)
add_bullet(s,8.25,4.09,4.05,"3,590 actual 0 records were predicted as 1.",15,dot=AMBER,h=.66)
add_bullet(s,8.25,4.83,4.05,"1,544 actual 1 records were missed and predicted as 0.",15,dot=RED,h=.70)
paragraph(s,.86,5.86,11.5,.70,"This matrix is for the Decision Tree model. A false negative in the dropout class means an actual class-1 record was predicted as class 0; that is why class-specific recall deserves attention.",16,MUTED)

# 14. Feature importance
s=add_base("Model evaluation","The tree relies most on failed-unit count",14,"Feature importance describes how much the fitted Decision Tree used each input to make splits.")
add_feature_chart(s,.72,2.00,5.82,3.85)
paragraph(s,.84,5.95,5.55,.68,"Units failed contributes 70.8%; missed deadlines 16.8%; attendance 12.3%. Importance describes model behaviour, not cause and effect.",14,MUTED)
add_screenshot(s,SHOT_MODELS,6.82,2.14,5.62,3.49,"Actual project screen: Model Insights with metrics and tree importance")
paragraph(s,6.84,5.94,5.55,.72,"The live page lets an administrator choose the active classifier, compare held-out metrics, inspect the confusion matrix, and see this tree’s feature importance.",14,MUTED)

# 15. Storage and reports
s=add_base("Application services","Authentication, prediction history and reports",15,"The database stores operational activity while the Kaggle CSV remains the historical analytics source.")
add_table(s,.82,2.10,5.95,3.02,[
    ["SQLite table","What it stores"],
    ["admins","Admin usernames and password hashes"],
    ["student_accounts","Student login hash and linked person_id"],
    ["students","Optional application-managed records"],
    ["predictions","Label, probabilities, model, inputs and timestamp"]
], col_widths=[1.85,4.10], font_size=12)
label(s,7.25,2.12,"Report outputs")
paragraph(s,7.25,2.47,4.95,1.15,"An individual report combines student information, academic indicators, the latest linked model estimate and general suggestions. It can be printed or saved as PDF from the browser.",17)
label(s,7.25,4.06,"Data exports")
paragraph(s,7.25,4.41,4.95,1.08,"CSV export gives a portable copy of the selected source fields. The report and the export must be interpreted with the same caution as the model: source labels and estimates serve different purposes.",17)
rect(s,.84,5.74,11.5,.65,PALE_TEAL,PALE_TEAL,True)
textbox(s,1.04,5.88,11.1,.34,"Passwords are stored as hashes; the student portal is restricted to the account’s linked record.",15,INK,True,valign=MSO_ANCHOR.MIDDLE)

# 16. Architecture
s=add_base("System design","A small modular Flask application",16,"Each module has a clear responsibility that can be explained and maintained separately.")
add_flow_node(s,.78,2.25,2.45,1.65,"Browser UI","HTML, CSS, vanilla JS and Chart.js",PALE_BLUE)
add_flow_node(s,4.00,2.25,2.65,1.65,"Flask routes","Page views, JSON APIs, validation and sessions",PAPER)
add_flow_node(s,7.42,1.72,2.38,1.65,"Analytics","Pandas summaries from the source CSV",PALE_TEAL)
add_flow_node(s,7.42,3.76,2.38,1.65,"ML services","Preprocessing, saved model and prediction",PAPER)
add_flow_node(s,10.63,2.25,1.88,1.65,"Storage","CSV, Joblib and SQLite",PALE_AMBER)
arrow(s,3.23,3.05,4.00,3.05)
arrow(s,6.65,2.88,7.42,2.55)
arrow(s,6.65,3.28,7.42,4.48)
arrow(s,9.80,2.55,10.63,2.89)
arrow(s,9.80,4.48,10.63,3.30)
paragraph(s,.86,5.86,11.5,.74,"The top-level app wires routes and shared services. analytics/ owns source-file summaries; ml/ owns the training and inference pipeline; database/ owns parameterized SQLite operations; services/ contains recommendations and printable reports.",16,MUTED)

# 17. Limitations and next steps
s=add_base("Evaluation","What the results support, and what they cannot support",17,"The project is a working academic prototype; its scores should not be read as proof of future behaviour.")
label(s,.82,2.13,"What is demonstrated")
add_bullet(s,.84,2.50,5.55,"The supplied CSV loads with 100,000 rows, 34 columns, no detected missing cells and no duplicate rows.",16,h=.74)
add_bullet(s,.84,3.35,5.55,"Two basic classifiers run through a leakage-safe preprocessing pipeline and are compared on held-out data.",16,h=.74)
add_bullet(s,.84,4.20,5.55,"The web application separates source records from app operations and stores estimates with context.",16,h=.74)
rule(s,6.60,2.12,6.60,5.85,LINE,1)
label(s,7.02,2.13,"What needs caution",AMBER)
add_bullet(s,7.03,2.50,5.42,"The target code’s exact meaning should be confirmed against the dataset publisher’s documentation.",16,dot=AMBER,h=.74)
add_bullet(s,7.03,3.35,5.42,"Only three indicators enter the compact prediction model; other student fields are not model inputs.",16,dot=AMBER,h=.74)
add_bullet(s,7.03,4.20,5.42,"The data and thresholds are not institutionally validated; predictions are not causal or guaranteed.",16,dot=AMBER,h=.74)
rect(s,.84,5.88,11.45,.72,PALE_BLUE,PALE_BLUE,True)
textbox(s,1.06,6.03,11.0,.38,"Future work: verify labels with the source owner, validate thresholds with educators, and evaluate on a later time period if suitable data becomes available.",14,INK,True,valign=MSO_ANCHOR.MIDDLE)

# 18. Viva walkthrough
s=add_base("Demonstration","A short live-demo sequence",18,"This order explains the project from the record source through one individual estimate.")
demo=[("1  Overview","Show source-row count and how distributions summarize a selected field."),("2  Students","Search a record and explain why person_id is an identifier, not a model feature."),("3  Model insights","Compare the classifiers, confusion matrix and tree importance."),("4  Risk prediction","Enter failed units, missed deadlines and attendance; explain the estimate and probability."),("5  Report","Open the individual report and point out recommendations and the prediction disclaimer.")]
for i,(t,b) in enumerate(demo):
    yy=2.02+i*.82
    textbox(s,.84,yy,2.28,.35,t,17,BLUE,True)
    textbox(s,3.15,yy,8.85,.53,b,16,INK,False,spacing=1.10)
    if i<4: rule(s,.84,yy+.64,12.2,yy+.64,LINE,.7)
rect(s,.84,6.34,11.45,.47,INK,INK,True)
textbox(s,1.03,6.42,11.06,.28,"Key message: it organises evidence and estimates risk so people can offer support; it does not decide a student’s future.",14,WHITE,True,align=PP_ALIGN.CENTER,valign=MSO_ANCHOR.MIDDLE)

# 19. Closing / reference
s=add_base("Closing","Questions",19,"Thank you.",dark=True)
textbox(s,.82,2.18,5.35,.55,"Project reference",12,"B6C8CA",True)
paragraph(s,.82,2.62,7.0,1.20,"Student Academic Performance and Dropout Risk dataset, Kaggle. Local copy used for analysis: data/student_dataset.csv.",20,WHITE)
rule(s,.82,4.33,6.1,4.33,"52646C",1)
textbox(s,.82,4.70,7.2,.38,"Khushal Kumar  ·  Roll No. 231626",17,WHITE,True)
textbox(s,.82,5.26,7.2,.42,"Supervisor: Dr. Kushwant Singh  ·  HOD: Dr. Vipin Kumar",15,"D0DADC")
textbox(s,8.9,2.35,3.4,1.5,"Student\nPerformance\n& Risk",25,TEAL,True,font="Georgia",align=PP_ALIGN.RIGHT,spacing=1.12)

prs.core_properties.title = "Student Performance and Dropout Risk Analyser"
prs.core_properties.subject = "B.Tech CSE minor project viva presentation"
prs.core_properties.author = "Khushal Kumar"
prs.core_properties.keywords = "student performance, dropout risk, Flask, Decision Tree, Logistic Regression"
prs.save(OUT)
print(OUT)
