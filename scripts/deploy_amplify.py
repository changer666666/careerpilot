#!/usr/bin/env python3
"""Package and optionally deploy the CareerPilot static MVP to an existing manual Amplify app."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("index.html", "styles.css", "app.js")


def package(output):
    subprocess.run(["node", "--check", str(ROOT / "app.js")], check=True)
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in ASSETS:
            archive.write(ROOT / name, arcname=name)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != set(ASSETS):
            raise RuntimeError("Invalid deployment archive")
    return output


def aws(args, *command):
    result = subprocess.run(
        ["aws", "--profile", args.profile, "--region", args.region,
         "--no-cli-pager", "--output", "json", *command],
        check=True, text=True, stdout=subprocess.PIPE,
    )
    return json.loads(result.stdout)


def deploy(args):
    if not re.fullmatch(r"\d{12}", args.expected_account):
        raise ValueError("Expected account must be a 12-digit AWS account ID")
    account = aws(args, "sts", "get-caller-identity")["Account"]
    if account != args.expected_account:
        raise RuntimeError("AWS CLI is authenticated to a different account; stopped")
    app = aws(args, "amplify", "get-app", "--app-id", args.app_id)["app"]
    if app.get("repository"):
        raise RuntimeError("Repository-connected app detected. Use its Git-based CI/CD instead.")
    if app.get("platform") != "WEB":
        raise RuntimeError("Expected a static Amplify WEB application")
    target = ("--app-id", args.app_id, "--branch-name", args.branch)
    aws(args, "amplify", "get-branch", *target)
    print(f"Target: {app['name']} / {args.branch} in {args.region}, account ending {account[-4:]}")
    if not args.yes:
        response = input("Create a deployment job on this existing AWS application? Usage charges may apply. [y/N] ")
        if response.strip().lower() != "y":
            print("Cancelled; no deployment created.")
            return
    archive = package(args.output)
    deployment = aws(args, "amplify", "create-deployment", *target)
    job_id = deployment["jobId"]
    print(f"Deployment job: {job_id}")
    upload_url = deployment["zipUploadUrl"]
    if urllib.parse.urlparse(upload_url).scheme != "https":
        raise RuntimeError("Expected a secure HTTPS upload URL")
    # Keep the temporary upload credential out of logs and command-line arguments.
    request = urllib.request.Request(upload_url, data=archive.read_bytes(), method="PUT")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError(f"Upload rejected with HTTP {response.status}")
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Upload rejected with HTTP {error.code}") from None
    except urllib.error.URLError:
        raise RuntimeError("Could not upload the artifact; check network access") from None
    aws(args, "amplify", "start-deployment", *target, "--job-id", job_id)
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        summary = aws(args, "amplify", "get-job", *target, "--job-id", job_id)["job"]["summary"]
        status = summary["status"]
        print(f"Job {job_id}: {status}")
        if status == "SUCCEED":
            print(f"Deployment succeeded. URL: https://{args.branch}.{app['defaultDomain']}")
            return
        if status in ("FAILED", "CANCELLED"):
            raise RuntimeError(f"Deployment ended in {status}")
        time.sleep(10)
    raise RuntimeError(f"Timed out waiting for job {job_id}; check the existing job before retrying")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("package", help="Build a ZIP locally; no AWS calls")
    build.add_argument("--output", type=Path, default=ROOT / "dist/careerpilot.zip")
    run = sub.add_parser("deploy", help="Deploy to an existing manually deployed Amplify app")
    run.add_argument("--profile", required=True)
    run.add_argument("--region", required=True)
    run.add_argument("--expected-account", required=True)
    run.add_argument("--app-id", required=True)
    run.add_argument("--branch", required=True)
    run.add_argument("--output", type=Path, default=ROOT / "dist/careerpilot.zip")
    run.add_argument("--yes", action="store_true", help="Explicitly authorize this deployment job")
    args = parser.parse_args()
    try:
        if args.command == "package":
            print(package(args.output))
        else:
            deploy(args)
    except (RuntimeError, KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
