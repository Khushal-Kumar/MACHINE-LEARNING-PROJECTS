"""Flask application for the Sentiment Analysis System."""
import csv, io, json
from pathlib import Path
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, Response, send_file
from config import SECRET_KEY, MAX_CONTENT_LENGTH, MAX_REVIEWS, UPLOAD_FOLDER, MODEL_PATH
from database import database as store
from models.predict import load_model, classify

app = Flask(__name__)
app.config.update(SECRET_KEY=SECRET_KEY, MAX_CONTENT_LENGTH=MAX_CONTENT_LENGTH, UPLOAD_FOLDER=str(UPLOAD_FOLDER))
store.init_db()
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
_PIPELINE = None

def get_pipeline():
    global _PIPELINE
    if _PIPELINE is not None: return _PIPELINE
    try:
        _PIPELINE = load_model()
        return _PIPELINE
    except FileNotFoundError: return None

def history_payload(): return store.summary()

@app.errorhandler(413)
def too_large(_):
    flash("Upload exceeds the 8 MB limit.", "error")
    return redirect(url_for("bulk"))

@app.route("/")
def index():
    return render_template("index.html", data=history_payload(), model_ready=get_pipeline() is not None)

@app.route("/analyze", methods=["GET", "POST"])
def analyze():
    result=None
    if request.method == "POST":
        review=request.form.get("review","").strip(); category=request.form.get("category","General")
        if not review: flash("Enter a review before analyzing.","error")
        elif len(review)>10000: flash("Review must be 10,000 characters or fewer.","error")
        elif category not in {"Product","Movie","Restaurant","Customer feedback","General"}: flash("Choose a valid category.","error")
        else:
            model=get_pipeline()
            if model is None: flash("Model is not trained yet. Run python models/train_model.py.","error")
            else:
                sentiment,confidence=classify(model,[review])[0]
                store.add_analysis(review,sentiment,confidence,category)
                explanations={"Positive":"The model found more positive language patterns in this review.","Negative":"The model found more negative language patterns in this review.","Neutral":"The review uses comparatively balanced or low-polarity language."}
                result={"sentiment":sentiment,"confidence":confidence,"explanation":explanations[sentiment],"review":review}
    return render_template("analyze.html", result=result)

@app.route("/bulk", methods=["GET","POST"])
def bulk():
    result=None
    if request.method=="POST":
        file=request.files.get("file"); column=request.form.get("column","").strip()
        if not file or not file.filename: flash("Choose a CSV file to upload.","error")
        elif Path(file.filename).suffix.lower()!=".csv": flash("Only CSV files are accepted.","error")
        else:
            try:
                frame=pd.read_csv(file,encoding="utf-8-sig")
                if frame.empty or len(frame.columns)==0: raise ValueError("The CSV has no rows or columns.")
                if len(frame)>MAX_REVIEWS: raise ValueError(f"CSV is limited to {MAX_REVIEWS:,} rows.")
                if not column:
                    candidates=[c for c in frame.columns if str(c).strip().lower() in {"review","text","content","feedback","comment"}]
                    column=str(candidates[0] if candidates else frame.columns[0])
                if column not in frame.columns: raise ValueError("Selected review column was not found.")
                frame=frame[frame[column].notna()].copy(); frame[column]=frame[column].astype(str).str.strip()
                frame=frame[frame[column].ne("")]
                if frame.empty: raise ValueError("No non-empty reviews were found in that column.")
                model=get_pipeline()
                if model is None: raise ValueError("Model is not trained yet. Run python models/train_model.py.")
                predictions=classify(model,frame[column].tolist())
                frame["predicted_sentiment"]=[p[0] for p in predictions]
                frame["confidence_percent"]=[round(p[1],2) for p in predictions]
                frame["review_category"]=request.form.get("category","General")
                if frame.review_category.iloc[0] not in {"Product","Movie","Restaurant","Customer feedback","General"}: raise ValueError("Choose a valid category.")
                saved_ids=[]
                for text,(sentiment,confidence) in zip(frame[column],predictions):
                    saved_ids.append(store.add_analysis(text,sentiment,confidence,str(frame.review_category.iloc[0])))
                result={"records":frame.to_dict(orient="records"),"column":column,"counts":frame.predicted_sentiment.value_counts().reindex(["Positive","Negative","Neutral"],fill_value=0).to_dict(),"total":len(frame),"ids":saved_ids}
                return render_template("bulk_analysis.html",result=result)
            except (UnicodeDecodeError,pd.errors.ParserError,ValueError,KeyError) as exc: flash(f"Could not process CSV: {exc}","error")
    return render_template("bulk_analysis.html",result=result,download=None)

@app.route("/download",methods=["POST"])
def download():
    try:
        ids=[int(value) for value in request.form.get("ids","").split(",") if value]
        if not ids or len(ids)>MAX_REVIEWS: raise ValueError
    except ValueError:
        flash("Invalid result download request.","error")
        return redirect(url_for("bulk"))
    rows=store.analyses_by_ids(ids)
    output=io.StringIO(newline="")
    writer=csv.DictWriter(output,fieldnames=["review","review_category","predicted_sentiment","confidence_percent"])
    writer.writeheader()
    writer.writerows({"review":row["review"],"review_category":row["category"],"predicted_sentiment":row["sentiment"],"confidence_percent":round(row["confidence"],2)} for row in rows)
    return Response(output.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=sentiment_results.csv"})

@app.route("/analytics")
def analytics(): return render_template("analytics.html",data=history_payload())

@app.route("/history")
def history():
    rows=store.list_analyses(request.args.get("q",""),request.args.get("sentiment",""),request.args.get("category",""))
    return render_template("history.html",rows=rows)

@app.post("/history/<int:row_id>/delete")
def delete_history(row_id): store.delete_analysis(row_id); flash("Analysis removed.","success"); return redirect(url_for("history"))

@app.post("/history/clear")
def clear_history(): store.clear_history(); flash("Analysis history cleared.","success"); return redirect(url_for("history"))

@app.route("/performance")
def performance():
    path=MODEL_PATH.parent/"evaluation.json"
    report=json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    return render_template("model_performance.html",report=report)

@app.get("/api/summary")
def api_summary(): return history_payload()

@app.get("/sample.csv")
def sample_csv(): return send_file(Path(__file__).parent / "dataset" / "sample_reviews.csv", as_attachment=True, download_name="sample_reviews.csv")

if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=False)
