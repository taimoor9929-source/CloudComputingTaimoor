# Machine-learning methodology

## Data and objective

The pipeline uses the Open University Learning Analytics Dataset (OULAD), downloaded as the UCI public archive. The target is a binary early-support indicator: `1` when the recorded final result is `Fail` or `Withdrawn`, otherwise `0`. It is not a grade prediction or an autonomous decision.

## Feature engineering

The pipeline joins `studentInfo`, `studentVle`, `studentAssessment` and `assessments` by presentation and anonymised student identifier. It calculates total VLE interactions, active learning days, average interactions per active day, distinct resources accessed, submitted assessments, studied credits and previous attempts. Missing aggregates are imputed to zero in the prepared feature table. GroupShuffleSplit keeps a student's records from crossing the train/test boundary.

## Models and results

`ml/train.py` compares class-weighted logistic regression and a class-weighted random forest. It writes `backend/model_artifacts/metadata.json`, `demo_students.json`, `risk_model.joblib` and `data/processed/oulad_features.csv`. Current generated metrics are recorded in `metadata.json`; the selected model is random forest with held-out ROC-AUC 0.9435, PR-AUC 0.9605, F1 0.8768 and balanced accuracy 0.8858. These results are experimental and should not be presented as institutional performance.

## Limitations and safeguards

The data is historical and observational, so the model cannot establish causation. Demographic fairness requires protected-attribute governance and local validation that are outside this prototype. Predictions include uncertainty, model version and support-only actions. The UI explicitly prohibits use for grades, progression, admissions, funding or discipline.
