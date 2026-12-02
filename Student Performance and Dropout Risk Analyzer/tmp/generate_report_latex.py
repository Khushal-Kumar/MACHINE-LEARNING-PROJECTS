from pathlib import Path
import re
import shutil

from docx import Document
from docx.oxml.ns import qn
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.text.paragraph import Paragraph
from docx.table import Table

ROOT = Path(__file__).resolve().parents[1]
DOCX = ROOT / "Project_Report.docx"
OUT = ROOT / "Project_Report.tex"
ASSET_DIR = ROOT / "report_latex_assets"
ASSET_DIR.mkdir(exist_ok=True)

LOGO = ROOT / "tmp" / "cuh_logo_clean.png"
shutil.copy2(LOGO, ASSET_DIR / "cuh_logo.png")

doc = Document(DOCX)
rels = {}
image_no = 0
for rid, part in doc.part.related_parts.items():
    if "image" in getattr(part, "content_type", ""):
        image_no += 1
        ext = Path(str(part.partname)).suffix or ".png"
        name = f"figure_{image_no:02d}{ext}"
        (ASSET_DIR / name).write_bytes(part.blob)
        rels[rid] = name

def tex(s):
    replacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
        "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
        "“": "``", "”": "''", "‘": "`", "’": "'",
        "–": "--", "—": "---", "…": r"\ldots{}", "×": r"$\\times$",
        "→": r"$\\to$", "≤": r"$\\leq$", "≥": r"$\\geq$",
        "�": '"',
    }
    return "".join(replacements.get(ch, ch) for ch in s)

def paragraph_text(p):
    # Retain hard line breaks inside a paragraph.
    pieces = []
    for child in p._p.iterchildren():
        if child.tag == qn("w:r"):
            for item in child.iterchildren():
                if item.tag == qn("w:t"):
                    pieces.append(item.text or "")
                elif item.tag == qn("w:br"):
                    pieces.append("\n")
                elif item.tag == qn("w:tab"):
                    pieces.append("    ")
        elif child.tag == qn("w:hyperlink"):
            for item in child.iterchildren():
                for node in item.iterchildren():
                    if node.tag == qn("w:t"):
                        pieces.append(node.text or "")
    return "".join(pieces).strip()

def convert_text(s):
    # Use \url for web references; escape all ordinary text for pdfLaTeX.
    chunks = re.split(r"(https?://[^\s]+)", s)
    out = []
    for ch in chunks:
        if ch.startswith("http://") or ch.startswith("https://"):
            trail = ""
            while ch and ch[-1] in ".,;:":
                trail = ch[-1] + trail
                ch = ch[:-1]
            out.append(r"\url{" + ch.replace("%", r"\%") + "}")
            out.append(tex(trail))
        else:
            out.append(tex(ch).replace("\n", r"\\[2pt]"))
    return "".join(out)

def column_spec(n):
    width = 0.94 / max(1, n)
    return "|" + "|".join(r">{\raggedright\arraybackslash}p{" + f"{width:.3f}" + r"\textwidth}" for _ in range(n)) + "|"

def table_tex(table):
    rows = [[cell.text.replace("\n", " ").strip() for cell in row.cells] for row in table.rows]
    if not rows:
        return ""
    n = len(rows[0])
    lines = [r"\begingroup", r"\small", r"\setlength{\LTleft}{0pt}", r"\setlength{\LTright}{0pt}", r"\renewcommand{\arraystretch}{1.2}",
             r"\begin{longtable}{" + column_spec(n) + "}", r"\hline"]
    for ix, row in enumerate(rows):
        vals = [convert_text(v) for v in row]
        if ix == 0:
            vals = [r"\textbf{\color{white}" + v + "}" for v in vals]
            lines.append(r"\rowcolor{navy}")
        elif ix % 2 == 0:
            lines.append(r"\rowcolor{pale}")
        lines.append(" & ".join(vals) + r" \\\hline")
        if ix == 0:
            lines.extend([r"\endfirsthead", r"\hline", r"\rowcolor{navy}",
                          " & ".join(vals) + r" \\\hline", r"\endhead"])
    lines.extend([r"\end{longtable}", r"\endgroup", r"\vspace{-4pt}"])
    return "\n".join(lines)

parts = [r"""\documentclass[12pt]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{newtxtext,newtxmath}
\usepackage[a4paper,top=22mm,bottom=20mm,left=24mm,right=22mm]{geometry}
\usepackage{graphicx}
\usepackage[table]{xcolor}
\usepackage{array,longtable,tabularx,booktabs}
\usepackage{caption}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{enumitem}
\usepackage{float}
\usepackage{listings}
\usepackage[hidelinks]{hyperref}
\usepackage{url}
\definecolor{navy}{HTML}{253642}
\definecolor{blue}{HTML}{57728B}
\definecolor{teal}{HTML}{608E88}
\definecolor{pale}{HTML}{F2F5F5}
\definecolor{muted}{HTML}{697881}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\renewcommand{\arraystretch}{1.12}
\setlist[itemize]{itemsep=3pt,topsep=3pt,leftmargin=1.5em}
\setlist[enumerate]{itemsep=3pt,topsep=3pt,leftmargin=1.8em}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[R]{Page \thepage}
\renewcommand{\headrulewidth}{0pt}
\fancyfoot[C]{}
\titleformat{\section}{\Large\bfseries}{ }{0pt}{}
\titleformat{\subsection}{\large\bfseries}{ }{0pt}{}
\lstset{basicstyle=\ttfamily\small,frame=single,breaklines=true,columns=fullflexible}
\begin{document}
"""]

