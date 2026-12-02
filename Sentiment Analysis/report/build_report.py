"""Generate the student's summer training project report PDF."""
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'pdf'/'Sentiment_Analysis_Summer_Training_Report.pdf'
CERT=Path(r'C:\Users\KHUSHAL KUMAR\OneDrive\Desktop\DeepLearning Internship completion certificate.jpeg')
EVAL=ROOT/'models'/'saved_model'/'evaluation.json'
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,Table,TableStyle,Image,Preformatted,HRFlowable
from reportlab.platypus.tableofcontents import TableOfContents

INK=colors.HexColor('#22232b'); PURPLE=colors.HexColor('#6657b8'); MUTED=colors.HexColor('#666879'); GRID=colors.HexColor('#d8d8e0'); PALE=colors.HexColor('#f2f0f9')
S=getSampleStyleSheet()
S.add(ParagraphStyle(name='BodyR',fontName='Times-Roman',fontSize=10,leading=14,textColor=INK,alignment=TA_JUSTIFY,spaceAfter=7))
S.add(ParagraphStyle(name='LeftR',parent=S['BodyR'],alignment=TA_LEFT))
S.add(ParagraphStyle(name='ChapterR',fontName='Times-Bold',fontSize=21,leading=25,textColor=INK,spaceAfter=18,keepWithNext=True))
S.add(ParagraphStyle(name='SectionR',fontName='Times-Bold',fontSize=13,leading=16,textColor=PURPLE,spaceBefore=10,spaceAfter=5,keepWithNext=True))
S.add(ParagraphStyle(name='TitleR',fontName='Times-Bold',fontSize=23,leading=30,alignment=TA_CENTER,textColor=INK))
S.add(ParagraphStyle(name='CoverR',fontName='Times-Roman',fontSize=12,leading=17,alignment=TA_CENTER,textColor=INK))
S.add(ParagraphStyle(name='NameR',fontName='Times-Bold',fontSize=15,leading=19,alignment=TA_CENTER,textColor=INK))
S.add(ParagraphStyle(name='FrontR',fontName='Times-BoldItalic',fontSize=19,leading=23,alignment=TA_CENTER,textColor=INK,spaceAfter=16))
S.add(ParagraphStyle(name='CaptionR',fontName='Times-Italic',fontSize=9,leading=12,alignment=TA_CENTER,textColor=MUTED,spaceBefore=4,spaceAfter=9))
S.add(ParagraphStyle(name='CellR',fontName='Times-Roman',fontSize=8.5,leading=10.5,textColor=INK))
S.add(ParagraphStyle(name='HeadR',fontName='Times-Bold',fontSize=8.5,leading=10.5,textColor=colors.white))
S.add(ParagraphStyle(name='CodeR',fontName='Courier',fontSize=7.7,leading=10,leftIndent=5,rightIndent=5,backColor=PALE,borderColor=GRID,borderWidth=.5,borderPadding=8,spaceBefore=4,spaceAfter=8))

