"""Reproducible OULAD training pipeline for EduPredict Cloud."""
from pathlib import Path
import json
import sys
import zipfile
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score,
                             average_precision_score, confusion_matrix)
from sklearn.model_selection import GroupShuffleSplit, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "oulad_full.zip"
ART = ROOT / "backend" / "model_artifacts"
FEATURES = ["total_clicks", "active_days", "avg_clicks_per_active_day", "resources_accessed", "assessments_submitted", "studied_credits", "previous_attempts"]

def load_tables():
    with zipfile.ZipFile(RAW) as archive:
        return {name: pd.read_csv(archive.open(f"{name}.csv")) for name in ["studentInfo", "studentVle", "studentAssessment", "assessments"]}

def build_features(tables):
    info, vle, sa, assessments = tables["studentInfo"], tables["studentVle"], tables["studentAssessment"], tables["assessments"]
    clicks = vle.groupby(["code_module", "code_presentation", "id_student"]).agg(
        total_clicks=("sum_click", "sum"), active_days=("date", "nunique"), resources_accessed=("id_site", "nunique")
    ).reset_index()
    marks = sa.merge(assessments[["id_assessment", "code_module", "code_presentation"]], on="id_assessment", how="left")
    marks["score"] = pd.to_numeric(marks["score"], errors="coerce")
    marks = marks.groupby(["code_module", "code_presentation", "id_student"]).agg(
        assessments_submitted=("id_assessment", "nunique"), mean_score=("score", "mean")
    ).reset_index()
    df = info.merge(clicks, on=["code_module", "code_presentation", "id_student"], how="left").merge(marks, on=["code_module", "code_presentation", "id_student"], how="left")
    df["previous_attempts"] = df["num_of_prev_attempts"]
    df["avg_clicks_per_active_day"] = df["total_clicks"] / df["active_days"].replace(0, np.nan)
    df["target_at_risk"] = (df["final_result"].isin(["Fail", "Withdrawn"])).astype(int)
    df[FEATURES] = df[FEATURES].fillna(0)
    return df

def metric_row(name, model, x_test, y_test):
    prob = model.predict_proba(x_test)[:, 1]
    pred = (prob >= 0.5).astype(int)
    return {"model": name, "accuracy": round(accuracy_score(y_test, pred), 4), "balanced_accuracy": round(balanced_accuracy_score(y_test, pred), 4), "precision": round(precision_score(y_test, pred, zero_division=0), 4), "recall": round(recall_score(y_test, pred, zero_division=0), 4), "f1": round(f1_score(y_test, pred, zero_division=0), 4), "roc_auc": round(roc_auc_score(y_test, prob), 4), "pr_auc": round(average_precision_score(y_test, prob), 4), "confusion_matrix": confusion_matrix(y_test, pred).tolist()}

def main():
    if not RAW.exists():
        raise SystemExit(f"Dataset missing: {RAW}. Download the OULAD archive first.")
    ART.mkdir(parents=True, exist_ok=True)
    df = build_features(load_tables())
    x, y, groups = df[FEATURES], df["target_at_risk"], df["id_student"]
    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(split.split(x, y, groups))
    pre = ColumnTransformer([("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), FEATURES)])
    candidates = {
        "logistic_regression": Pipeline([("preprocess", pre), ("model", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42))]),
        "random_forest": Pipeline([("preprocess", pre), ("model", RandomForestClassifier(n_estimators=150, max_depth=8, class_weight="balanced", random_state=42, n_jobs=-1))]),
    }
    results = []
    for name, model in candidates.items():
        model.fit(x.iloc[train_idx], y.iloc[train_idx])
        row = metric_row(name, model, x.iloc[test_idx], y.iloc[test_idx])
        row["cv_roc_auc"] = round(float(cross_val_score(model, x.iloc[train_idx], y.iloc[train_idx], cv=StratifiedKFold(3, shuffle=True, random_state=42), scoring="roc_auc").mean()), 4)
        results.append(row)
    best_name = max(results, key=lambda r: r["roc_auc"])["model"]
    best = candidates[best_name]
    best.fit(x.iloc[train_idx], y.iloc[train_idx])
    joblib.dump(best, ART / "risk_model.joblib")
    demo = df.sample(min(80, len(df)), random_state=42).copy()
    demo["student_label"] = "Student " + demo["id_student"].astype(str)
    demo[["student_label", "code_module", "code_presentation", *FEATURES, "target_at_risk"]].to_json(ART / "demo_students.json", orient="records")
    metadata = {"model_version": "oulad-risk-v1", "dataset": "Open University Learning Analytics Dataset (UCI, 2017)", "feature_names": FEATURES, "target": "Fail or Withdrawn", "records": int(len(df)), "train_records": int(len(train_idx)), "test_records": int(len(test_idx)), "selected_model": best_name, "metrics": results, "limitations": ["Observational research data is not a causal measure.", "The model is a decision-support prototype and must not determine grades or progression.", "Demographic fairness requires additional institutional data and review."]}
    (ART / "metadata.json").write_text(json.dumps(metadata, indent=2))
    (ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)
    df.to_csv(ROOT / "data" / "processed" / "oulad_features.csv", index=False)
    print(json.dumps(metadata, indent=2))

if __name__ == "__main__":
    main()