# Cover page. The official university seal is the only added cover element.
parts.append(r"""\begin{titlepage}
\thispagestyle{empty}
\centering
\vspace*{4mm}
\includegraphics[height=27mm,keepaspectratio]{report_latex_assets/cuh_logo.png}\\[5mm]
{\Large\bfseries INDIVIDUAL PROJECT REPORT\par}
\vspace{5mm}
ON\par
\vspace{5mm}
{\LARGE\bfseries STUDENT PERFORMANCE AND\\DROPOUT RISK ANALYSER\par}
\vspace{12mm}
{\large MINOR PROJECT\\[BT CS 704]\par}
\vspace{12mm}
Submitted in partial fulfilment of the requirements for the award of the degree of\\
Bachelor of Technology\\in\\Computer Science and Engineering\par
\vspace{10mm}
Submitted by\\[3mm]
{\large\bfseries Khushal Kumar\\Roll No. 231626\par}
\vspace{10mm}
Department of Computer Science and Engineering\\
School of Engineering and Technology\\
Central University of Haryana\\
Mahendragarh, Haryana\par
\vspace{8mm}
Project Supervisor: Dr. Kushwant Singh\\
Head of Department: Dr. Vipin Kumar\par
\vspace{8mm}
Semester VII $|$ Academic Session 2023--2027\\November 2026
\end{titlepage}
\setcounter{page}{2}
""")

body = list(doc._body._element.iterchildren())
cover_done = False
active_list = None
skip_chapter_title = False

def close_list():
    global active_list
    if active_list:
        parts.append(r"\end{" + active_list + "}")
        active_list = None

for idx, element in enumerate(body):
    if isinstance(element, CT_P):
        p = Paragraph(element, doc._body)
        raw = paragraph_text(p)
        page_break = bool(p._p.xpath('.//w:br[@w:type="page"]')) or bool(p.paragraph_format.page_break_before)
        pic_ids = [node.get(qn("r:embed")) for node in p._p.xpath(".//a:blip")]

        # The source Word report has a manually composed cover page; the LaTeX cover above replaces it.
        if not cover_done:
            if page_break:
                cover_done = True
                close_list()
                parts.append(r"\clearpage")
            continue

        if page_break:
            close_list()
            parts.append(r"\clearpage")
            continue

        if pic_ids:
            close_list()
            for rid in pic_ids:
                name = rels.get(rid)
                if name:
                    parts.append(r"\begin{figure}[H]\centering")
                    parts.append(r"\includegraphics[width=0.92\textwidth,height=95mm,keepaspectratio]{report_latex_assets/" + name + "}")
                    parts.append(r"\end{figure}")
            continue

        if skip_chapter_title:
            title = raw or ""
            close_list()
            parts.append(r"\clearpage\thispagestyle{plain}\vspace*{\fill}\begin{center}{\Large\bfseries " + convert_text(last_chapter) + r"\\[8mm]" + convert_text(title) + r"}\end{center}\vspace*{\fill}\clearpage")
            skip_chapter_title = False
            continue

        if raw.startswith("CHAPTER "):
            close_list()
            last_chapter = raw
            skip_chapter_title = True
            continue

        if not raw:
            close_list()
            continue

        style = p.style.name if p.style else "Normal"
        if style.startswith("List Bullet") or style.startswith("List Number"):
            list_type = "itemize" if style.startswith("List Bullet") else "enumerate"
            if active_list != list_type:
                close_list()
                parts.append(r"\begin{" + list_type + "}")
                active_list = list_type
            parts.append(r"\item " + convert_text(raw))
            continue
        close_list()

        if style == "Heading 1":
            parts.append(r"\section*{" + convert_text(raw) + "}")
        elif style == "Heading 2":
            parts.append(r"\subsection*{" + convert_text(raw) + "}")
        elif style == "Heading 3":
            parts.append(r"\paragraph{\textbf{" + convert_text(raw) + "}}")
        elif raw.startswith("Figure ") and re.match(r"Figure\s+\d+\.\d+\.", raw):
            parts.append(r"\begin{center}\small\textit{" + convert_text(raw) + r"}\end{center}")
        elif raw.startswith(("python ", ".\\.venv", "Open http://")):
            if raw.startswith("Open http://"):
                parts.append(convert_text(raw))
            else:
                parts.append(r"\begin{lstlisting}" + "\n" + raw + "\n" + r"\end{lstlisting}")
        else:
            parts.append(convert_text(raw) + "\n")

    elif isinstance(element, CT_Tbl):
        close_list()
        parts.append(table_tex(Table(element, doc._body)))

close_list()
if skip_chapter_title:
    parts.append(r"\clearpage\thispagestyle{plain}\vspace*{\fill}\begin{center}" + convert_text(last_chapter) + r"\end{center}\vspace*{\fill}\clearpage")
parts.append(r"\end{document}")
OUT.write_text("\n\n".join(parts), encoding="utf-8")
print(f"Created {OUT} with {len(rels)} extracted report figures and official logo asset.")
