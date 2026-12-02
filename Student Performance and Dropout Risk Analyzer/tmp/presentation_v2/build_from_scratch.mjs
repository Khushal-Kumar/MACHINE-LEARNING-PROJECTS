import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';

const root = 'C:/Users/KHUSHAL KUMAR/OneDrive/Desktop/Smart Student Performance Analyzer';
const buildDir = path.join(root, 'tmp/presentation_v2');
const outDir = path.join(root, 'final_output');
await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(outDir, { recursive: true });

const W = 1280, H = 720;
const C = {
  bg:'#F5F2EB', paper:'#FFFEFA', ink:'#263841', muted:'#647982', light:'#D8DED9',
  blue:'#58758D', teal:'#5C8C83', paleBlue:'#E8EEF1', paleTeal:'#E6EFEC',
  amber:'#B7823F', paleAmber:'#F4EDE0', red:'#A95D53', white:'#FFFFFF', gray:'#F0EFE9',
};
const FONT='Aptos', DISPLAY='Georgia';
const ppt = Presentation.create({slideSize:{width:W,height:H}});
const shots = {
  students:'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/codex-clipboard-2b254311-2c20-441c-9c06-a9ba5f8d0575.png',
  risk:'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/codex-clipboard-e115f240-c22f-4412-be6b-61f1e30ec073.png',
  models:'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/codex-clipboard-f39170b5-a7a9-4b49-81b6-52765d72be89.png',
  age:'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/codex-clipboard-5d20ed37-0695-406b-a178-9aecae1ca3da.png',
  quality:'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/codex-clipboard-b1c63cff-10c1-483d-988a-87c543013856.png',
  history:'C:/Users/KHUSHAL KUMAR/AppData/Local/Temp/codex-clipboard-cd443caf-8e80-4462-aff9-1628b05f6c03.png',
};
for (const [key,p] of Object.entries(shots)) await fs.access(p).catch(()=>{throw new Error(`Missing real project screenshot: ${key} ${p}`)});
const shotBytes = new Map(await Promise.all(Object.values(shots).map(async p=>[p,new Uint8Array(await fs.readFile(p))])));

