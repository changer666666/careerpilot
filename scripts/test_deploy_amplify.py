"""Offline tests for the manual Amplify deployment fallback."""
import argparse
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import deploy_amplify as deploy


class DeploymentTests(unittest.TestCase):
    def make_args(self, directory):
        return argparse.Namespace(
            profile="test", region="us-east-2",
            expected_account="111122223333", app_id="dtest", branch="dev",
            yes=True, output=Path(directory) / "deployment.zip",
        )

    def test_wrong_account_stops_before_amplify(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(deploy, "aws", return_value={"Account": "999999999999"}) as call:
                with self.assertRaisesRegex(RuntimeError, "different account"):
                    deploy.deploy(self.make_args(directory))
                self.assertEqual(call.call_count, 1)

    def test_repository_connected_app_stops(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(deploy, "aws", side_effect=[
                {"Account": "111122223333"},
                {"app": {"repository": "https://example.com/repo", "platform": "WEB"}},
            ]) as call:
                with self.assertRaisesRegex(RuntimeError, "Repository-connected"):
                    deploy.deploy(self.make_args(directory))
                self.assertEqual(call.call_count, 2)

    def test_manual_deployment_sequence(self):
        with tempfile.TemporaryDirectory() as directory:
            args = self.make_args(directory)
            with patch.object(deploy, "aws", side_effect=[
                {"Account": "111122223333"},
                {"app": {"repository": "", "platform": "WEB", "name": "Test", "defaultDomain": "dtest.amplifyapp.com"}},
                {"branch": {"branchName": "dev"}},
                {"jobId": "1", "zipUploadUrl": "https://example.com/upload"},
                {"jobSummary": {"status": "RUNNING"}},
                {"job": {"summary": {"status": "SUCCEED"}}},
            ]) as cli, patch.object(deploy.urllib.request, "urlopen") as upload, contextlib.redirect_stdout(io.StringIO()) as output:
                upload.return_value.__enter__.return_value.status = 200
                deploy.deploy(args)
                self.assertEqual(cli.call_count, 6)
                self.assertEqual(upload.call_args.args[0].get_method(), "PUT")
                self.assertTrue(args.output.exists())
                self.assertIn("https://dev.dtest.amplifyapp.com", output.getvalue())
                self.assertNotIn("https://example.com/upload", output.getvalue())


if __name__ == "__main__":
    unittest.main()
