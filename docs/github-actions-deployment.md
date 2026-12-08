# GitHub Actions deployment

EduPredict Cloud uses one pipeline workflow:

- `ci.yml` runs backend tests and the production frontend build on pushes and pull requests to `main`. On a push to `main`, the deployment job runs only after both checks pass and sends the deployment script to EC2 through AWS Systems Manager.

## Required AWS setup

1. Attach an EC2 instance profile containing `AmazonSSMManagedInstanceCore` to instance `i-010b5db323d521086` in `eu-north-1`.
2. Ensure the instance is shown as **Online** in Systems Manager > Fleet Manager. It needs outbound HTTPS access to the SSM endpoints.
3. Create an IAM role for GitHub Actions with a trust policy restricted to this repository's GitHub OIDC provider and the `main` branch. Grant only:

   - `ssm:SendCommand`
   - `ssm:GetCommandInvocation`
   - `ssm:DescribeInstanceInformation`

   Restrict `ssm:SendCommand` to the EC2 instance ARN where practical.

4. Add the resulting role ARN as the GitHub repository secret `AWS_DEPLOY_ROLE_ARN`.

After that, pushing to `main` runs CI and then deploys the commit. The deployment builds the Docker image on the instance, recreates the `edupredict-cloud` container, and fails unless `/api/health` reports a loaded model.