def p(text,style='BodyR'): return Paragraph(text,S[style])
def sec(title,text): return [p(title,'SectionR'),p(text)]
def tab(rows,widths):
    data=[[Paragraph(str(c),S['HeadR' if i==0 else 'CellR']) for c in row] for i,row in enumerate(rows)]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.45,GRID),('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),PURPLE),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)])); return t

class Doc(BaseDocTemplate):
    def __init__(self,path):
        super().__init__(str(path),pagesize=A4,leftMargin=25*mm,rightMargin=25*mm,topMargin=23*mm,bottomMargin=21*mm,title='Sentiment Analysis System — Summer Training Report',author='Khushal Kumar')
        f=Frame(self.leftMargin,self.bottomMargin,self.width,self.height,id='main',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
        self.addPageTemplates([PageTemplate(id='report',frames=f,onPage=self.chrome)])
    def chrome(self,c,doc):
        if doc.page==1:return
        c.saveState(); c.setStrokeColor(GRID); c.setLineWidth(.5); c.line(25*mm,A4[1]-16*mm,A4[0]-25*mm,A4[1]-16*mm)
        c.setFont('Times-Roman',8); c.setFillColor(MUTED); c.drawString(25*mm,A4[1]-12.5*mm,'SENTIMENT ANALYSIS SYSTEM'); c.drawRightString(A4[0]-25*mm,A4[1]-12.5*mm,'SUMMER TRAINING REPORT')
        c.line(25*mm,15*mm,A4[0]-25*mm,15*mm); c.drawCentredString(A4[0]/2,10*mm,str(doc.page-1)); c.restoreState()
    def afterFlowable(self,f):
        if isinstance(f,Paragraph) and f.style.name in ('ChapterR','SectionR'):
            level=0 if f.style.name=='ChapterR' else 1; title=f.getPlainText(); key=f'toc-{self.page}-{abs(hash(title))}'
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(title,key,level=level,closed=level>0); self.notify('TOCEntry',(level,title,self.page,key))

def add_cover(story):
    story.extend([Spacer(1,16*mm),p('Summer Training Project Report','TitleR'),p('on','CoverR'),Spacer(1,5*mm),p('Sentiment Analysis System:<br/>Product, Movie and Customer Reviews','TitleR'),Spacer(1,15*mm),p('Submitted by','CoverR'),Spacer(1,2*mm),p('KHUSHAL KUMAR','NameR'),p('(231626)','CoverR'),Spacer(1,9*mm),p('Under the guidance of','CoverR'),Spacer(1,3*mm),p('Dr. Vipin Kumar','NameR'),p('(Head of Department, CSE)','CoverR'),Spacer(1,14*mm),HRFlowable(width='45%',thickness=1,color=PURPLE,hAlign='CENTER'),Spacer(1,12*mm),p('Department of Computer Science &amp; Engineering','TitleR'),p('CENTRAL UNIVERSITY OF HARYANA','CoverR'),p('Jant-Pali, Mahendergarh-123031, Haryana','CoverR'),Spacer(1,5*mm),p('Six-Weeks Summer Training Programme 2026','CoverR'),p('Batch 2023-27','CoverR'),PageBreak()])

def add_front(story,toc):
    story.extend([p('Acknowledgements','FrontR'),p('I express my sincere gratitude to <b>Dr. Vipin Kumar</b>, Head of the Department of Computer Science &amp; Engineering, Central University of Haryana, for his guidance and encouragement. I am thankful to my faculty guide, <b>Mr. Anant Rajee Bara</b>, for valuable direction during the six-weeks summer training programme and while preparing this report.'),p('I gratefully acknowledge the Department of Computer Science &amp; Engineering, Central University of Haryana, for organizing the programme on <i>Applied Deep Learning: From Theory to Real World</i>. The sessions built a foundation in Python, data analysis, NLP, machine learning, and deep learning that helped me connect review classification concepts with a working application.'),p('I also thank the programme convenor, technical coordinator, resource persons, department staff, classmates, and everyone who contributed to the learning environment. Their explanations and feedback encouraged a systematic approach to data preparation, model evaluation, and software development.'),p('This report describes the Sentiment Analysis System developed for the project. Dataset provenance, three-class label mapping, measured model scores, and known limitations are documented in the following chapters.'),Spacer(1,10*mm),p('KHUSHAL KUMAR<br/>(231626)','LeftR'),PageBreak(),p('Completion Certificate','FrontR')])
    if CERT.exists():
        from PIL import Image as PIL
        dest=ROOT/'tmp'/'pdfs'/'khushal_certificate_landscape.jpg'; dest.parent.mkdir(parents=True,exist_ok=True)
        image=PIL.open(CERT).convert('RGB')
        if image.height>image.width:image=image.rotate(90,expand=True)
        image.save(dest,quality=95); w,h=image.size; scale=min((165*mm)/w,(112*mm)/h)
        story.extend([Spacer(1,18*mm),Image(str(dest),width=w*scale,height=h*scale),Spacer(1,8*mm),p('Certificate No. CUH/SoET/CSE/2026/65 · Programme: 11 June–22 July 2026','CaptionR')])
    story.extend([PageBreak(),p('Abstract','FrontR'),p('This report presents the design and implementation of the Sentiment Analysis System, a web application that classifies text reviews as Positive, Negative, or Neutral. It combines natural language processing, supervised machine learning, a Flask backend, SQLite persistence, and a responsive browser interface. Supported categories include Product, Movie, Restaurant, Customer feedback, and General.'),p('The classification pipeline uses TF-IDF unigram and bigram features and compares Logistic Regression with Multinomial Naive Bayes. Training uses the Stanford Sentiment Treebank five-class phrase trees. Original labels are reduced transparently: very negative and negative become Negative, neutral remains Neutral, and positive and very positive become Positive. The neutral class therefore comes from genuine annotations.'),p('On the untouched test split, Logistic Regression achieved 62.05% accuracy and 61.78% weighted F1; Multinomial Naive Bayes achieved 65.86% accuracy and 61.69% weighted F1. Selection uses development-set weighted F1, followed by refitting on the official splits for application inference. These scores are an academic baseline, not a guarantee of correctness.'),p('The application provides single-review prediction, CSV batch analysis and download, history-backed dashboard statistics, sentiment analytics, searchable and filterable history, and model evaluation. Input validation, upload size and row limits, parameterized database queries, and empty-state handling are included.'),PageBreak(),p('Contents','FrontR'),toc])

def chapter(story,title):story.extend([PageBreak(),p(title,'ChapterR')])

def add_body(story,ev):
    lr=ev['models']['Logistic Regression']; nb=ev['models']['Multinomial Naive Bayes']
    chapter(story,'Chapter 1 — Introduction')
    story.extend(sec('1.1 Background','Online reviews influence product selection, movie discovery, restaurant choice, and customer-service decisions. Reading large collections manually is time-consuming. Sentiment analysis applies NLP and supervised learning to identify polarity in text and summarize collections consistently.'))
    story.extend(sec('1.2 Project objective','The objective was to develop a locally runnable web application that predicts Positive, Negative, or Neutral sentiment from review text. The workflow includes obtaining a labeled corpus, normalizing text, comparing classifiers, saving a model pipeline, serving predictions through Flask, recording history in SQLite, and presenting results through a dashboard.'))
    story.extend(sec('1.3 Specific objectives','The objectives are to build a three-class classifier with authentic neutral annotations; compare Logistic Regression with Multinomial Naive Bayes; support single and CSV batch prediction; persist analysis history; provide real analytics and evaluation; and document setup, dataset provenance, and limitations.'))
    story.extend(sec('1.4 Scope and relevance to CSE','The project combines Python, data processing, NLP, machine learning, database systems, web development, software validation, and interface design. It demonstrates how a trained model can be packaged as a usable application. Although several review categories are supported, the classifier was trained on movie-review language, limiting transfer to other domains.'))

    chapter(story,'Chapter 2 — Programme and Project Profile')
    story.extend(sec('2.1 Training programme','The project is presented in the context of the Six-Weeks Summer Training Programme on Applied Deep Learning: From Theory to Real World, organized in hybrid mode by the Department of CSE, Central University of Haryana. The supplied certificate records 11 June to 22 July 2026 and the location as CUH, Mahendergarh.'))
    story.extend(sec('2.2 Department profile','The Department of Computer Science &amp; Engineering at Central University of Haryana conducts academic teaching and technical training in computing. The programme introduces Python, data analysis, NLP, neural networks, deep-learning architectures, and Transformers. This provides useful context for a review-classification application based on NLP and machine learning.'))
    story.extend(sec('2.3 Problem statement','Reviewers express opinions in free-form language, where spelling, punctuation, negation, and context affect polarity. A useful system must accept text reliably, transform it consistently, return a clear prediction, and avoid fabricated statistics. It must preserve Neutral as a distinct class and report model performance honestly.'))
    story.extend(sec('2.4 Functional scope','The app is intended for academic demonstration and exploration of small review sets. It runs locally, stores history in SQLite, and processes CSV uploads synchronously within configured limits. It does not provide identity management, production-scale deployment, or domain-specific validation for every category.'))
    story.extend([p('Table 2.1: Functional scope','CaptionR'),tab([['Area','Included capability'],['Input','Single review or CSV with a review-text column'],['Classes','Positive, Negative, Neutral'],['Categories','Product, Movie, Restaurant, Customer feedback, General'],['Persistence','SQLite analysis history'],['Outputs','Prediction, confidence, charts, evaluation, downloadable CSV'],['Limits','8 MB upload; 5,000 CSV rows; 10,000 characters per single review']],[36*mm,114*mm])])

    chapter(story,'Chapter 3 — Internship Details and Methodology')
    story.extend([p('Table 3.1: Programme and guidance details','CaptionR'),tab([['Item','Details'],['Programme','Six-Weeks Summer Training: Applied Deep Learning: From Theory to Real World'],['Duration','11 June 2026 – 22 July 2026'],['Mode / location','Hybrid; Central University of Haryana, Mahendergarh'],['Head of Department','Dr. Vipin Kumar, Department of CSE'],['Faculty guide','Mr. Anant Rajee Bara, Assistant Professor, Department of CSE'],['Technical coordinator','Dr. Vishal Passricha, Department of CSE'],['Participant','Khushal Kumar · Roll No. 231626'],['Certificate number','CUH/SoET/CSE/2026/65']],[42*mm,108*mm]),Spacer(1,5*mm)])
    story.extend(sec('3.1 Methodology','Work proceeded in stages. The need for a genuine neutral class was established, the SST source and published splits were inspected, and five original sentiment levels were mapped transparently into three labels. Text normalization and TF-IDF were implemented, then two classifiers were compared. The higher-development-F1 pipeline was selected. Flask routes, database persistence, upload handling, templates, charts, and evaluation views were integrated and verified.'))
    story.extend(sec('3.2 Tools and technologies','Python 3.12 provides the runtime. Flask handles routes and templates; Pandas parses CSV files; scikit-learn provides TF-IDF, pipelines, classifiers, and evaluation; Joblib saves the model; SQLite stores history. HTML5, CSS3, Bootstrap 5, JavaScript, and Chart.js implement the interface. TF-IDF tokenization is used, and stopwords are retained so negations such as “not” remain meaningful.'))
    story.extend(sec('3.3 Training workflow','The training program downloads the official split files when absent, reconstructs sentence text from labeled tree leaves, maps root labels into three classes, fits and compares model pipelines, writes an evaluation JSON file, and saves the chosen model. Flask loads this artifact for single and batch inference.'))

    chapter(story,'Chapter 4 — Work Undertaken')
    story.extend(sec('4.1 System architecture','The system has four cooperating parts: a browser presentation layer, Flask route handlers, a serialized scikit-learn pipeline, and SQLite persistence. Pandas reads and validates CSV files. Dashboard charts use aggregate values queried from stored predictions, so displayed counts correspond to actual application activity.'))
    from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon
    d=Drawing(465,105); boxes=[(3,'Browser UI','HTML · CSS · JS'),(119,'Flask app','routes · validation'),(235,'ML pipeline','TF-IDF · classifier'),(351,'SQLite','analysis history')]
    for x,title,sub in boxes:
        d.add(Rect(x,28,104,52,rx=7,ry=7,fillColor=PALE,strokeColor=PURPLE,strokeWidth=1)); d.add(String(x+52,59,title,textAnchor='middle',fontName='Times-Bold',fontSize=9,fillColor=INK)); d.add(String(x+52,43,sub,textAnchor='middle',fontName='Times-Roman',fontSize=7,fillColor=MUTED))
    for x in [107,223,339]:d.add(Line(x,54,x+12,54,strokeColor=PURPLE,strokeWidth=1.2)); d.add(Polygon([x+12,54,x+7,57,x+7,51],fillColor=PURPLE,strokeColor=PURPLE))
    story.extend([d,p('Figure 4.1: High-level application architecture','CaptionR')])
    story.extend(sec('4.2 Dataset and three-class labels','The training program obtains Stanford Sentiment Treebank fiveclass files from the Stanford NLP repository. Each line is a labeled parse tree. The implementation reads the root label and reconstructs text from leaf tokens. Labels 0 and 1 map to Negative; label 2 remains Neutral; labels 3 and 4 map to Positive. This reduction uses genuine fine-grained annotations; neutral examples are not generated. The official splits contain 8,544 training, 1,101 development, and 2,210 test examples.'))
    story.extend([p('Table 4.1: SST-5 label mapping','CaptionR'),tab([['Original label','Meaning','System class'],['0','Very negative','Negative'],['1','Negative','Negative'],['2','Neutral','Neutral'],['3','Positive','Positive'],['4','Very positive','Positive']],[45*mm,55*mm,50*mm])])
    story.extend(sec('4.3 Text preprocessing and feature extraction','The shared preprocessing function unescapes HTML, removes HTML tags, replaces URLs with a URL token, lowercases text, and normalizes whitespace. TF-IDF tokenizes text and extracts unigrams and bigrams, with sublinear term frequency, minimum document frequency two, and at most 180,000 features. Stopwords are retained because function words, especially negations, can reverse sentiment.'))
    story.extend(sec('4.4 Model training and selection','Both pipelines share one TF-IDF configuration. Logistic Regression uses balanced class weights and an increased iteration limit; Multinomial Naive Bayes uses additive smoothing. Both are fitted on the official training split and evaluated on development data. Selection uses development weighted F1. Final test metrics are calculated separately, after which the selected model is refit on all published splits for application inference.'))
    story.extend(sec('4.5 Single review analysis','The single-analysis page accepts up to 10,000 characters and a category from a fixed allowlist. Empty text and invalid categories are rejected. The model returns a prediction and class probabilities; the largest probability is displayed as confidence. An explanation accompanies the result, and review, class, confidence, category, and timestamp are saved in SQLite.'))
    story.extend(sec('4.6 Bulk CSV analysis','The bulk page accepts CSV files up to 8 MB and 5,000 rows. Pandas reads the file in memory. The app detects common review-column names or accepts an explicit selection, removes empty rows, validates category, and predicts each review. Results enter history and can be downloaded with review, category, predicted sentiment, and confidence. The uploaded source file is not retained.'))
    story.extend(sec('4.7 Analytics and history','The dashboard shows totals and sentiment counts from SQLite. Distribution, activity, sentiment, and category charts use database-backed values. History supports search, sentiment/category filters, row deletion, and clear-history. Parameterized SQL is used for database operations.'))
    story.extend(sec('4.8 User interface','A dark theme with purple, blue, and cyan accents is applied to responsive cards, a collapsible sidebar, prediction indicators, alerts, and Chart.js graphics. Form submission shows a loading state. The layout adapts for mobile widths, and CSV selection supports drag-and-drop or a file picker.'))

    chapter(story,'Chapter 5 — Model Evaluation and Results')
    story.extend(sec('5.1 Evaluation protocol','Accuracy, weighted precision, weighted recall, weighted F1, confusion matrices, and class-level scores are calculated with scikit-learn. Both models use the training split. Development weighted F1 selects the estimator. The tables report the untouched test split before final refit.'))
    story.extend([p('Table 5.1: Held-out test-set comparison','CaptionR'),tab([['Model','Accuracy','Weighted precision','Weighted recall','Weighted F1'],['Logistic Regression',f"{lr['accuracy']*100:.2f}%",f"{lr['precision']*100:.2f}%",f"{lr['recall']*100:.2f}%",f"{lr['f1']*100:.2f}%"],['Multinomial Naive Bayes',f"{nb['accuracy']*100:.2f}%",f"{nb['precision']*100:.2f}%",f"{nb['recall']*100:.2f}%",f"{nb['f1']*100:.2f}%"]],[42*mm,26*mm,29*mm,29*mm,24*mm]),p(f"Development weighted F1 selected <b>{ev['selected_model']}</b> for final refitting. Test scores indicate useful baseline performance but also show class confusion. Confidence percentages are model probabilities, not calibrated guarantees.")])
    for title,model in [('Table 5.2: Logistic Regression confusion matrix',lr),('Table 5.3: Multinomial Naive Bayes confusion matrix',nb)]:
        story.extend([p(title+' (actual rows; predicted columns)','CaptionR'),tab([['Actual / predicted','Negative','Neutral','Positive']]+[[cl]+[str(v) for v in row] for cl,row in zip(ev['classes'],model['confusion_matrix'])],[48*mm,34*mm,34*mm,34*mm])])
    rows=[['Class','LR precision','LR recall','LR F1','NB precision','NB recall','NB F1']]
    for cl in ev['classes']:
        a=lr['classification_report'][cl]; b=nb['classification_report'][cl]
        rows.append([cl,*[f"{a[k]:.3f}" for k in ('precision','recall','f1-score')],*[f"{b[k]:.3f}" for k in ('precision','recall','f1-score')]])
    story.extend([p('Table 5.4: Per-class test report','CaptionR'),tab(rows,[26*mm,23*mm,20*mm,20*mm,23*mm,20*mm,20*mm])])
    story.extend(sec('5.2 Interpretation','Positive and negative reviews often contain clear polarity words, while neutral examples overlap with both. The movie phrase corpus also differs from longer product or service feedback. A confident model can still misclassify ambiguous or out-of-domain text. Domain-specific data, probability calibration, and error analysis are appropriate next steps.'))
    story.extend(sec('5.3 Application behavior','A prediction is stored only after valid input reaches the trained model. Summary cards and charts are query-backed. Bulk output includes class and confidence for every non-empty review. With no history, the application displays zero counts and empty chart states rather than sample statistics.'))

    chapter(story,'Chapter 6 — Challenges and Solutions')
    story.extend([p('Table 6.1: Main challenges and responses','CaptionR'),tab([['Challenge','Implementation response'],['Authentic neutral class','Use the original five-level SST annotations and retain its neutral class.'],['Phrase-tree data format','Parse root labels and reconstruct sentences from leaf tokens.'],['Evaluation leakage','Select on development F1 and report on the separate test split.'],['Consistent preprocessing','Share and serialize an importable preprocessing function.'],['Variable CSV uploads','Validate file type, size, row limit, review column, category, and empty values.'],['Truthful analytics','Calculate charts from SQLite records and render empty states.'],['Database safety','Use parameterized SQL, bounded inputs, template escaping, and in-memory file parsing.']],[48*mm,102*mm])])
    story.extend(sec('6.1 Model limitations','The training corpus consists of movie-review phrases and may not represent product defects, restaurant service, or customer-support language. Grouping five fine-grained labels into three classes loses intensity. TF-IDF models context less deeply than a transformer, and probabilities have not been calibrated. Predictions should be reviewed before consequential decisions.'))
    story.extend(sec('6.2 Engineering limitations','This is a local academic demonstration. It does not include user accounts, CSRF protection, asynchronous batch jobs, monitoring, or a database-retention policy. Bootstrap and Chart.js are loaded from CDNs. SQLite and Flask’s development server suit local demonstrations; production use requires operational hardening.'))

    chapter(story,'Chapter 7 — Learning Outcomes')
    story.extend(sec('7.1 Technical skills acquired','The project applies Python modularization, data cleaning, text feature engineering, supervised classification, train/development/test evaluation, confusion-matrix analysis, model serialization, Flask routing, input validation, SQLite operations, CSV parsing, Jinja templates, responsive CSS, JavaScript charting, and application verification. It shows that model development and software integration must be considered together.'))
    story.extend(sec('7.2 Professional practices','The work reinforces dataset provenance, repeatable training, explicit label definitions, input validation, useful error messages, and transparent model limitations. Separating training, inference, database, configuration, templates, and static assets improves review and maintainability.'))
    story.extend(sec('7.3 Learning from evaluation','A single metric does not explain model behavior. Precision, recall, F1, class-level scores, and confusion matrices show where errors occur. Selecting on development data and reporting a separate test result gives a more credible estimate of generalization.'))

    chapter(story,'Chapter 8 — Conclusion and Future Scope')
    story.extend(sec('8.1 Conclusion','The Sentiment Analysis System delivers an end-to-end academic application for three-class review analysis. It combines an authentic labeled corpus, TF-IDF, model comparison, a saved pipeline, validated single and batch prediction, SQLite history, analytics, and a responsive frontend. Held-out test scores and domain limitations are documented, making the project suitable for demonstration and further study.'))
    story.extend(sec('8.2 Future scope','Further development could add product- and restaurant-specific datasets; multilingual and code-mixed Hindi/English analysis; contextual transformer baselines; calibrated confidence; explanations of influential terms; asynchronous processing; authentication and access controls; CSRF protection; database migrations; PDF analytics export; and managed hosting. Annotation, privacy, and bias reviews would be needed before operational use.'))
    story.extend(sec('8.3 Suggestions for future students','Confirm dataset provenance and label semantics before training. Keep training, development, and test roles separate. Start with a simple baseline, preserve identical preprocessing for training and inference, validate ordinary and invalid inputs, and inspect misclassified neutral examples instead of relying only on accuracy.'))

    chapter(story,'References')
    refs=[
      '[1] Stanford NLP Group. <i>Sentiment Treebank (SST), fiveclass phrase trees and original data splits.</i> https://github.com/stanfordnlp/sentiment-treebank (accessed 26 November 2026).',
      '[2] R. Socher, A. Perelygin, J. Wu, J. Chuang, C. D. Manning, A. Y. Ng, and C. Potts. Recursive Deep Models for Semantic Compositionality Over a Sentiment Treebank. <i>Proceedings of EMNLP</i>, 2013.',
      '[3] F. Pedregosa et al. Scikit-learn: Machine Learning in Python. <i>Journal of Machine Learning Research</i>, 12:2825–2830, 2011.',
      '[4] Scikit-learn Developers. <i>Text feature extraction and model evaluation documentation.</i> https://scikit-learn.org/stable/ (accessed 26 November 2026).',
      '[5] Pallets Projects. <i>Flask Documentation.</i> https://flask.palletsprojects.com/ (accessed 26 November 2026).',
      '[6] Python Software Foundation. <i>Python 3 Documentation.</i> https://docs.python.org/3/ (accessed 26 November 2026).',
      '[7] SQLite Consortium. <i>SQLite Documentation.</i> https://www.sqlite.org/docs.html (accessed 26 November 2026).',
      '[8] pandas Development Team. <i>pandas Documentation.</i> https://pandas.pydata.org/docs/ (accessed 26 November 2026).',
      '[9] Chart.js Contributors. <i>Chart.js Documentation.</i> https://www.chartjs.org/docs/latest/ (accessed 26 November 2026).']
    story.extend([p(r,'LeftR') for r in refs])

    chapter(story,'Appendix A — Project Structure and Execution')
    files=['app.py                         Flask routes and validation','config.py                      Paths, upload limits, environment settings','database/database.py           SQLite persistence and summary queries','models/train_model.py          SST download, training and evaluation','models/preprocessing.py        Shared text normalization','models/predict.py              Saved model loading and inference','models/saved_model/            Joblib model and evaluation.json','dataset/                       SST split files and example CSV files','templates/                     Jinja interface pages','static/css/style.css           Responsive dark interface','static/js/main.js              Charts and UI interactions']
    story.extend([p('The source code is organized by responsibility. Training downloads official splits when absent, evaluates both classifiers, and writes model and evaluation artifacts. Flask initializes SQLite and serves the local dashboard.'),Preformatted('\n'.join(files),S['CodeR']),p('Windows execution commands','SectionR'),Preformatted('py -m venv .venv\n.venv\\Scripts\\Activate.ps1\npip install -r requirements.txt\npython models/train_model.py\npython app.py\nOpen http://127.0.0.1:5000/',S['CodeR']),p('The trained model and downloaded data are supplied in the project workspace. Retraining requires internet access for the source split files. SQLite initializes automatically. The default secret is intended for local development only.')])

    chapter(story,'Appendix B — Example Review Inputs')
    story.extend([p('These examples demonstrate the expected review format. They are sample text, not the labeled evaluation data.'),tab([['Category','Example review text'],['Product','The headphones sound crisp and the battery lasts all day.'],['Movie','The story was moving and the performances were excellent.'],['Restaurant','The meal was fine and the service was neither quick nor slow.'],['Customer feedback','Support resolved my issue quickly and kept me updated.'],['General','This was a frustrating experience from start to finish.']],[38*mm,112*mm]),Spacer(1,7*mm),p('Example CSV header: review,category. The application detects common review-column names or accepts an explicit selection. Result files include predicted_sentiment and confidence_percent.'),p('Appendix C — Dataset and Model Artifacts','SectionR'),p(f"The evaluation report records {ev['train_rows']:,} training, {ev['dev_rows']:,} development, and {ev['test_rows']:,} test examples. The trained scikit-learn pipeline is serialized as a Joblib artifact. Downloaded split files are retained under dataset/ for reproducible training.")])

def build():
    ev=json.loads(EVAL.read_text(encoding='utf-8'))
    toc=TableOfContents(); toc.levelStyles=[ParagraphStyle(name='TOCChapter',fontName='Times-Bold',fontSize=10.5,leading=16,textColor=INK,spaceBefore=5),ParagraphStyle(name='TOCSection',fontName='Times-Roman',fontSize=9,leading=13,leftIndent=18,textColor=MUTED)]
    story=[]; add_cover(story); add_front(story,toc); add_body(story,ev)
    OUT.parent.mkdir(parents=True,exist_ok=True); Doc(OUT).multiBuild(story)
    print(f'Created {OUT}')

if __name__=='__main__':build()
