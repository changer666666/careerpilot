# CareerPilot
A lightweight, AI-ready career workspace for technology professionals.

## MVP (v0.1)
- Track job applications in list and pipeline-board views.
- Manage action items and follow-up dates.
- Compare job descriptions to skills with a local keyword-coverage heuristic.
- Create editable recruiter outreach drafts using local templates.
- Export and import local workspace backups.

This version has no backend, account login, cross-device synchronization, email integration, or model API. The sample workspace is illustrative; records are stored in the current browser. Do not put personal data, credentials, or API keys in this public repository.

## Local development
No dependencies required.

```sh
node --check app.js
python3 -m http.server 8080
```

Open http://localhost:8080.

## AWS Amplify Hosting
The root `amplify.yml` defines a dependency-free static build and publishes only the three required website files from `dist/`.

1. In the AWS Amplify Hosting console, create an application from GitHub.
2. Authorize access only to this repository when prompted.
3. Select `main` as the initial branch.
4. Confirm the checked-in `amplify.yml` build settings.
5. Review the account plan, usage limits and expected costs before creating resources.
6. Deploy and verify the generated HTTPS URL. Restrict the development branch in Hosting access control if the preview should not be public.

Official reference: https://docs.aws.amazon.com/amplify/hosting/userguide/build-settings.html

## Manual deployment fallback (AWS CLI)

Create a ZIP locally without contacting AWS:

```sh
python3 scripts/deploy_amplify.py package
python3 -m unittest discover -s scripts -v
```

The manual path is for an existing, non-Git-connected Amplify WEB application and branch. It is not a way to bypass account authentication, project permissions or region restrictions. First sign in with an authorized temporary-credential AWS CLI profile (AWS CLI v2 supports `aws login` for eligible accounts), confirm the target AWS account and Region, and verify an existing app and branch. Do not create a second app if one already exists.

```sh
aws --profile careerpilot --region <project-region> sts get-caller-identity
aws --profile careerpilot --region <project-region> amplify list-apps
python3 scripts/deploy_amplify.py deploy \
  --profile careerpilot --region <project-region> \
  --expected-account <12-digit-account-id> \
  --app-id <amplify-app-id> --branch <existing-branch>
```

The script checks the account, app and branch before explicitly prompting for deployment. An actual deployment may incur usage charges. It does not create or delete apps, grant permissions, print presigned upload credentials, or modify account settings. It only packages and deploys the three frontend assets. The AWS operations are mocked in the included unit tests; the actual AWS deployment must be verified after authentication.

Official reference: https://docs.aws.amazon.com/cli/latest/reference/amplify/create-deployment.html

## Roadmap
- Authentication and user-scoped cloud storage (Cognito, API Gateway, Lambda, DynamoDB).
- Resume uploads with authenticated, scoped S3 access.
- LLM-powered job matching and outreach; server-side secrets and usage limits.
- Scheduled job checks, follow-ups, and email ingestion with explicit user authorization.
- Repeatable infrastructure deployment, observability, budgets, and a separate production environment.
