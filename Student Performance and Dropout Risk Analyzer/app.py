"""Flask entry point for the Smart Student Performance Analyser."""
import csv
import io
import json
import joblib
import logging
import os
from functools import wraps

import pandas as pd
from flask import Flask, jsonify, make_response, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from analytics.analysis import load_dataset, profile, student_view, summary, yes_no_flags
from config import (DATA_PATH, HIGH_RISK_LABEL, LOW_RISK_LABEL, MODEL_PATH,
                    SECRET_KEY, STUDENT_ID_COLUMN, TARGET_COLUMN)
from database import db
from ml.predict import load_model, predict
from ml.preprocessing import model_input_frame
from services.recommendation_service import recommendations
from services.report_service import student_report

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
logging.basicConfig(level=logging.INFO)
db.initialize()
_RISK_CACHE = {"key": None, "value": None}


def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            if session.get("student_account_id"):
                if request.path.startswith("/api/"): return jsonify({"error": "Administrator access required"}), 403
                return redirect(url_for("student_portal"))
            if request.path.startswith("/api/"): return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)
    return wrapped


def login_any_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not (session.get("admin_id") or session.get("student_account_id")):
            if request.path.startswith("/api/"): return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)
    return wrapped


def student_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("student_account_id"):
            if request.path.startswith("/api/"): return jsonify({"error": "Student access required"}), 403
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped


def dataset(): return load_dataset(DATA_PATH)
def model_bundle(): return load_model(MODEL_PATH) if MODEL_PATH.is_file() else None


def source_student_data(source_id):
    df = dataset()
    if df is None: return None
    if STUDENT_ID_COLUMN and STUDENT_ID_COLUMN in df.columns:
        matches = df[df[STUDENT_ID_COLUMN].astype(str) == str(source_id)]
        if matches.empty: return None
        row = matches.iloc[0]
    else:
        try: index = int(source_id) - 1
        except (TypeError, ValueError): return None
        if index < 0 or index >= len(df): return None
        row = df.iloc[index]
    visible = student_view(row.to_frame().T).iloc[0]
    return visible.astype(object).where(pd.notna(visible), None).to_dict()


def batch_risk_summary(df=None, bundle=None):
    """Score source rows without consulting their observed target labels."""
    df = df if df is not None else dataset()
    bundle = bundle if bundle is not None else model_bundle()
    if df is None or bundle is None or not HIGH_RISK_LABEL or HIGH_RISK_LABEL not in bundle["classes"]:
        return None
    key = (DATA_PATH.stat().st_mtime_ns, MODEL_PATH.stat().st_mtime_ns, HIGH_RISK_LABEL)
    if _RISK_CACHE["key"] == key:
        return _RISK_CACHE["value"]
    X = model_input_frame(df.loc[:, bundle["features"]])
    pipeline = bundle["pipeline"]
    labels = pipeline.predict(X)
    probability_rows = pipeline.predict_proba(X) if hasattr(pipeline, "predict_proba") else None
    class_index = next(i for i, value in enumerate(pipeline.classes_) if str(value) == HIGH_RISK_LABEL)
    counts = {str(label): int((labels == label).sum()) for label in pipeline.classes_}
    candidates = []
    for i, label in enumerate(labels):
        if str(label) == HIGH_RISK_LABEL:
            probability = float(probability_rows[i, class_index]) if probability_rows is not None else None
            candidates.append((probability if probability is not None else 0.0, i, probability))
    candidates.sort(reverse=True)
    rows = []
    for _, i, probability in candidates[:1000]:
        source_row = df.iloc[i]
        source_id = str(source_row[STUDENT_ID_COLUMN]) if STUDENT_ID_COLUMN in df.columns else str(i + 1)
        values = X.iloc[i].to_dict()
        rows.append({"source_id": source_id, "predicted_label": HIGH_RISK_LABEL,
                     "probability": probability, "model_name": bundle["model_name"], "input": values})
    value = {"label": HIGH_RISK_LABEL, "total": len(candidates), "rows": rows,
             "truncated": len(candidates) > 1000, "counts": counts}
    _RISK_CACHE.update(key=key, value=value)
    return value


