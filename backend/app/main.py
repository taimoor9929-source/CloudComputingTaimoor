from pathlib import Path
import json
import io
import os
import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "backend" / "model_artifacts"
FRONTEND = ROOT / "frontend" / "dist"
app = Flask(__name__, static_folder=str(FRONTEND), static_url_path="")
CORS(app)

FEATURES = ["total_clicks", "active_days", "avg_clicks_per_active_day", "resources_accessed", "assessments_submitted", "studied_credits", "previous_attempts"]
COURSES = [{"id":"COM7333","title":"Enterprise Cloud Computing","description":"Cloud architecture, enterprise integration and modern DevOps.","progress":72,"modules":6},{"id":"ML701","title":"Applied Machine Learning","description":"Responsible predictive modelling for real-world decision support.","progress":48,"modules":5},{"id":"SE702","title":"Software Quality Engineering","description":"Testing, maintainability and secure delivery practices.","progress":81,"modules":4}]

def metadata():
    path = ART / "metadata.json"
    return json.loads(path.read_text()) if path.exists() else {"model_version":"not-trained","feature_names":FEATURES,"metrics":[]}

def model():
    path = ART / "risk_model.joblib"
    return joblib.load(path) if path.exists() else None

@app.get("/api/health")
def health(): return jsonify({"status":"ok","model_loaded":model() is not None,"version":"0.1.0"})

@app.get("/api/version")
def version(): return jsonify({"application":"EduPredict Cloud","version":"0.1.0","model_version":metadata().get("model_version","not-trained"),"deployment":"local prototype"})

@app.get("/api/courses")
def courses(): return jsonify(COURSES)

@app.get("/api/students")
def students():
    path = ART / "demo_students.json"
    if not path.exists(): return jsonify([])
    return jsonify(json.loads(path.read_text()))

@app.get("/api/model/evaluation")
def evaluation(): return jsonify(metadata())

def validate(payload):
    if not isinstance(payload, dict): raise ValueError("JSON object required")
    missing = [f for f in FEATURES if f not in payload]
    if missing: raise ValueError("Missing fields: " + ", ".join(missing))
    values = {}
    for f in FEATURES:
        try: values[f] = float(payload[f])
        except (TypeError, ValueError): raise ValueError(f"{f} must be numeric")
        if values[f] < 0: raise ValueError(f"{f} must be non-negative")
    return pd.DataFrame([values], columns=FEATURES)

@app.post("/api/predict")
def predict():
    try:
        x = validate(request.get_json(silent=True))
        m = model()
        if m is None: return jsonify({"error":"Model artefact is not available. Run python ml/train.py first."}), 503
        probability = float(m.predict_proba(x)[0,1])
        band = "high" if probability >= .65 else "moderate" if probability >= .35 else "low"
        return jsonify({"at_risk_probability":round(probability,4),"risk_band":band,"model_version":metadata().get("model_version"),"support_actions":["Review recent learning activity with the personal tutor.","Offer a formative study-planning conversation.","Check whether learning resources are accessible and understood."],"responsible_use":"This is an uncertain early-support indicator, not a grade or progression decision."})
    except ValueError as e: return jsonify({"error":str(e)}), 400

@app.post("/api/predict/batch")
def batch_predict():
    if "file" not in request.files: return jsonify({"error":"Attach a CSV file using field name 'file'."}), 400
    if request.files["file"].content_length and request.files["file"].content_length > 2_000_000: return jsonify({"error":"File exceeds 2 MB limit."}), 413
    try:
        df = pd.read_csv(io.BytesIO(request.files["file"].read()), nrows=1000)
        missing = [f for f in FEATURES if f not in df.columns]
        if missing: return jsonify({"error":"Missing columns: " + ", ".join(missing)}), 400
        m = model()
        if m is None: return jsonify({"error":"Model artefact is not available."}), 503
        out = df.copy(); out["at_risk_probability"] = m.predict_proba(df[FEATURES].apply(pd.to_numeric, errors="raise"))[:,1].round(4)
        return jsonify({"count":len(out),"results":out.head(100).to_dict(orient="records")})
    except Exception as e: return jsonify({"error":f"Could not process CSV: {e}"}), 400

@app.route("/", defaults={"path":""})
@app.route("/<path:path>")
def frontend(path):
    if FRONTEND.exists():
        file = FRONTEND / path
        if path and file.exists(): return send_from_directory(FRONTEND, path)
        if (FRONTEND / "index.html").exists(): return send_from_directory(FRONTEND, "index.html")
    return jsonify({"message":"EduPredict Cloud API is running","docs":"See docs/api-documentation.md"})

if __name__ == "__main__": app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=True)

