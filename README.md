# EduPredict Cloud

Phase 1 implementation for COM7333 Enterprise Cloud Computing: a local, cloud-ready learning management and student performance support prototype for Leeds Trinity University.

## What is implemented

- React/Vite responsive academic dashboard with course pulse, learning catalogue, student directory, prediction workspace, evaluation summary and responsible-AI views.
- Flask REST API with health/version, courses, anonymised students, individual prediction and temporary batch prediction endpoints.
- Reproducible OULAD pipeline using pandas and scikit-learn, with group-separated train/test evaluation and a committed model artefact.
- Genuine model comparison, held-out metrics and cross-validation metadata generated from the Open University Learning Analytics Dataset.
- Input validation, upload size/row limits, explicit human-oversight messaging and no permanent upload storage by default.
- Original assessment brief and lecture materials preserved unchanged.

## Local setup

Prerequisites: Python 3.12+, Node.js 20+, npm.

```powershell
python -m pip install -r requirements.txt
python ml/train.py
cd frontend
npm install
npm run build
cd ..
python -m backend.app.main
```

The API is available at `http://127.0.0.1:5000`. During development, run `npm run dev` from `frontend` for the Vite UI at `http://127.0.0.1:5173`; Vite proxies `/api` to Flask.

The OULAD archive is stored locally as `data/raw/oulad_full.zip` for reproducible training and is excluded from Git because it is a large public source archive. The training script expects that archive; it can be retrieved from the UCI OULAD dataset page.

## Tests

```powershell
pytest -q
cd frontend
npm run build
```

## Responsible AI boundary

The risk model is an academic decision-support prototype. It must not determine grades, progression, admissions, funding, discipline or eligibility. It uses anonymised historical research data, expresses uncertainty, and requires qualified staff to interpret any support signal. OULAD is observational and may not generalise to this university.

## Deployment

The live deployment is available at [http://13.53.131.195](http://13.53.131.195). The `main` branch is configured for GitHub Actions: every push runs the CI gate and, after it passes, deploys the latest commit to the existing EC2 instance through AWS Systems Manager. The workflow does not require an inbound SSH rule.

The deployment workflow requires the repository secrets `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`, belonging to a narrowly scoped deployment user with `ssm:SendCommand`, `ssm:GetCommandInvocation` and `ssm:DescribeInstanceInformation`. The EC2 instance must have an instance profile with `AmazonSSMManagedInstanceCore` and be registered as a managed SSM node. GitHub OIDC is preferred, but this AWS account currently requires an upgrade before identity providers can be activated.

See [docs/architecture.md](docs/architecture.md), [docs/machine-learning-methodology.md](docs/machine-learning-methodology.md), [docs/requirements-traceability-matrix.md](docs/requirements-traceability-matrix.md) and [docs/phase-2-handover.md](docs/phase-2-handover.md).

