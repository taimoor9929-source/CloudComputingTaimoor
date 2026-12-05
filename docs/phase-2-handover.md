# Phase 2 handover

## Current status

Phase 1 local application, OULAD model training, Flask API, React UI, evaluation metadata, responsible-AI boundary and automated tests are implemented. The original coursework resources are preserved. No cloud resources, deployment or active CI/CD were created.

## Run locally

Install `requirements.txt`, ensure `data/raw/oulad_full.zip` exists, run `python ml/train.py`, build with `npm install` and `npm run build` in `frontend`, then run `python -m backend.app.main`.

## Next stage

Create and validate a Dockerfile; add a Render Blueprint; design private S3 and EC2/CloudFormation resources; configure least-privilege IAM; add GitLab CI stages for Python tests, frontend build, dependency scanning, container build, deployment and health-check rollback. Obtain explicit approval before provisioning or incurring cloud costs.
