# Smart Student Performance Analyser

A Flask-based academic analytics project for inspecting student records, comparing explainable classifiers, producing model estimates, and presenting practical rule-based support suggestions.

## Dataset status

The Kaggle CSV is at `data/student_dataset.csv`. Inspection found 100,000 rows and 34 columns, no missing values, no duplicate rows, a unique `person_id`, and a binary `dropout` field with values 0 and 1. The app defaults to `dropout` as its target and excludes `person_id` from model inputs.

The source CSV does not include a separate data dictionary. The current UI configuration interprets `dropout = 1` as dropout and `0` as non-dropout, based on the field name and observed class patterns. Confirm that mapping against the Kaggle dataset documentation before treating predictions as institutional outcomes. Override the labels with `HIGH_RISK_LABEL` and `LOW_RISK_LABEL` if the source documentation specifies differently. Dataset source: [Student Academic Performance and Dropout Risk on Kaggle](https://www.kaggle.com/datasets/mohankrishnathalla/student-academic-performance-and-dropout-risk).

The user-facing student pages and CSV export use only the requested 22 columns. The prepared copy `data/student_dataset_selected.csv` has the four selected binary flags rendered as `Yes`/`No`. The original `student_dataset.csv` remains intact for reproducible model training; `dropout` is used internally as the target and is not included in the prepared copy or student CSV export.

PowerShell setup (from the project root):

```powershell
C:\Python312\python.exe -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:TARGET_COLUMN = "dropout" # default for the supplied CSV
$env:STUDENT_ID_COLUMN = "person_id" # unique ID, excluded from model inputs
$env:HIGH_RISK_LABEL = "1" # dropout event in the supplied binary target
$env:LOW_RISK_LABEL = "0" # non-dropout class
```

The dataset can be placed at another location by setting `STUDENT_DATASET`. For other datasets, set the target, ID, and label environment variables to their verified column names and values. Analytics and modeling preserve the CSV as the historical source. App-created operational records and prediction history are stored separately in SQLite.

## Create the first local admin

Set a local-only environment flag, run the app, then visit `/setup-admin` once:

```powershell
$env:ALLOW_ADMIN_SETUP = "1"
python app.py
```

Choose a unique password of at least 12 characters. The endpoint refuses further setup after an account exists. Then sign in at `/login`. Set `SECRET_KEY` to a private random value outside local development. Do not deploy with the development fallback key or Flask debug mode enabled.

## Student logins

Sign in to the administrator account and open **Students**. In **Student portal access**, enter a unique username, the student's source ID (`person_id` in the supplied dataset), and an initial password of at least 12 characters. Give the initial password to that student privately. The student signs in at `/login` and is taken to `/student-portal`, where they can see only their linked source record, current model estimate, support suggestions, and personal report. Students can change their password and cannot access administrator APIs or other student reports. Admins can revoke access from the same Students page. Student passwords are stored as hashes.

## Train and run

For the supplied CSV, the schema has been inspected: `dropout` is the binary target and `person_id` is the unique row identifier. The configured target values are 0 (non-dropout) and 1 (dropout). Train the model with:

```powershell
python -m ml.train_model --data data/student_dataset.csv --target dropout
python app.py
```

Open `http://127.0.0.1:5000`. The trained Joblib bundle contains the preprocessing pipeline, selected model, feature order, target name, class labels, and held-out evaluation results. For the notebook walkthrough, run `jupyter notebook notebooks/eda_and_model.ipynb` from the project root. It stops clearly if the real CSV is missing.

## Features

- Dataset-aware dashboard, distributions, missing-value review, and numeric correlations. Identifier fields are excluded from academic averages and correlations.
- Searchable and paginated historical records generated from actual CSV columns.
- Separate SQLite-backed application records with schema-validated add, edit, and delete operations.
- Individual source record profile and printable browser PDF report.
- Six classifiers: Decision Tree, Logistic Regression, Gaussian Naive Bayes, K-Nearest Neighbors, Random Forest, and a probability-calibrated linear Support Vector Machine. Median/mode imputation, one-hot encoding, and numeric scaling are fitted inside leakage-safe pipelines.
- Prediction uses age, weekly work hours, course type, study mode, semester, units enrolled, attendance rate, assignment submission rate, library visits, extracurricular participation, missed deadlines, stress level, and sleep hours. `person_id` is excluded.
- 80:20 stratified holdout split; comparison of all six models by weighted F1 and recall, with accuracy also reported. Scores depend on the dataset and are not guaranteed to reach 90%.
- Model Insights compares all six saved classifiers and lets the admin select one; the selected model is used by new predictions and at-risk scoring.
- Risk estimates and probabilities from the saved model; estimates are clearly distinguished from observed target labels.
- Risk prediction through the 13 selected academic, engagement, and study-context indicators listed above.
- General rules-based suggestions only when matching indicators are present.
- SQLite admin account, operational student records, and prediction history.
- CSV download of the source dataset.

## Architecture

`app.py` wires page routes and JSON APIs. `analytics/analysis.py` performs source-file calculations. `ml/` owns preprocessing, training, and inference. `database/` contains schema and parameterized SQLite operations. `services/` contains recommendation and printable-report logic. `templates/` and `static/` provide the responsive interface. `notebooks/eda_and_model.ipynb` is the educational exploration workflow.

## Database tables

- `admins`: usernames and Werkzeug password hashes.
- `student_accounts`: student usernames, password hashes, and linked source IDs.
- `students`: optional operational application records, separate from the Kaggle historical source.
- `predictions`: model label, probabilities, model name, submitted feature values, optional student link, and timestamp.

## Metrics in simple language

- **Accuracy:** share of held-out records classified correctly.
- **Precision:** among records predicted as a class, share that really belong to it.
- **Recall:** among records that really belong to a class, share the model found.
- **F1:** one score balancing precision and recall.
- **Confusion matrix:** counts of actual versus predicted class combinations.

Weighted metrics account for each class's size. When dropout-risk labels are imbalanced, inspect the per-class confusion matrix and recall; weighted scores alone can hide weak minority-class performance. Feature importance describes the fitted tree's use of inputs and does not establish causation.

## Limitations and future scope

The data-dependent target, value semantics, quality issues, and whether rows map to current students must be established from the downloaded dataset. The current local admin system has no roles beyond administrator and should only be used with appropriately protected records. Rule thresholds are generic, not institutionally validated. Evaluation uses a single random holdout. Future work could add institution-reviewed thresholds, time-aware validation if the real schema supports it, role-based access, audit policy, and PDF generation on a server with a vetted PDF library.

