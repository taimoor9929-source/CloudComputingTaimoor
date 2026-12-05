# API documentation

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | API and model loading status |
| GET | `/api/version` | Application and model versions |
| GET | `/api/courses` | Fictional course catalogue |
| GET | `/api/students` | Anonymised demonstration records |
| GET | `/api/model/evaluation` | Generated dataset and evaluation metadata |
| POST | `/api/predict` | Validate features and return one support indicator |
| POST | `/api/predict/batch` | Process a CSV temporarily, maximum 2 MB and 1,000 rows |

Prediction feature names are: `total_clicks`, `active_days`, `avg_clicks_per_active_day`, `resources_accessed`, `assessments_submitted`, `studied_credits`, and `previous_attempts`.
