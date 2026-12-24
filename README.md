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

## Roadmap
- Authentication and user-scoped cloud storage (Cognito, API Gateway, Lambda, DynamoDB).
- Resume uploads with authenticated, scoped S3 access.
- LLM-powered job matching and outreach; server-side secrets and usage limits.
- Scheduled job checks, follow-ups, and email ingestion with explicit user authorization.
- Repeatable infrastructure deployment, observability, budgets, and a separate production environment.
