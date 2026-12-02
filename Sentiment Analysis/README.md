# Sentiment Analysis System

A Flask-based NLP dashboard that classifies product, movie, restaurant, and customer-feedback reviews as **Positive**, **Negative**, or **Neutral**. It combines TF-IDF machine-learning models with single-review analysis, CSV batch processing, SQLite history, and interactive analytics.

## Features

- **Single review analysis** with category selection, predicted sentiment, and model confidence.
- **Bulk CSV analysis** with review-column selection, summary counts, and downloadable predictions.
- **Analytics dashboard** with sentiment and category breakdowns, recent activity, and charts.
- **Analysis history** stored in SQLite, with search, filters, and delete controls.
- **Model comparison** with accuracy, precision, recall, F1 score, confusion matrices, and per-class metrics.
- **Responsive dark interface** built with Flask, Jinja, Bootstrap, CSS, JavaScript, and Chart.js.

## Model and evaluation

The project compares Logistic Regression, Multinomial Naive Bayes, and a Logistic Regression model combining word and character TF-IDF features. The best candidate is selected using weighted F1 on the development split. Final comparison metrics are measured on the separate SST test split before the selected model is refit for the application.

| Model | Accuracy | Weighted precision | Weighted recall | Weighted F1 |
| --- | ---: | ---: | ---: | ---: |
| Logistic Regression | 62.05% | 61.59% | 62.05% | 61.78% |
| Multinomial Naive Bayes | 65.86% | 59.94% | 65.86% | 61.69% |
| Logistic Regression (word + character TF-IDF) | **67.04%** | **62.42%** | **67.04%** | **63.70%** |

These are measured results, not a promised minimum. The neutral class remains challenging: the selected model's neutral recall on the test set is **10.13%**. The model is a practical baseline and should not be treated as a perfect measure of opinion.

## Dataset and labels

Training uses the [Stanford Sentiment Treebank (SST-5)](https://github.com/stanfordnlp/sentiment-treebank) movie-review dataset. The original five sentiment labels are mapped to three classes using the published label meanings:

| SST-5 label | Sentiment used in this app |
| --- | --- |
| 0 (very negative), 1 (negative) | Negative |
| 2 (neutral) | Neutral |
| 3 (positive), 4 (very positive) | Positive |

Neutral labels are taken from the dataset's original neutral class; the project does not invent neutral labels. The current split sizes are 8,527 training, 1,095 development, and 2,203 test examples. The `dataset/*.csv` files are examples for bulk-uploading reviews, not the labeled training data. Training data is downloaded from the Stanford repository the first time the training script runs. Check the dataset source for citation and usage terms before redistributing it.

## Tech stack

- **Backend:** Python, Flask, SQLite
- **Machine learning:** scikit-learn, TF-IDF, Logistic Regression, Multinomial Naive Bayes
- **Data handling:** Pandas, NumPy, Joblib
- **Frontend:** HTML, CSS, JavaScript, Bootstrap 5, Chart.js

## Getting started

### Requirements

- Python 3.10 or newer
- Internet access for the first model-training run and CDN-hosted frontend assets

### Run on Windows PowerShell

Open PowerShell in the project directory, then run each command:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe models\train_model.py
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. The training command downloads the SST-5 splits if they are missing, trains and compares the models, and creates:

- `models/saved_model/sentiment_pipeline.joblib` - the saved prediction pipeline
- `models/saved_model/evaluation.json` - development and test metrics
- `dataset/train.txt`, `dataset/dev.txt`, and `dataset/test.txt` - downloaded SST-5 splits

The Flask app initializes `database/sentiment.db` automatically. Keep the generated model files to run the app later without retraining. Stop the local server with **Ctrl+C**.

### Run on macOS or Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python models/train_model.py
.venv/bin/python app.py
```

## CSV upload format

The upload page accepts `.csv` files. Include a column called `review`, `text`, `content`, `feedback`, or `comment`, or select the review column on the page.

```csv
review,category
"The product feels sturdy and works as described.",Product
"The movie was slow and hard to finish.",Movie
```

Uploads are limited to 8 MB and 5,000 reviews. The app analyzes them in memory and does not retain the uploaded file; predictions are stored in analysis history.

## Configuration and safety

Optional environment variables:

- `SECRET_KEY` - Flask session secret. Set your own value outside local demos.
- `DATABASE_PATH` - custom path for the SQLite database.

The app validates review input and CSV columns, restricts uploads to CSV, limits file size and row count, and uses parameterized SQL for database operations. The default Flask secret is for local development only.

## Project structure

```text
app.py                         Flask routes and request validation
config.py                      Application paths and environment configuration
database/database.py           SQLite storage and history queries
models/train_model.py          SST-5 loading, model training, and evaluation
models/preprocessing.py        Shared text preprocessing
models/predict.py              Saved model loading and inference
models/saved_model/            Trained pipeline and evaluation report
dataset/                       Upload examples and downloaded SST-5 splits
templates/                     Flask/Jinja pages
static/css/style.css           Responsive dashboard styling
static/js/main.js              Charts and frontend interactions
requirements.txt               Python dependencies
```

## Limitations

- Training and evaluation use movie-review text. Accuracy may be lower on products, restaurants, and customer-support feedback because their language differs from the training data.
- Neutral sentiment is difficult for this model and has low recall; review the per-class report on the Model Performance page.
- Confidence is the classifier's estimated probability, not a guarantee that a prediction is correct.
- Bootstrap and Chart.js are loaded from CDNs, so those assets require internet access unless they are hosted locally.
- This project is intended for learning and local demonstration. A public production deployment should add authentication, CSRF protection, retention controls, and deployment-specific secret management.

## Acknowledgements

The training dataset is the [Stanford Sentiment Treebank](https://nlp.stanford.edu/sentiment/). Please consult its documentation for academic citation and dataset usage terms.
