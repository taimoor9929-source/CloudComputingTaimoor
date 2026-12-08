# GitHub Actions deployment

EduPredict Cloud uses one pipeline workflow:

- `ci.yml` runs backend tests and the production frontend build on pushes and pull requests to `main`. On a push to `main`, the deployment job runs only after both checks pass and sends the deployment script to EC2 through AWS Systems Manager.

## Required AWS setup

1. Attach an EC2 instance profile containing `AmazonSSMManagedInstanceCore` to instance `i-010b5db323d521086` in `eu-north-1`.
2. Ensure the instance is shown as **Online** in Systems Manager > Fleet Manager. It needs outbound HTTPS access to the SSM endpoints.
3. Create a deployment IAM user with a customer-managed policy granting only:

   - `ssm:SendCommand`
   - `ssm:GetCommandInvocation`
   - `ssm:DescribeInstanceInformation`

   Restrict `ssm:SendCommand` to the EC2 instance ARN where practical. Create one access key for this user and rotate it regularly.

4. Add the access key ID and secret as the GitHub repository secrets `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. GitHub encrypts repository secrets and exposes them only to workflow runs.

GitHub OIDC is preferred, but this AWS account requires an account upgrade before identity providers can be activated, so the current setup uses the limited-user fallback above.

After that, pushing to `main` runs CI and then deploys the commit. The deployment builds the Docker image on the instance, recreates the `edupredict-cloud` container, and fails unless `/api/health` reports a loaded model.
