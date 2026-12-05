# Future cloud plan (not implemented)

The intended Phase 2 architecture is a single container on Render serving the built React UI and Flask API. EC2 may reproduce model training, S3 may hold private source/model artefacts, and CloudFormation may define infrastructure. CI/CD should run only after credentials, cost controls, IAM, secrets management, scanning and rollback procedures are approved. This file documents a proposal only.