function shape(slide, geom, x,y,w,h, fill='none', stroke='none', sw=0, name='') {
  return slide.shapes.add({geometry:geom,name,position:{left:x,top:y,width:w,height:h},fill,
    line:{style:'solid',fill:stroke,width:sw}});
}
function box(slide,x,y,w,h,fill,stroke=C.light,r=0) {
  return shape(slide,r?'roundRect':'rect',x,y,w,h,fill,stroke,stroke==='none'?0:1);
}
function text(slide,x,y,w,h,str,size=20,color=C.ink,bold=false,opts={}) {
  const s=shape(slide,'textbox',x,y,w,h,'none','none',0,opts.name||'');
  s.text=str;
  s.text.style={fontSize:`${size}px`,typeface:opts.font||FONT,color,bold,
    alignment:opts.align||'left',verticalAlignment:opts.valign||'top',wrap:'square',
    autoFit:'shrinkText',insets:opts.insets??0,lineSpacing:opts.leading||1.12};
  return s;
}
function rule(slide,x,y,w,color=C.light,h=1){ box(slide,x,y,w,h,color,'none'); }
function addImage(slide,file,x,y,w,h,alt){
  return slide.images.add({blob:shotBytes.get(file),contentType:'image/png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
function note(slide,txt){slide.speakerNotes.text=txt;}
function base(section,title,number,subtitle=''){
  const s=ppt.slides.add(); s.background.fill=C.bg;
  text(s,58,28,1080,19,section.toUpperCase(),12,C.blue,true,{leading:1});
  text(s,58,53,1160,54,title,36,C.ink,true,{font:DISPLAY,leading:1});
  if(subtitle) text(s,60,111,1150,35,subtitle,17,C.muted,false,{leading:1.08});
  rule(s,58,673,1164,C.light,1);
  text(s,60,684,900,18,'STUDENT PERFORMANCE & DROPOUT RISK ANALYSER  ·  KHUSHAL KUMAR',11,C.muted,true,{leading:1});
  text(s,1180,681,42,20,String(number).padStart(2,'0'),12,C.blue,true,{align:'right',leading:1});
  return s;
}
function para(s,x,y,w,h,copy,size=20,color=C.ink){return text(s,x,y,w,h,copy,size,color,false,{leading:1.18});}
function eyebrow(s,x,y,str,color=C.teal){return text(s,x,y,Math.max(80,Math.min(500,W-x-60)),20,str.toUpperCase(),12,color,true,{leading:1});}
function metric(s,x,y,w,big,label,detail,color=C.blue){
  text(s,x,y,w,47,big,34,C.ink,true,{font:DISPLAY,leading:1});
  text(s,x,y+49,w,23,label,16,color,true,{leading:1});
  text(s,x,y+76,w,53,detail,15,C.muted,false,{leading:1.17});
}
function bar(s,x,y,w,h,pct,color,label,value){
  text(s,x,y,w*.28,h,label,16,C.ink,false,{valign:'middle',leading:1});
  box(s,x+w*.29,y+6,w*.57,h-12,C.gray,'none',1);
  box(s,x+w*.29,y+6,w*.57*Math.max(0,Math.min(1,pct)),h-12,color,'none',1);
  text(s,x+w*.88,y,w*.12,h,value,15,C.ink,true,{align:'right',valign:'middle',leading:1});
}
function bullets(s,x,y,w,items,size=18,color=C.ink,gap=52){
  items.forEach((it,i)=>{
    const yy=y+i*gap; box(s,x,yy+6,7,7,C.teal,'none',1);
    para(s,x+20,yy,w-20,gap-5,it,size,color);
  });
}

// 01 — Cover
{
  const s=ppt.slides.add(); s.background.fill=C.ink;
  box(s,72,76,5,568,C.teal,'none');
  text(s,105,88,900,22,'B.TECH CSE  ·  MINOR PROJECT  ·  BT CS 704',13,'#B8C8C6',true,{leading:1});
  text(s,105,168,970,140,'Student Performance &\nDropout Risk Analyser',52,C.white,true,{font:DISPLAY,leading:1.02});
  text(s,108,338,870,60,'A clear walkthrough of the dataset, web application and explainable risk model',23,'#D9E1DF',false,{leading:1.2});
  rule(s,108,485,1060,'#53656C',1);
  text(s,108,514,590,70,'Khushal Kumar  ·  Roll No. 231626\nCentral University of Haryana, Mahendragarh',17,C.white,true,{leading:1.3});
  text(s,760,514,405,70,'Supervisor: Dr. Kushwant Singh\nHOD: Dr. Vipin Kumar',16,'#D9E1DF',false,{align:'right',leading:1.3});
  text(s,108,630,900,20,'SEMESTER 7  ·  ACADEMIC SESSION 2023–2027',12,'#B8C8C6',true,{leading:1});
  note(s,'Namaste. Mera project Student Performance and Dropout Risk Analyser hai. Is presentation mein main dataset, application ke main pages, model ka training process, evaluation aur limitations ko step by step explain karunga. Yeh system academic support ke liye estimate deta hai; yeh kisi student ke future ka final decision nahi leta.');
}
// 02 — What it does
{
  const s=base('Project at a glance','One project, three practical jobs',2,'The application turns a large academic CSV into a searchable, explainable support view.');
  const x=[60,465,870];
  eyebrow(s,x[0],190,'01  Explore the data');
  para(s,x[0],222,330,128,'Review source records, distributions and data quality without editing the original dataset.',21);
  rule(s,416,190,1,C.light,330);
  eyebrow(s,x[1],190,'02  Estimate risk');
  para(s,x[1],222,330,128,'Use three academic indicators with a trained classifier to estimate the dropout label and probability.',21);
  rule(s,821,190,1,C.light,330);
  eyebrow(s,x[2],190,'03  Support a review');
  para(s,x[2],222,340,128,'Show the estimate with its limits, relevant rule-based suggestions and a report that a person can discuss with the student.',21);
  box(s,60,420,1160,150,C.paleBlue,'none',1);
  text(s,88,445,150,26,'PROJECT OUTPUT',12,C.blue,true,{leading:1});
  para(s,88,478,1065,64,'A reviewer can move from a source record to a model estimate, see how the models performed, and decide whether a supportive conversation is useful.',22);
  note(s,'Is project ke teen core kaam hain. Pehla, data ko explore karna. Doosra, trained model se risk estimate lena. Teesra, estimate ke context mein general support suggestions dena. Main yeh emphasize karunga ki application staff ki madad karta hai, unki jagah decision nahi leta.');
}
// 03 — Problem and objectives
{
  const s=base('Why this project','From a spreadsheet to a reviewable signal',3,'The goal is to make academic patterns easier to inspect, while keeping the output understandable.');
  eyebrow(s,70,183,'The problem');
  para(s,70,215,500,185,'A file with 100,000 rows is hard to scan manually. Searching for a student, comparing indicators, checking data quality and reviewing a possible risk case all take time when the work stays inside a spreadsheet.',21);
  rule(s,625,184,1,C.light,335);
  eyebrow(s,680,183,'The project response');
  para(s,680,215,510,185,'The Flask application provides a browser interface for records and analytics. A small scikit-learn pipeline estimates the target from three indicators, and the result is stored so it can be reviewed later.',21);
  box(s,70,478,1120,112,C.paleTeal,'none',1);
  text(s,96,496,220,20,'DESIGN PRINCIPLE',12,C.teal,true,{leading:1});
  para(s,96,526,1040,44,'Explain the evidence, show uncertainty, and leave the final support decision to a human reviewer.',22,C.ink);
  note(s,'Problem statement ko is tarah samjha sakta hoon: spreadsheet records store kar sakti hai, lekin itne bade dataset mein patterns dhoondhna aur har student ko quickly review karna mushkil hota hai. Isliye maine pages, analytics aur basic ML model ko ek application mein joda.');
}
// 04 — Dataset facts
{
  const s=base('Dataset and target','The model starts with the supplied Kaggle CSV',4,'The actual local file was inspected before training; values below are computed from that file.');
  metric(s,70,190,225,'100,000','student rows','One row per person_id in the supplied file.',C.blue);
  metric(s,365,190,210,'34','source columns','Includes academic, engagement and context fields.',C.teal);
  metric(s,645,190,210,'22','student-view fields','The requested subset shown on student pages.',C.amber);
  metric(s,925,190,260,'1 binary target','dropout','0 = no dropout label; 1 = dropout label, as configured in this project.',C.red);
  rule(s,70,358,1125,C.light,1);
  eyebrow(s,72,389,'Observed target distribution');
  bar(s,72,426,1060,42,0.67996,C.blue,'0 · No dropout label','67,996');
  bar(s,72,478,1060,42,0.32004,C.amber,'1 · Dropout label','32,004');
  text(s,72,547,1110,48,'The target meaning follows the project configuration and dataset field name. It should be checked against the dataset publisher’s documentation before institutional use.',15,C.muted,false,{leading:1.18});
  note(s,'CSV ko directly inspect kiya: 100,000 rows, 34 columns. Application student view mein 22 selected fields dikhata hai. Model target `dropout` hai. Is file mein 0 ke 67,996 aur 1 ke 32,004 records hain. Project configuration 0 ko no dropout aur 1 ko dropout label manta hai, lekin Kaggle documentation se semantics verify karna real-world use se pehle zaroori hai.');
}
// 05 — Fields
{
  const s=base('Data understanding','What the 22 visible fields represent',5,'The project separates identity/context from academic activity and keeps the target out of the student table.');
  eyebrow(s,65,182,'Identity and context');
  para(s,65,214,340,186,'person_id identifies a source row. Age, gender, nationality and disability_status describe basic context. Family income, scholarship, part-time work, course type and study mode add background that may help a human interpret a record.',18);
  rule(s,438,185,1,C.light,365);
  eyebrow(s,482,182,'Academic progress');
  para(s,482,214,340,186,'Semester and units_enrolled, units_passed and units_failed describe course progress. attendance_rate and assignments_submitted_rate summarize participation and submitted work.',18);
  rule(s,855,185,1,C.light,365);
  eyebrow(s,895,182,'Engagement and wellbeing');
  para(s,895,214,300,186,'Library visits, extracurricular activity, missed deadlines, stress level and sleep hours offer additional context for support conversations.',18);
  box(s,65,485,1130,102,C.paleAmber,'none',1);
  text(s,88,505,200,20,'MODEL INPUTS',12,C.amber,true,{leading:1});
  para(s,88,537,1050,37,'For the current saved model, only units_failed, missed_deadlines and attendance_rate are used. person_id is never a predictive feature.',19);
  note(s,'Dataset mein bahut saare fields hain, lekin model mein sirf teen selected inputs hain. person_id identifier hai, isliye usse model aur numeric analytics se exclude kiya gaya. Baaki fields records aur profile context mein dikh sakte hain, lekin current trained model un par depend nahi karta.');
}
// 06 — Quality & EDA screenshot
{
  const s=base('Exploratory analysis','Quality checks before interpreting the numbers',6,'This page answers whether basic completeness or duplication issues were present in the inspected source.');
  addImage(s,shots.quality,62,180,650,386,'Actual project screenshot: source field missing-value table');
  eyebrow(s,770,187,'What the check found');
  text(s,770,228,325,50,'0',38,C.teal,true,{font:DISPLAY,leading:1});
  para(s,770,278,360,60,'missing cells across the inspected CSV',18);
  text(s,770,355,325,50,'0',38,C.teal,true,{font:DISPLAY,leading:1});
  para(s,770,405,360,60,'duplicate rows in the source file',18);
  para(s,770,500,360,70,'A clean missing-value check does not prove that every value is correct. Range checks and confirmation of field meaning still matter.',17,C.muted);
  note(s,'Data quality page har field ka type, missing count aur missing share show karti hai. Actual CSV mein missing count zero hai, aur duplicate rows bhi zero hain. Iska matlab hai ki in basic checks ke hisaab se data complete hai; iska matlab yeh nahi ki har value logically sahi hai.');
}
// 07 — Distribution screenshot
{
  const s=base('Exploratory analysis','A distribution shows how records are spread',7,'The age histogram is a count by age, not a performance score or prediction.');
  addImage(s,shots.age,58,180,760,410,'Actual project screenshot: age record distribution');
  rule(s,860,187,1,C.light,378);
  eyebrow(s,905,190,'How to read it');
  para(s,905,224,285,105,'Each bar counts the students whose age matches the horizontal-axis value. The tallest bar marks the most common age in the file.',19);
  eyebrow(s,905,365,'Why it is useful');
  para(s,905,399,285,115,'A distribution can reveal unusual values, concentration and spread. The same view can be used for other appropriate fields, but not for person_id.',19);
  text(s,60,610,1110,24,'Record distribution is descriptive: it summarises what is present in the CSV; it does not explain why a pattern occurred.',14,C.muted,false,{leading:1});
  note(s,'Histogram mein X-axis age aur Y-axis record count hai. Udaharan ke liye age 21 par bar batata hai ki dataset mein kitne students 21 years ke hain. Ye average nahi hai, aur na hi risk prediction. Distribution se humein range aur concentration samajh aata hai.');
}
// 08 — Architecture
{
  const s=base('How the application works','A simple path from file to student-support review',8,'Each module has one job, so the workflow stays straightforward to explain and maintain.');
  const steps=[
    ['CSV','Historical student data\n100k rows · 34 columns'],
    ['Analysis','Pandas checks, summaries\nand distributions'],
    ['ML pipeline','Preprocessing + classifier\ntrained on a holdout split'],
    ['Flask app','Pages, validation, APIs\nand role checks'],
    ['SQLite','Accounts, operational edits\nand prediction history'],
  ];
  const sx=[65,310,555,800,1045];
  steps.forEach((a,i)=>{
    box(s,sx[i],231,178,172,i%2?C.paper:C.paleBlue,'none',1);
    text(s,sx[i]+18,252,140,31,a[0],21,C.ink,true,{font:DISPLAY,leading:1});
    para(s,sx[i]+18,303,145,78,a[1],15,C.muted);
    if(i<steps.length-1){box(s,sx[i]+187,314,42,2,C.teal,'none');box(s,sx[i]+222,308,8,14,C.teal,'none');}
  });
  rule(s,65,447,1120,C.light,1);
  eyebrow(s,68,474,'Important separation');
  para(s,68,509,515,76,'The Kaggle CSV stays the historical source for analysis and training. App-created operational records and prediction events are kept separately in SQLite.',18);
  eyebrow(s,656,474,'Why this matters');
  para(s,656,509,520,76,'A prediction does not silently change the source data, and editing an application record does not rewrite the original CSV.',18);
  note(s,'System architecture mein CSV source se Pandas analysis aur scikit-learn pipeline tak data jata hai. Flask web routes interface aur validation handle karte hain. SQLite mein student accounts, optional operational records aur predictions store hote hain. Historical CSV aur operational data alag rakhe gaye hain.');
}
// 09 — Pages and roles
{
  const s=base('Application structure','Two access levels, separate responsibilities',9,'Administrator pages support review and management; the student portal is limited to its linked record.');
  eyebrow(s,72,190,'Administrator workspace',C.blue);
  para(s,72,225,460,82,'Overview · Students · Academic analytics · Risk prediction · At-risk list · Model insights · Reports',19);
  bullets(s,72,327,470,[
    'Search, paginate and export source rows.',
    'Create student portal access and manage operational records.',
    'Choose a model for estimates and review prediction history.',
  ],17,C.ink,56);
  rule(s,625,191,1,C.light,350);
  eyebrow(s,685,190,'Student portal',C.teal);
  para(s,685,225,490,82,'A student account is linked by person_id. It can view that student’s source details, current estimate, general support suggestions and personal report.',19);
  bullets(s,685,327,490,[
    'The student cannot open admin analytics or other students’ reports.',
    'Passwords are stored as hashes; the student can change their password.',
    'Access can be revoked by an administrator.',
  ],17,C.ink,56);
  box(s,72,536,1100,55,C.paleAmber,'none',1);
  text(s,94,552,1050,25,'The dataset itself is synthetic/public academic data; protect any operational student records added locally.',15,C.ink,true,{leading:1});
  note(s,'Is version mein admin aur student ke alag login journeys hain. Admin full dataset and analytics access karta hai. Student portal sirf us account se linked person_id ka record aur report dikhata hai. Passwords plaintext mein store nahi hote. Viva mein privacy boundary explain karna achha hai.');
}
// 10 — Students actual screen
{
  const s=base('Student management','Search the historical data without changing the CSV',10,'The table is generated from the selected fields in the actual source file.');
  eyebrow(s,62,180,'Actual application screen');
  addImage(s,shots.students,62,211,722,390,'Actual project screenshot: Students table with pagination and export');
  rule(s,830,181,1,C.light,420);
  eyebrow(s,875,183,'What the page does');
  bullets(s,875,219,310,[
    'Search visible source records.',
    'Filter and paginate the 100,000 rows.',
    'Open a selected student profile.',
    'Export source rows as CSV.',
  ],17,C.ink,66);
  text(s,875,505,300,58,'Historical CSV rows and app-managed edits are shown as separate sources.',15,C.muted,false,{leading:1.15});
  note(s,'Screenshot mein student table ke first page ke actual records hain. Search, filters, pagination, profile link aur CSV export student management ke kaam hain. Neeche application-managed records ka section alag hai; woh original CSV ko mutate nahi karta.');
}
// 11 — Analytics actual screen
{
  const s=base('Academic analytics','Use a chart for one clear question at a time',11,'The analytics page offers record distributions, quality checks and numeric relationships supported by the schema.');
  addImage(s,shots.age,60,178,700,370,'Actual project screenshot: age distribution chart');
  eyebrow(s,810,181,'Examples of supported analysis');
  bullets(s,810,217,370,[
    'Counts by selected field, such as age.',
    'Missing counts and shares by field.',
    'Numeric correlations where meaningful.',
    'Group comparisons where categories exist.',
  ],17,C.ink,64);
  box(s,60,568,1120,48,C.paleBlue,'none',1);
  text(s,82,580,1080,24,'person_id is excluded from numeric summaries because an identifier has no academic scale or meaning.',15,C.blue,true,{leading:1});
  note(s,'Academic analytics mein chart ko field ke question ke hisab se choose kiya gaya hai. Age distribution counts dikhata hai. Data quality missing cells dikhati hai. Numeric fields ke beech correlation association ko summarize kar sakti hai, lekin cause prove nahi karti. person_id ko average ya correlation mein include karna misleading hoga.');
}
// 12 — Risk page, compact UI + explanation
{
  const s=base('Risk prediction','Three inputs, one model estimate',12,'The compact form asks only for the three numeric fields used by the current saved model.');
  addImage(s,shots.risk,58,177,690,370,'Actual project screenshot: compact three-input risk prediction form');
  rule(s,785,181,1,C.light,394);
  eyebrow(s,830,183,'Input fields');
  para(s,830,217,345,44,'units_failed  ·  missed_deadlines  ·  attendance_rate',18,C.ink);
  eyebrow(s,830,284,'Model output');
  para(s,830,318,345,100,'A submitted row is passed to the saved preprocessing and Decision Tree pipeline. The page shows the predicted label, dropout probability when supported, and matching rule-based suggestions.',18);
  box(s,830,449,345,111,C.paleAmber,'none',1);
  text(s,850,466,310,20,'ESTIMATE, NOT A GUARANTEE',12,C.amber,true,{leading:1});
  para(s,850,494,302,52,'A high-risk label is a prompt to review and support, not a verdict about a student.',16);
  note(s,'Prediction page ko demo karte waqt teen values bharni hain: units_failed, missed_deadlines aur attendance_rate. Form API ko bhejta hai. Backend saved preprocessing ke baad Decision Tree ka label aur probability return karta hai. Probability model ke estimate ko batati hai, actual future certainty nahi.');
}
// 13 — Worked example
{
  const s=base('Prediction example','What the probability means in a worked example',13,'These outputs were generated by the current saved Decision Tree with the displayed input values.');
  eyebrow(s,72,185,'Example A  ·  higher concern');
  text(s,72,223,515,40,'3 failed units  ·  4 missed deadlines  ·  65% attendance',19,C.ink,true,{leading:1});
  text(s,72,280,515,54,'Predicted label: 1  ·  Dropout label',26,C.red,true,{font:DISPLAY,leading:1});
  bar(s,72,354,510,40,0.7033,C.red,'Estimated dropout probability','70.3%');
  rule(s,625,185,1,C.light,345);
  eyebrow(s,680,185,'Example B  ·  lower concern');
  text(s,680,223,515,40,'0 failed units  ·  0 missed deadlines  ·  95% attendance',19,C.ink,true,{leading:1});
  text(s,680,280,515,54,'Predicted label: 0  ·  No-dropout label',26,C.teal,true,{font:DISPLAY,leading:1});
  bar(s,680,354,510,40,0.0535,C.teal,'Estimated dropout probability','5.3%');
  box(s,72,476,1120,96,C.paleBlue,'none',1);
  para(s,94,496,1070,55,'The model maps these indicators to patterns learned from the training data. The comparison does not prove that changing attendance or deadlines will cause a particular outcome.',17,C.ink);
  note(s,'Yeh example actual saved model ki predict_proba output se nikala gaya. Example A mein failed units 3, deadlines 4, attendance 65% hai; model label 1 aur dropout probability 70.3% deta hai. Example B mein 0 failed units, 0 deadlines, attendance 95% par label 0 aur dropout probability lagbhag 5.3% hai. Yeh sirf hypothetical estimates hain; isse causal claim nahi karna.');
}
// 14 — ML workflow
{
  const s=base('Machine learning','How the training pipeline avoids leakage',14,'Preprocessing is fitted only on the training split, then reused consistently at prediction time.');
  const parts=[
    ['1','Select','Use units_failed, missed_deadlines and attendance_rate. Exclude person_id and the target.'],
    ['2','Split','80% training and 20% held-out data; stratify by target where possible.'],
    ['3','Prepare','Impute missing numeric values, scale numeric values for Logistic Regression; encode categories if used.'],
    ['4','Compare','Fit a constrained Decision Tree and Logistic Regression on the same split.'],
    ['5','Evaluate','Compare accuracy, weighted precision/recall/F1 and the confusion matrix.'],
  ];
  parts.forEach((p,i)=>{
    const yy=178+i*86;
    text(s,72,yy,40,34,p[0],21,C.teal,true,{font:DISPLAY,leading:1});
    text(s,128,yy,160,28,p[1],19,C.ink,true,{leading:1});
    para(s,300,yy,860,55,p[2],17,C.muted);
    if(i<parts.length-1) rule(s,128,yy+64,1030,C.light,1);
  });
  box(s,72,625,1110,31,C.paleTeal,'none',1);
  text(s,90,631,1070,18,'The full scikit-learn pipeline is saved with Joblib and reused for inference.',14,C.teal,true,{leading:1});
  note(s,'Training mein pehle target aur allowed features identify hote hain. Dataset 80/20 train test split hota hai, class proportions preserve karne ke liye stratify use hota hai. Preprocessing transformer train portion par fit hota hai. Decision Tree shallow limits ke saath aur Logistic Regression compare hote hain. Joblib preprocessing plus classifier pipeline save karta hai, taaki prediction ke waqt same feature order aur transformations use hon.');
}
// 15 — model comparison
{
  const s=base('Model evaluation','The two classifiers perform close to one another',15,'Weighted metrics are computed on the same 20,000-record held-out test set.');
  const headers=['MODEL','ACCURACY','PRECISION','RECALL','WEIGHTED F1'];
  const rows=[
    ['Decision Tree','74.33%','77.31%','74.33%','75.05%'],
    ['Logistic Regression','74.91%','77.06%','74.91%','75.52%'],
  ];
  const x0=72, widths=[320,185,185,185,185], top=215, rh=62;
  let xx=x0;
  headers.forEach((h,i)=>{box(s,xx,top,widths[i],44,C.ink,'none');text(s,xx+12,top+12,widths[i]-24,20,h,12,C.white,true,{align:i?'center':'left',leading:1});xx+=widths[i];});
  rows.forEach((row,r)=>{xx=x0;row.forEach((v,i)=>{box(s,xx,top+44+r*rh,widths[i],rh,r===0?C.paleBlue:C.paper,C.light);text(s,xx+12,top+62+r*rh,widths[i]-24,24,v,16,i===0?C.ink:C.ink,i===0,{align:i?'center':'left',valign:'middle',leading:1});xx+=widths[i];});});
  eyebrow(s,72,384,'How to interpret this comparison');
  para(s,72,420,520,117,'Accuracy is the overall share of correct labels. Precision asks how often a predicted class is correct. Recall asks how many actual examples of that class were found. F1 balances precision and recall.',18);
  rule(s,640,386,1,C.light,166);
  eyebrow(s,690,384,'Current demo choice');
  para(s,690,420,495,110,'The saved bundle currently uses the Decision Tree. Logistic Regression has a slightly higher weighted F1 in this evaluation, so the model choice should be explained as a demo configuration, not as a claim that the tree scored highest.',18);
  note(s,'Test set 20,000 records hai. Is run mein tree accuracy 74.33%, weighted precision 77.31%, weighted recall 74.33%, weighted F1 75.05% hai. Logistic Regression ke corresponding scores 74.91%, 77.06%, 74.91%, 75.52% hain. Isliye F1 par LR thoda better hai. Current saved model tree par set hai, likely demo configuration. Is discrepancy ko honest way mein explain karna chahiye.');
}
// 16 — confusion matrix
{
  const s=base('Model evaluation','A confusion matrix shows the kinds of mistakes',16,'For the saved Decision Tree, rows are actual labels and columns are predicted labels.');
  const x=300,y=212,w=250,h=84;
  text(s,300,176,500,24,'PREDICTED LABEL',12,C.blue,true,{align:'center',leading:1});
  text(s,190,180,100,18,'ACTUAL',12,C.blue,true,{align:'center',leading:1});
  text(s,300,y-22,w,19,'0 · No dropout',13,C.muted,true,{align:'center',leading:1});
  text(s,550,y-22,w,19,'1 · Dropout',13,C.muted,true,{align:'center',leading:1});
  text(s,190,y+28,100,28,'0 · No dropout',13,C.muted,true,{leading:1});
  text(s,190,y+h+28,100,28,'1 · Dropout',13,C.muted,true,{leading:1});
  box(s,x,y,w,h,C.paleTeal,C.white); text(s,x,y+24,w,h-24,'10,009',27,C.ink,true,{align:'center',valign:'middle',font:DISPLAY,leading:1});
  box(s,x+w,y,w,h,C.paleAmber,C.white); text(s,x+w,y+24,w,h-24,'3,590',27,C.ink,true,{align:'center',valign:'middle',font:DISPLAY,leading:1});
  box(s,x,y+h,w,h,C.paleAmber,C.white); text(s,x,y+h+24,w,h-24,'1,544',27,C.ink,true,{align:'center',valign:'middle',font:DISPLAY,leading:1});
  box(s,x+w,y+h,w,h,C.paleTeal,C.white); text(s,x+w,y+h+24,w,h-24,'4,857',27,C.ink,true,{align:'center',valign:'middle',font:DISPLAY,leading:1});
  rule(s,865,190,1,C.light,360);
  eyebrow(s,910,190,'From 20,000 test records');
  bullets(s,910,226,280,[
    '10,009 non-dropout rows correctly predicted as 0.',
    '4,857 dropout rows correctly predicted as 1.',
    '3,590 false alarms and 1,544 missed dropout labels.',
  ],16,C.ink,93);
  text(s,910,521,285,42,'A missed positive can matter for support planning, so class-specific recall should be reviewed.',15,C.red,true,{leading:1.15});
  note(s,'Confusion matrix mein top-left 10,009 true negatives hain; bottom-right 4,857 true positives. Top-right 3,590 false positives, yaani actual 0 par predicted 1. Bottom-left 1,544 false negatives, yaani actual dropout label ko model ne miss kiya. Is type ka error student ko timely review se miss kar sakta hai, isliye sirf accuracy dekhna kaafi nahi.');
}
// 17 — feature importance screenshot + explanation
{
  const s=base('Understanding the model','The tree relies most on failed-unit count',17,'Feature importance describes how the fitted Decision Tree used its three inputs; it does not show cause.');
  addImage(s,shots.models,58,177,650,390,'Actual project screenshot: selected tree metrics and feature importance');
  rule(s,755,182,1,C.light,378);
  eyebrow(s,800,185,'Saved Decision Tree importance');
  bar(s,800,232,375,38,.7084,C.teal,'Failed units','70.8%');
  bar(s,800,286,375,38,.1683,C.blue,'Deadlines','16.8%');
  bar(s,800,340,375,38,.1233,C.amber,'Attendance','12.3%');
  box(s,800,414,375,126,C.paleAmber,'none',1);
  para(s,820,432,335,92,'These shares describe splits used by this tree. They do not mean that failed units cause dropout or that changing one field guarantees a different outcome.',16,C.ink);
  note(s,'Feature importance mein units_failed ka weight 70.8%, missed_deadlines 16.8%, attendance_rate 12.3% hai. Ye tree ke andar feature splits par based hai. Isse hum keh sakte hain ki fitted model ne kis feature par zyada rely kiya; causal relationship ya student-specific explanation nahi nikal sakte. Screenshot actual model insights page ka hai.');
}
// 18 — Reporting, limitations and closing
{
  const s=base('Use, limits and next steps','A support tool that should stay reviewable',18,'The project is suitable as an academic demonstration; responsible use requires validation beyond this dataset.');
  eyebrow(s,68,184,'What a reviewer can do');
  bullets(s,68,220,475,[
    'Review a student profile and its available indicators.',
    'Run a model estimate and discuss practical next steps.',
    'Export source rows or produce an individual report.',
    'Review saved prediction history and model metrics.',
  ],17,C.ink,63);
  rule(s,618,184,1,C.light,380);
  eyebrow(s,665,184,'What the estimate cannot establish',C.red);
  bullets(s,665,220,520,[
    'It is not a guaranteed future outcome or causal effect.',
    'The binary label mapping should be confirmed with Kaggle documentation.',
    'The evaluation uses one random 80:20 holdout, not future cohorts.',
    'Generic suggestion thresholds need institutional review.',
  ],17,C.ink,63);
  rule(s,68,510,1120,C.light,1);
  text(s,68,536,180,22,'VIVA SUMMARY',12,C.teal,true,{leading:1});
  para(s,250,531,930,66,'“I inspected the real dataset, built a leakage-safe preprocessing and classification pipeline, compared two basic models, and integrated the estimate into a Flask application for human review.”',20,C.ink,true);
  text(s,68,625,1120,20,'Dataset: Kaggle Student Academic Performance and Dropout Risk  ·  Source: project CSV, model bundle, Flask application and README',12,C.muted,false,{leading:1});
  note(s,'Closing mein limitations zaroor batayein: label semantics publisher se verify honi chahiye; ek random holdout future performance guarantee nahi karta; features ke beech association causation nahi hota. Is project ka intended use support ke liye early signal hai. References: Kaggle dataset listing aur is project ke local source code, trained model bundle aur README.');
}

// Export slide previews for individual visual inspection and an editable PPTX.
for (const [i,slide] of ppt.slides.items.entries()) {
  const blob=await ppt.export({slide,format:'png',scale:1});
  await fs.writeFile(path.join(buildDir,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const draft=path.join(buildDir,'Project_Presentation_Fresh_candidate.pptx');
await (await PresentationFile.exportPptx(ppt)).save(draft);
console.log(JSON.stringify({draft,slides:ppt.slides.items.length,previewDir:buildDir},null,2));