def schema_info(df):
    categories = [str(c) for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    options = {c: sorted(map(str, df[c].dropna().unique().tolist())) for c in categories}
    return {"columns": list(map(str, df.columns)), "types": {str(c): str(t) for c, t in df.dtypes.items()},
            "flags": [c for c in df.columns if c in {"disability_status", "scholarship_holder", "part_time_job", "extracurricular_activities"}],
            "options": options,
            "target": TARGET_COLUMN if TARGET_COLUMN in df.columns else None,
            "id_column": STUDENT_ID_COLUMN if STUDENT_ID_COLUMN in df.columns else None}


@app.get("/login")
def login(): return render_template("login.html", error=None)


@app.post("/login")
def login_post():
    username, password = request.form.get("username", "").strip(), request.form.get("password", "")
    with db.connection() as conn:
        admin = conn.execute("SELECT * FROM admins WHERE username=?", (username,)).fetchone()
    if admin and check_password_hash(admin["password_hash"], password):
        session.clear(); session["admin_id"] = admin["id"]; session["username"] = username; session["role"] = "admin"
        return redirect(request.args.get("next") or url_for("dashboard"))
    student = db.get_student_account_by_username(username)
    if not student or not check_password_hash(student["password_hash"], password):
        return render_template("login.html", error="The username or password is incorrect."), 401
    session.clear(); session["student_account_id"] = student["id"]; session["source_id"] = student["source_id"]
    session["username"] = username; session["role"] = "student"
    return redirect(url_for("student_portal"))


@app.post("/logout")
def logout(): session.clear(); return redirect(url_for("login"))


@app.get("/setup-admin")
def setup_admin():
    if os.environ.get("ALLOW_ADMIN_SETUP") != "1": return "Admin setup is disabled. Set ALLOW_ADMIN_SETUP=1 locally.", 403
    with db.connection() as conn:
        if conn.execute("SELECT 1 FROM admins LIMIT 1").fetchone(): return "An admin already exists.", 409
    return render_template("setup_admin.html", error=None)


@app.post("/setup-admin")
def setup_admin_post():
    if os.environ.get("ALLOW_ADMIN_SETUP") != "1": return "Admin setup is disabled.", 403
    username, password = request.form.get("username", "").strip(), request.form.get("password", "")
    if len(username) < 3 or len(password) < 12:
        return render_template("setup_admin.html", error="Use a username with 3+ characters and password with 12+ characters."), 400
    try:
        with db.connection() as conn: conn.execute("INSERT INTO admins(username,password_hash) VALUES(?,?)", (username, generate_password_hash(password)))
    except Exception:
        return render_template("setup_admin.html", error="An admin account already exists."), 409
    return redirect(url_for("login"))


@app.get("/")
@login_required
def dashboard(): return render_template("dashboard.html", page="overview")


@app.get("/students")
@login_required
def students(): return render_template("students.html", page="students")


@app.get("/students/<int:student_id>")
@login_required
def student_profile(student_id): return render_template("student_profile.html", page="students", student_id=student_id)


@app.get("/prediction")
@login_required
def prediction_page(): return render_template("prediction.html", page="prediction")


@app.get("/analytics")
@login_required
def analytics_page(): return render_template("analytics.html", page="analytics")


@app.get("/at-risk")
@login_required
def risk_page(): return render_template("risk_students.html", page="risk")


@app.get("/model-insights")
@login_required
def model_page(): return render_template("model_insights.html", page="model")


@app.get("/reports")
@login_required
def reports_page(): return render_template("reports.html", page="reports")


@app.get("/student-portal")
@student_required
def student_portal():
    source_id = session["source_id"]
    data = source_student_data(source_id)
    if data is None: return "Your linked student record is not available in the configured dataset.", 404
    bundle = model_bundle()
    estimate = None
    if bundle and all(name in data for name in bundle["features"]):
        values = {name: data[name] for name in bundle["features"]}
        try:
            result = predict(bundle, values)
            estimate = {"predicted_label": result["label"], "probabilities": result["probabilities"],
                        "model_name": bundle["model_name"], "created_at": "Current estimate"}
        except (ValueError, TypeError):
            app.logger.exception("Student portal estimate failed for source record %s", source_id)
    return render_template("student_portal.html", student=data, estimate=estimate,
                           recommendations=recommendations(data), source_id=source_id)


@app.post("/student-portal/update-estimate")
@student_required
def student_update_estimate():
    source_id = session["source_id"]
    data = source_student_data(source_id)
    bundle = model_bundle()
    if data is None: return jsonify({"error": "Your linked record is unavailable."}), 404
    if not bundle: return jsonify({"error": "A trained model is not available."}), 503
    try:
        values = {name: data[name] for name in bundle["features"]}
        result = predict(bundle, values)
        db.save_prediction(values, result["label"], result["probabilities"], bundle["model_name"], source_id=source_id)
        return jsonify({"ok": True})
    except (KeyError, ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/student-portal/change-password")
@student_required
def student_change_password():
    body = request.get_json(silent=True) or {}
    current, new = body.get("current_password", ""), body.get("new_password", "")
    account = db.get_student_account_by_username(session["username"])
    if not account or not check_password_hash(account["password_hash"], current):
        return jsonify({"error": "Current password is incorrect."}), 400
    if len(new) < 12:
        return jsonify({"error": "New password must be at least 12 characters."}), 400
    db.update_student_account_password(account["id"], generate_password_hash(new))
    return jsonify({"ok": True, "message": "Password updated."})


@app.get("/api/status")
@login_required
def api_status():
    df = dataset(); bundle = model_bundle()
    return jsonify({"dataset_available": df is not None, "dataset_path": str(DATA_PATH),
                    "row_count": len(df) if df is not None else 0,
                    "schema": schema_info(student_view(df)) if df is not None else None,
                    "model_available": bundle is not None,
                    "target_configured": bool(TARGET_COLUMN and df is not None and TARGET_COLUMN in df.columns)})


@app.get("/api/student-accounts")
@login_required
def api_student_accounts():
    return jsonify({"accounts": db.list_student_accounts()})


@app.post("/api/student-accounts")
@login_required
def api_student_account_create():
    body = request.get_json(silent=True) or {}
    username = str(body.get("username", "")).strip()
    password = str(body.get("password", ""))
    source_id = str(body.get("source_id", "")).strip()
    if len(username) < 3 or len(password) < 12 or not source_id:
        return jsonify({"error": "Enter a username (3+ characters), a password (12+ characters), and a student source ID."}), 400
    if source_student_data(source_id) is None:
        return jsonify({"error": "That student source ID was not found in the configured dataset."}), 400
    with db.connection() as conn:
        taken = conn.execute("SELECT 1 FROM admins WHERE lower(username)=lower(?) UNION SELECT 1 FROM student_accounts WHERE lower(username)=lower(?) LIMIT 1",
                             (username, username)).fetchone()
    if taken:
        return jsonify({"error": "That username is already in use."}), 409
    try:
        account_id = db.create_student_account(username, generate_password_hash(password), source_id)
    except Exception:
        return jsonify({"error": "An account is already linked to that source ID or username."}), 409
    return jsonify({"id": account_id, "username": username, "source_id": source_id}), 201


@app.delete("/api/student-accounts/<int:account_id>")
@login_required
def api_student_account_delete(account_id):
    return ("", 204) if db.delete_student_account(account_id) else (jsonify({"error": "Student account not found."}), 404)


@app.get("/api/dashboard")
@login_required
def api_dashboard():
    df = dataset()
    if df is None: return jsonify({"available": False, "message": "Add the Kaggle CSV to data/student_dataset.csv to see dataset metrics."})
    result = summary(student_view(df))
    result["available"] = True
    result["recent_predictions"] = db.prediction_history(limit=8)
    batch = batch_risk_summary(df=df)
    result["low_risk_count"] = batch["counts"].get(LOW_RISK_LABEL, 0) if batch and LOW_RISK_LABEL else 0
    result["high_risk_count"] = batch["total"] if batch else 0
    result["risk_label_mapping_configured"] = bool(batch and LOW_RISK_LABEL)
    result["risk_counts_source"] = "model estimates over source rows" if batch else "unavailable"
    return jsonify(result)


@app.get("/api/students")
@login_required
def api_students():
    df = dataset()
    if df is None: return jsonify({"available": False, "rows": [], "schema": None})
    view = student_view(df)
    rows = view.astype(object).where(pd.notna(view), None).to_dict(orient="records")
    if STUDENT_ID_COLUMN and STUDENT_ID_COLUMN in df.columns:
        # Stable IDs derive from the source identifier; no extra student columns are invented.
        return jsonify({"available": True, "rows": [{"source_id": str(row.get(STUDENT_ID_COLUMN)), "data": row} for row in rows], "schema": schema_info(view)})
    return jsonify({"available": True, "rows": [{"source_id": str(i + 1), "data": row} for i, row in enumerate(rows)], "schema": schema_info(view), "id_notice": "Showing source row numbers because no student ID column is configured."})


@app.get("/api/students/<source_id>")
@login_required
def api_student(source_id):
    data = source_student_data(source_id)
    if data is None: return jsonify({"error": "Student record was not found."}), 404
    history = db.prediction_history(source_id=source_id, limit=100)
    return jsonify({"source_id": source_id, "data": data, "recommendations": recommendations(data),
                    "predictions": history})


@app.post("/api/students")
@login_required
def api_student_create():
    body = request.get_json(silent=True) or {}
    if not isinstance(body.get("data"), dict) or not body["data"]: return jsonify({"error": "Provide a non-empty data object."}), 400
    df = dataset()
    if df is None: return jsonify({"error": "The dataset schema is required before creating student records."}), 503
    invalid = set(body["data"]) - set(student_view(df).columns)
    if invalid: return jsonify({"error": "Unknown dataset fields: " + ", ".join(sorted(invalid))}), 400
    source_id = body.get("source_id")
    if source_id is None and STUDENT_ID_COLUMN and STUDENT_ID_COLUMN in body["data"]:
        source_id = body["data"][STUDENT_ID_COLUMN]
    try: sid = db.save_student(body["data"], source_id=str(source_id) if source_id is not None else None)
    except Exception: return jsonify({"error": "That source identifier is already in use."}), 409
    return jsonify({"id": sid}), 201


@app.get("/api/records")
@login_required
def api_operational_records():
    records = db.list_students()
    for record in records:
        try: record["data"] = json.loads(record.pop("data_json"))
        except (TypeError, ValueError): record["data"] = {}
    return jsonify({"records": records})


@app.put("/api/students/<int:student_id>")
@login_required
def api_student_update(student_id):
    body = request.get_json(silent=True) or {}; data = body.get("data")
    if not isinstance(data, dict) or not data: return jsonify({"error": "Provide a non-empty data object."}), 400
    df = dataset()
    if df is None: return jsonify({"error": "Dataset unavailable"}), 503
    if set(data) - set(student_view(df).columns): return jsonify({"error": "Submitted fields must match the approved student fields."}), 400
    sid = db.save_student(data, student_id=student_id)
    return (jsonify({"id": sid}), 200) if sid else (jsonify({"error": "Student not found"}), 404)


@app.delete("/api/students/<int:student_id>")
@login_required
def api_student_delete(student_id):
    return ("", 204) if db.delete_student(student_id) else (jsonify({"error": "Student not found"}), 404)


@app.post("/api/predict")
@login_required
def api_predict():
    bundle = model_bundle()
    if not bundle: return jsonify({"error": "No trained model is available. Configure the target and train a model first."}), 503
    body = request.get_json(silent=True) or {}; values = body.get("features", body)
    if not isinstance(values, dict): return jsonify({"error": "Feature values must be an object."}), 400
    try:
        result = predict(bundle, values)
        prediction_id = db.save_prediction(values, result["label"], result["probabilities"], bundle["model_name"], body.get("student_id"), body.get("source_id"))
        return jsonify({**result, "prediction_id": prediction_id, "model_name": bundle["model_name"],
                        "target": bundle["target"], "recommendations": recommendations(values),
                        "disclaimer": "This is a model estimate, not a guaranteed future outcome."})
    except (ValueError, TypeError) as exc: return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction could not be completed."}), 500


@app.get("/api/analytics")
@login_required
def api_analytics():
    df = dataset()
    return (jsonify(summary(student_view(df))), 200) if df is not None else (jsonify({"available": False}), 200)


@app.get("/api/model")
@login_required
def api_model():
    bundle = model_bundle()
    if not bundle: return jsonify({"available": False, "message": "Train a model after confirming the dataset target."})
    importance = bundle.get("decision_tree_feature_importance", [])
    tree = bundle.get("pipelines", {}).get("Decision Tree")
    if not importance and tree:
        classifier = tree.named_steps.get("classifier")
        if hasattr(classifier, "feature_importances_"):
            names = tree.named_steps["preprocess"].get_feature_names_out()
            importance = sorted(({"feature": str(n), "value": float(v)} for n, v in zip(names, classifier.feature_importances_) if v > 0),
                                key=lambda x: x["value"], reverse=True)[:15]
    return jsonify({"available": True, "selected_model": bundle["model_name"], "available_models": list(bundle.get("pipelines", {bundle["model_name"]: bundle["pipeline"]})), "target": bundle["target"], "metrics": bundle["metrics"], "features": bundle["features"], "feature_types": bundle.get("feature_types", {}), "feature_options": bundle.get("feature_options", {}), "feature_bounds": bundle.get("feature_bounds", {}), "feature_steps": bundle.get("feature_steps", {}), "classes": bundle["classes"], "trained_rows": bundle["trained_rows"], "test_rows": bundle["test_rows"], "feature_importance": importance})


@app.post("/api/model/select")
@login_required
def api_model_select():
    bundle = model_bundle()
    if not bundle:
        return jsonify({"error": "Train a model before selecting a prediction model."}), 503
    body = request.get_json(silent=True) or {}
    name = body.get("model_name")
    pipelines = bundle.get("pipelines", {})
    if not pipelines:
        return jsonify({"error": "This saved model is outdated. Retrain it to enable model selection."}), 409
    if name not in pipelines:
        return jsonify({"error": "Choose a model from the available trained models."}), 400
    bundle["model_name"] = name
    bundle["pipeline"] = pipelines[name]
    temporary_path = MODEL_PATH.with_name(MODEL_PATH.name + ".tmp")
    try:
        joblib.dump(bundle, temporary_path)
        os.replace(temporary_path, MODEL_PATH)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    _RISK_CACHE.update(key=None, value=None)
    return jsonify({"selected_model": name, "metrics": bundle["metrics"][name]})


@app.get("/api/predictions")
@login_required
def api_predictions(): return jsonify(db.prediction_history(limit=min(request.args.get("limit", 100, type=int), 1000)))


@app.get("/api/at-risk")
@login_required
def api_at_risk():
    df, bundle = dataset(), model_bundle()
    if df is None or bundle is None:
        return jsonify({"available": False, "message": "Add the dataset and train the dropout model before listing at-risk estimates."})
    try:
        batch = batch_risk_summary(df=df, bundle=bundle)
        if batch is None:
            return jsonify({"available": False, "message": "The configured high-risk label is not a class in the trained model."})
        return jsonify({"available": True, "label": batch["label"], "total": batch["total"],
                        "rows": batch["rows"], "truncated": batch["truncated"],
                        "message": "These are model estimates generated from source-row features. The CSV dropout outcome was not used as the displayed prediction."})
    except Exception:
        app.logger.exception("Batch risk scoring failed")
        return jsonify({"available": False, "message": "Could not score the source records with the saved model."}), 500


@app.get("/reports/student/<source_id>.html")
@login_any_required
def report_student(source_id):
    if session.get("student_account_id") and str(session.get("source_id")) != str(source_id):
        return "You can only access your own report.", 403
    data = source_student_data(source_id)
    if data is None: return jsonify({"error": "Student record was not found."}), 404
    history = db.prediction_history(source_id=source_id, limit=100)
    prediction = history[0] if history else None
    if prediction and prediction.get("probabilities_json"):
        prediction["probabilities"] = json.loads(prediction["probabilities_json"])
    if prediction is None:
        bundle = model_bundle()
        if bundle and all(name in data for name in bundle["features"]):
            values = {name: data[name] for name in bundle["features"]}
            try:
                estimate = predict(bundle, values)
                db.save_prediction(values, estimate["label"], estimate["probabilities"], bundle["model_name"], source_id=source_id)
                prediction = db.prediction_history(source_id=source_id, limit=1)[0]
                prediction["probabilities"] = json.loads(prediction["probabilities_json"]) if prediction.get("probabilities_json") else None
            except (ValueError, TypeError):
                app.logger.exception("Could not create report estimate for source record %s", source_id)
    return student_report(data, prediction, recommendations(data))


@app.get("/reports/analytics.txt")
@login_required
def report_analytics():
    df = dataset()
    if df is None: return "Dataset is not available. Add the Kaggle CSV first.", 503
    report = summary(student_view(df))
    response = make_response("Smart Student Performance Analyser\nDataset analytics summary\n\n" + json.dumps(report, indent=2, ensure_ascii=False))
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=dataset_analytics.txt"
    return response


@app.get("/api/export.csv")
@login_required
def export_csv():
    df = dataset()
    if df is None: return jsonify({"error": "Dataset unavailable"}), 503
    buf = io.StringIO(); student_view(df).to_csv(buf, index=False)
    response = make_response(buf.getvalue()); response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=student_records.csv"
    return response


@app.errorhandler(500)
def internal_error(error):
    app.logger.exception("Unhandled server error", exc_info=error)
    return jsonify({"error": "An unexpected server error occurred."}), 500


if __name__ == "__main__": app.run(debug=os.environ.get("FLASK_DEBUG") == "1")

