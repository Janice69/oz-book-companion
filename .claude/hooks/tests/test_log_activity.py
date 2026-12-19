"""Tests for log_activity.py, the hook that writes every agent action to logs/agent/.

Run them with:  python3 -m unittest discover -s .claude/hooks/tests -v

Each test feeds the hook a pretend tool call that contains a fake secret, then reads the log
file it wrote and checks the secret is not in it.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "log_activity.py")
FAKE_SECRET = "s3cr3tVALUE0123456789abcdef"


class LogActivityTestCase(unittest.TestCase):
    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        self.project = self._folder.name

    def tearDown(self):
        self._folder.cleanup()

    def log(self, tool_input, tool="Bash"):
        """Run the hook once and return the log line it wrote, as text."""
        event = {"tool_name": tool, "tool_input": tool_input, "session_id": "test", "hook_event_name": "PostToolUse"}
        result = subprocess.run(
            [sys.executable, HOOK], input=json.dumps(event), capture_output=True, text=True,
            env={**os.environ, "CLAUDE_PROJECT_DIR": self.project}, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        files = glob.glob(os.path.join(self.project, "logs", "agent", "*.jsonl"))
        self.assertEqual(len(files), 1)
        with open(files[0], encoding="utf-8") as handle:
            return handle.read().splitlines()[-1]

    def assertSecretHidden(self, command):
        line = self.log({"command": command})
        self.assertNotIn(FAKE_SECRET, line, f"secret leaked from: {command}")
        self.assertIn("REDACTED", line)


class AuthorizationHeaders(LogActivityTestCase):
    def test_bearer_token_in_authorization_header_is_hidden(self):
        # Bug: "Authorization: Bearer" was masked, but the token after it was saved in plain text.
        self.assertSecretHidden(f'curl -H "Authorization: Bearer {FAKE_SECRET}" https://api.example.com')

    def test_other_authorization_schemes_are_hidden(self):
        for header in [
            f"Authorization: Basic {FAKE_SECRET}",
            f"Authorization: token {FAKE_SECRET}",
            f"authorization:bearer {FAKE_SECRET}",
            f"Proxy-Authorization: Bearer {FAKE_SECRET}",
        ]:
            with self.subTest(header=header):
                self.assertSecretHidden(f"curl -H '{header}' https://api.example.com")

    def test_bearer_token_on_its_own_is_hidden(self):
        self.assertSecretHidden(f"http GET example.com 'Bearer {FAKE_SECRET}'")


class OtherSecrets(LogActivityTestCase):
    def test_common_secret_shapes_are_hidden(self):
        for command in [
            f"export API_KEY={FAKE_SECRET}",
            f"export GITHUB_TOKEN={FAKE_SECRET} && gh api user",
            f"mysql --password {FAKE_SECRET}",
            f'echo \'{{"password": "{FAKE_SECRET}"}}\' > body.json',
            f"curl -H 'x-api-key: {FAKE_SECRET}' example.com",
            f"git clone https://user:{FAKE_SECRET}@example.com/repo.git",
        ]:
            with self.subTest(command=command):
                self.assertSecretHidden(command)

    def test_quoted_secret_with_punctuation_is_hidden_whole(self):
        for command in [
            f"mysql --password='abc&{FAKE_SECRET}'",
            f'mysql --password="abc;{FAKE_SECRET} x"',
            f"export SECRET='a,b|{FAKE_SECRET}'",
        ]:
            with self.subTest(command=command):
                self.assertSecretHidden(command)

    def test_every_cookie_in_a_cookie_header_is_hidden(self):
        for header in [f"Cookie: session=abc;other={FAKE_SECRET}", f"Cookie: session=abc; other={FAKE_SECRET}"]:
            with self.subTest(header=header):
                self.assertSecretHidden(f"curl -H '{header}' https://example.com")
        for command in [f"export COOKIE='{FAKE_SECRET}'", f'export SESSION_COOKIE="a {FAKE_SECRET}"']:
            with self.subTest(command=command):
                self.assertSecretHidden(command)

    def test_cookie_given_as_a_command_option_is_hidden(self):
        for command in [
            f"curl --cookie session={FAKE_SECRET} https://example.com",  # gitleaks:allow (fake secret)
            f"curl --cookie 'session={FAKE_SECRET}' https://example.com",  # gitleaks:allow (fake secret)
        ]:
            with self.subTest(command=command):
                self.assertSecretHidden(command)

    def test_user_and_password_option_is_hidden(self):
        for command in [
            f"curl -u admin:{FAKE_SECRET} https://example.com",  # gitleaks:allow (fake secret)
            f"curl --user 'admin:{FAKE_SECRET}' https://example.com",  # gitleaks:allow (fake secret)
        ]:
            with self.subTest(command=command):
                self.assertSecretHidden(command)

    def test_known_token_formats_are_hidden(self):
        for token in ["ghp_" + "a" * 36, "github_pat_" + "b" * 30, "sk-" + "c" * 30, "AKIA" + "D" * 16]:
            with self.subTest(token=token):
                line = self.log({"command": f"deploy {token}"})
                self.assertNotIn(token, line)

    def test_secret_past_the_length_limit_is_not_half_saved(self):
        token = "ghp_" + "e" * 36
        line = self.log({"command": "x" * 290 + " " + token})
        self.assertNotIn(token[:8], line)

    def test_file_paths_are_masked_too(self):
        line = self.log({"file_path": f"/tmp/token={FAKE_SECRET}"}, tool="Read")
        self.assertNotIn(FAKE_SECRET, line)


class OrdinaryActions(LogActivityTestCase):
    def test_git_push_set_upstream_is_not_masked(self):
        self.assertIn("feature/x", self.log({"command": "git push -u origin feature/x"}))

    def test_ordinary_commands_are_logged_as_they_are(self):
        line = json.loads(self.log({"command": "npm run basic-tests"}))
        self.assertEqual(line["command"], "npm run basic-tests")
        self.assertEqual(line["tool"], "Bash")

    def test_broken_input_never_stops_the_agent(self):
        result = subprocess.run([sys.executable, HOOK], input="not json", capture_output=True, text=True,
                                env={**os.environ, "CLAUDE_PROJECT_DIR": self.project}, timeout=30)
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
