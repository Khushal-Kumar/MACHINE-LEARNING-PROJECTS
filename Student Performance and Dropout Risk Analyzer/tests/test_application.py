"""Focused local checks. Temporary fixture rows are never shipped as dataset data."""
import tempfile
import unittest
import json
from pathlib import Path

import pandas as pd
from werkzeug.security import generate_password_hash

import app as webapp
from database import db
from analytics.analysis import summary
from ml.predict import predict
from ml.train_model import train
from services.recommendation_service import recommendations


class ProjectChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.old_db, self.old_data, self.old_model = db.DB_PATH, webapp.DATA_PATH, webapp.MODEL_PATH
        db.DB_PATH = self.root / "test.sqlite3"
        webapp.DATA_PATH = self.root / "student_dataset.csv"
        webapp.MODEL_PATH = self.root / "model.joblib"
        db.initialize()
        webapp.app.config.update(TESTING=True, SECRET_KEY="test-key")
        self.client = webapp.app.test_client()

    def tearDown(self):
        db.DB_PATH, webapp.DATA_PATH, webapp.MODEL_PATH = self.old_db, self.old_data, self.old_model
        self.temp.cleanup()

    def login(self):
        with db.connection() as conn:
            conn.execute("INSERT INTO admins(username,password_hash) VALUES(?,?)",
                         ("tester", generate_password_hash("a-long-test-password")))
        return self.client.post("/login", data={"username": "tester", "password": "a-long-test-password"})

    def test_missing_dataset_is_reported_without_fabrication(self):
        self.login()
        response = self.client.get("/api/dashboard")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json["available"])
        self.assertIn("student_dataset.csv", response.json["message"])

    def test_authentication_protects_pages_and_apis(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/api/status").status_code, 401)
        self.assertEqual(self.login().status_code, 302)
        self.assertEqual(self.client.get("/api/status").status_code, 200)

    def test_authenticated_pages_render(self):
        self.login()
        for path in ("/", "/students", "/prediction", "/analytics", "/at-risk", "/model-insights", "/reports"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_admin_creates_student_login_and_student_is_limited_to_own_portal(self):
        self.login()
        pd.DataFrame({"person_id": ["student-1", "student-2"],
                      "attendance_rate": [70, 95], "units_failed": [2, 0],
                      "missed_deadlines": [3, 0]}).to_csv(webapp.DATA_PATH, index=False)
        create = self.client.post("/api/student-accounts", json={"username": "learner1",
                                   "password": "initial-passphrase-123", "source_id": "student-1"})
        self.assertEqual(create.status_code, 201)
        self.assertEqual(self.client.post("/api/student-accounts", json={"username": "learner2",
                              "password": "initial-passphrase-123", "source_id": "missing"}).status_code, 400)
        student_client = webapp.app.test_client()
        login = student_client.post("/login", data={"username": "learner1", "password": "initial-passphrase-123"})
        self.assertEqual(login.status_code, 302)
        self.assertEqual(login.location, "/student-portal")
        portal = student_client.get("/student-portal")
        self.assertEqual(portal.status_code, 200)
        self.assertIn(b"student-1", portal.data)
        self.assertNotIn(b"student-2", portal.data)
        self.assertEqual(student_client.get("/api/students").status_code, 403)
        self.assertEqual(student_client.get("/reports/student/student-2.html").status_code, 403)
        self.assertEqual(student_client.get("/reports/student/student-1.html").status_code, 200)
        changed = student_client.post("/student-portal/change-password", json={
            "current_password": "initial-passphrase-123", "new_password": "replacement-passphrase-456"})
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(student_client.post("/logout").status_code, 302)
        self.assertEqual(student_client.post("/login", data={"username": "learner1",
                                      "password": "replacement-passphrase-456"}).status_code, 302)

    def test_training_pipeline_predicts_and_records_real_metrics(self):
        # This deterministic fixture exists only during this unit test.
        df = pd.DataFrame({
            "age": [18 + i % 10 for i in range(50)], "weekly_work_hours": [i % 36 for i in range(50)],
            "course_type": ["STEM" if i % 2 else "Business" for i in range(50)],
            "study_mode": ["Full-time" if i % 3 else "Online" for i in range(50)],
            "semester": [1 + i % 8 for i in range(50)], "units_enrolled": [4 + i % 8 for i in range(50)],
            "attendance_rate": [40 + i % 50 for i in range(50)],
            "assignments_submitted_rate": [45 + i % 55 for i in range(50)],
            "library_visits_per_month": [i % 20 for i in range(50)],
            "extracurricular_activities": [i % 2 for i in range(50)],
            "missed_deadlines": [i % 4 for i in range(50)],
            "stress_level": [1 + i % 10 for i in range(50)],
            "sleep_hours": [5 + (i % 40) / 10 for i in range(50)],
            "outcome": ["high" if i % 5 >= 3 else "low" for i in range(50)]})
        df.to_csv(webapp.DATA_PATH, index=False)
        result = train(webapp.DATA_PATH, "outcome", webapp.MODEL_PATH)
        bundle = webapp.load_model(webapp.MODEL_PATH)
        estimate_input = {"age": 22, "weekly_work_hours": 20, "course_type": "STEM", "study_mode": "Full-time",
                          "semester": 3, "units_enrolled": 8, "attendance_rate": 61,
                          "assignments_submitted_rate": 70, "library_visits_per_month": 4,
                          "extracurricular_activities": "Yes", "missed_deadlines": 2,
                          "stress_level": 5, "sleep_hours": 7.0}
        estimate = predict(bundle, estimate_input)
        self.assertIn(estimate["label"], {"low", "high"})
        self.assertEqual(len(bundle["metrics"]), 6)
        self.assertEqual(result["rows"], 50)
        self.login()
        estimate_response = self.client.post("/api/predict", json={"features": estimate_input})
        self.assertEqual(estimate_response.status_code, 200)
        self.assertEqual(self.client.post("/api/what-if", json={}).status_code, 404)
        model_response = self.client.get("/api/model").json
        self.assertTrue(model_response["available"])
        self.assertTrue(model_response["feature_importance"])
        self.assertEqual(len(model_response["available_models"]), 6)
        switched = self.client.post("/api/model/select", json={"model_name": "Decision Tree"})
        self.assertEqual(switched.status_code, 200)
        self.assertEqual(self.client.get("/api/model").json["selected_model"], "Decision Tree")
        tree_prediction = self.client.post("/api/predict", json={"features": estimate_input})
        self.assertEqual(tree_prediction.json["model_name"], "Decision Tree")
        self.assertEqual(self.client.post("/api/model/select", json={"model_name": "Unknown"}).status_code, 400)
        report = self.client.get("/reports/student/1.html")
        self.assertEqual(report.status_code, 200)
        self.assertIn(b"Latest model estimate", report.data)
        self.assertIn(b"Attendance is", report.data)
        profile = self.client.get("/api/students/1").json
        self.assertTrue(profile["predictions"])
        self.assertIn(profile["predictions"][0]["predicted_label"].encode(), report.data)
        self.assertEqual(self.client.get("/api/export.csv").status_code, 200)
        self.assertEqual(self.client.get("/reports/analytics.txt").status_code, 200)
        self.assertEqual(self.client.get("/reports/student/1.html").status_code, 200)

    def test_selected_fields_generate_relevant_suggestions(self):
        suggestions = recommendations({"attendance_rate": 100, "assignments_submitted_rate": 85,
                                       "weekly_work_hours": 21, "units_failed": 1,
                                       "units_enrolled": 4, "units_passed": 3,
                                       "missed_deadlines": 0, "stress_level": 2, "sleep_hours": 10})
        self.assertTrue(any("work hours" in suggestion for suggestion in suggestions))
        self.assertTrue(any("failed" in suggestion for suggestion in suggestions))

    def test_identifier_is_excluded_from_academic_averages_and_correlations(self):
        stats = summary(pd.DataFrame({"person_id": [1, 2, 3], "age": [18, 20, 22],
                                      "attendance_rate": [60, 80, 100]}))
        self.assertIn("person_id", stats["numeric"])
        self.assertNotIn("person_id", stats["averages"])
        self.assertNotIn("person_id", stats["correlation"])

    def test_operational_student_crud_and_prediction_history(self):
        self.login()
        pd.DataFrame({"attendance_rate": [80, 90], "gender": ["Female", "Male"]}).to_csv(webapp.DATA_PATH, index=False)
        created = self.client.post("/api/students", json={"data": {"attendance_rate": 80, "gender": "Female"}})
        self.assertEqual(created.status_code, 201)
        student_id = created.json["id"]
        self.assertEqual(self.client.get("/api/records").json["records"][0]["id"], student_id)
        self.assertEqual(self.client.put(f"/api/students/{student_id}", json={"data": {"attendance_rate": 91, "gender": "Male"}}).status_code, 200)
        self.assertEqual(json.loads(db.get_student(student_id)["data_json"])["attendance_rate"], 91)
        self.assertEqual(self.client.delete(f"/api/students/{student_id}").status_code, 204)
        prediction_id = db.save_prediction({"attendance_rate": 80}, "low", {"low": .8, "high": .2}, "Decision Tree")
        self.assertEqual(db.prediction_history()[0]["id"], prediction_id)


if __name__ == "__main__": unittest.main()
