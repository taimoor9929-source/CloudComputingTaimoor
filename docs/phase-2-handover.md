# Phase 2 handover

## Current status

Phase 1 local application, OULAD model training, Flask API, React UI, evaluation metadata, responsible-AI boundary and automated tests are implemented. The original coursework resources are preserved. No cloud resources, deployment or active CI/CD were created.

## Run locally

Install `requirements.txt`, ensure `data/raw/oulad_full.zip` exists, run `python ml/train.py`, build with `npm install` and `npm run build` in `frontend`, then run `python -m backend.app.main`.

## Next stage

The AWS deployment package now includes a Dockerfile and Elastic Beanstalk Docker metadata. The deployment remains intentionally minimal: one application environment, no database, no S3 artefact store, and no custom domain. Future work can add private S3/EC2/CloudFormation resources and GitLab deployment stages only after separate approval.
