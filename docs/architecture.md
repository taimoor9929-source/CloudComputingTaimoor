# EduPredict Cloud architecture

## Implemented Phase 1

```mermaid
flowchart LR
  Browser[React/Vite dashboard] -->|REST JSON /api| Flask[Flask application]
  Flask --> Model[Committed scikit-learn model]
  Flask --> Artifacts[Evaluation metadata and demo records]
  Train[ml/train.py] -->|OULAD archive| Features[Feature engineering]
  Features --> Train
  Train --> Model
```

Flask serves the API and can serve `frontend/dist` after a production build. No external database is required; demonstration state is intentionally lightweight and the batch endpoint does not retain uploads.

## Deferred Phase 2

Render is the proposed PaaS host for the single container. AWS EC2 is the proposed training/IaaS environment, S3 the private artefact store and CloudFormation the Infrastructure-as-Code layer. GitLab CI/CD will later run tests, build the container, scan dependencies and deploy with health verification. These are plans, not implemented infrastructure.
