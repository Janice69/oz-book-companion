"""Tests for the auto-merge gate's rules (no network: only the decision functions).

Run them with:  python3 -m unittest discover -s .github/scripts/tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from automerge_gate import checks_verdict, decide, extra_patterns, sensitive_reasons  # noqa: E402


def changed(filename, patch="", status="modified", previous=None):
    item = {"filename": filename, "status": status, "patch": patch}
    if previous:
        item["previous_filename"] = previous
    return item


def run(name, conclusion="success", status="completed", run_id=1):
    return {"name": name, "status": status, "conclusion": conclusion, "id": run_id}


GREEN = [run("checks"), run("review")]


def pr(author="claude[bot]", labels=(), base="main", draft=False, mergeable=True):
    return {"number": 7, "state": "open", "draft": draft, "mergeable": mergeable,
            "user": {"login": author}, "base": {"ref": base}, "labels": [{"name": n} for n in labels]}


def decision(the_pr, files, runs=GREEN):
    return decide(the_pr, files, runs, agent_authors={"claude[bot]"}, required=["checks", "review"],
                  default_branch="main", ignore={"gate"})


class SensitiveChanges(unittest.TestCase):
    """Anything on the "ask the owner first" list is held for Janice."""

    def test_sensitive_paths_need_the_owner(self):
        for path in [
            ".github/scripts/automerge_gate.py", ".github/scripts/tests/test_automerge_gate.py",
            ".github/workflows/agent-automerge.yml", ".github/workflows/claude.yml",
            ".github/workflows/claude-review.yml", ".github/workflows/claude-code-review.yml",
            ".github/workflows/deploy.yml", ".github/workflows/deploy-demo.yml",
            ".claude/hooks/guard.py", ".claude/settings.json",
            ".env.example", "certs/server.pem",
            "src/auth/login.ts", "server/routes/permissions.js", "app/session.py", "lib/secrets/vault.ts",
            "Dockerfile", "docker-compose.yml", "Caddyfile", "vercel.json", "wrangler.toml", "infra/main.tf",
            "deploy/run.sh", "go.mod",
        ]:
            with self.subTest(path=path):
                self.assertTrue(sensitive_reasons([changed(path)]), f"{path} should need approval")

    def test_everyday_changes_do_not(self):
        for path in ["src/components/Button.tsx", "README.md", "docs/user-guide.md", "tests/test_app.py",
                     "static/style.css", "pnpm-lock.yaml", "docs/deploy.md", "src/authorship.ts",
                     # Routine, decided 19 Dec 2026: these merge once CI and the AI review pass.
                     "CLAUDE.md", "spec/AGENTS.md", ".claude/commands/review.md", ".claude/skills/tdd/SKILL.md",
                     ".github/workflows/ci.yml", ".github/ISSUE_TEMPLATE/bug.yml", "LICENSE",
                     "db/migrations/002_add.sql", "prisma/schema.prisma", "package.json", "requirements.txt"]:
            with self.subTest(path=path):
                self.assertEqual(sensitive_reasons([changed(path)]), [], f"{path} should not need approval")

    def test_workflow_tweak_merges_but_secrets_or_permissions_wait(self):
        tweak = "@@ -1 +1 @@\n-        run: pnpm lint\n+        run: pnpm lint --max-warnings 0"
        self.assertEqual(sensitive_reasons([changed(".github/workflows/ci.yml", patch=tweak)]), [])
        for line in ["        env:\n          TOKEN: ${{ secrets.NPM_TOKEN }}", "permissions:", "      contents: write",
                     "permissions: write-all", "on: pull_request_target", "      id-token: write"]:
            with self.subTest(line=line):
                patch = "@@ -1 +1,2 @@\n" + "\n".join("+" + part for part in line.split("\n"))
                self.assertTrue(sensitive_reasons([changed(".github/workflows/ci.yml", patch=patch)]))

    def test_workflow_without_a_diff_waits(self):
        item = changed(".github/workflows/ci.yml")
        item["patch"] = None
        self.assertTrue(sensitive_reasons([item]))

    def test_minor_and_patch_dependency_bumps_merge(self):
        npm = '@@ -1,2 +1,2 @@\n-    "react": "^19.1.0",\n+    "react": "^19.2.3",\n-  "version": "1.0.0",\n+  "version": "2.0.0",'
        pip = "@@ -1 +1 @@\n-fastapi==0.115.0\n+fastapi==0.115.6"
        toml = '@@ -1 +1 @@\n-  "httpx>=1.2",\n+  "httpx>=1.4",'
        self.assertEqual(sensitive_reasons([changed("client/package.json", patch=npm),
                                            changed("requirements.txt", patch=pip),
                                            changed("pyproject.toml", patch=toml)]), [])

    def test_major_upgrades_wait(self):
        for path, patch in [
            ("package.json", '@@ -1 +1 @@\n-    "next": "^15.3.0",\n+    "next": "^16.0.0",'),
            ("package.json", '@@ -1 +1 @@\n-    "zod": "~0.3.1",\n+    "zod": "~0.4.0",'),
            ("requirements.txt", "@@ -1 +1 @@\n-fastapi==0.115.0\n+fastapi==0.116.0"),
            ("requirements.txt", "@@ -1 +1 @@\n-torch==2.5.1\n+torch==3.0.0"),
            ("pyproject.toml", '@@ -1 +1 @@\n-fastapi = "^0.110"\n+fastapi = "^1.0"'),
        ]:
            with self.subTest(patch=patch):
                self.assertIn("major", sensitive_reasons([changed(path, patch=patch)])[0][1])

    def test_new_dependencies_wait(self):
        for path, patch in [
            ("package.json", '@@ -1 +1,2 @@\n     "react": "^19.1.0",\n+    "left-pad": "^1.3.0",'),
            ("requirements.txt", "@@ -1 +1,2 @@\n fastapi==0.115.0\n+requests"),
            ("pyproject.toml", '@@ -1 +1,2 @@\n   "fastapi>=0.115",\n+  "boto3>=1.35",'),
        ]:
            with self.subTest(patch=patch):
                self.assertIn("new dependency", sensitive_reasons([changed(path, patch=patch)])[0][1])

    def test_other_package_json_edits_merge(self):
        patch = '@@ -1 +1 @@\n-    "dev": "vite",\n+    "dev": "vite --host",'
        self.assertEqual(sensitive_reasons([changed("package.json", patch=patch)]), [])

    def test_deleting_a_repo_or_changing_visibility_waits(self):
        for line in ["gh repo delete Janice69/pingly --yes", "gh repo edit --visibility public",
                     'body = {"visibility": "public"}', "curl -X DELETE https://api.github.com/repos/a/b"]:
            with self.subTest(line=line):
                self.assertTrue(sensitive_reasons([changed("scripts/tidy.sh", patch=f"@@ -1 +1 @@\n+{line}")]))

    def test_renaming_a_sensitive_file_away_still_needs_the_owner(self):
        self.assertTrue(sensitive_reasons([changed("notes/old-guard.py", previous=".claude/hooks/guard.py",
                                                   status="renamed")]))

    def test_code_that_deletes_data_needs_the_owner(self):
        for line in ["DROP TABLE users;", "db.exec('truncate table events')", 'sql = "DELETE FROM orders"']:
            with self.subTest(line=line):
                self.assertTrue(sensitive_reasons([changed("src/cleanup.ts", patch=f"@@ -1 +1 @@\n+{line}")]))

    def test_data_deletion_split_over_lines_needs_the_owner(self):
        patch = '@@ -1,0 +1,3 @@\n+query = """\n+DELETE\n+FROM users"""'
        self.assertTrue(sensitive_reasons([changed("src/cleanup.py", patch=patch)]))

    def test_removed_lines_about_deleting_data_are_fine(self):
        self.assertEqual(sensitive_reasons([changed("src/cleanup.ts", patch="@@ -1 +1 @@\n-DROP TABLE users;")]), [])

    def test_repo_specific_paths_need_the_owner(self):
        extra = extra_patterns("^server/src/middleware\\.ts$,\n ^server/src/passwords\\.ts$ ")
        self.assertEqual(len(extra), 2)
        for path in ["server/src/middleware.ts", "server/src/passwords.ts"]:
            with self.subTest(path=path):
                self.assertEqual(sensitive_reasons([changed(path)]), [], "not sensitive without the repo's list")
                self.assertTrue(sensitive_reasons([changed(path)], extra), f"{path} should need approval")
        self.assertEqual(sensitive_reasons([changed("server/src/routes.ts")], extra), [])

    def test_repo_specific_paths_hold_the_pr(self):
        action, _ = decide(pr(), [changed("server/src/passwords.ts")], GREEN, agent_authors={"claude[bot]"},
                           required=["checks", "review"], default_branch="main",
                           extra=extra_patterns("^server/src/passwords\\.ts$"))
        self.assertEqual(action, "hold")

    def test_no_repo_specific_list_is_fine(self):
        self.assertEqual(extra_patterns(""), [])
        self.assertEqual(extra_patterns(None), [])


class Checks(unittest.TestCase):
    def test_all_green_passes(self):
        self.assertEqual(checks_verdict(GREEN, ["checks", "review"]), ("pass", ""))

    def test_waits_for_running_or_missing_checks(self):
        self.assertEqual(checks_verdict([run("checks"), run("review", None, "in_progress")], ["checks", "review"])[0], "wait")
        self.assertEqual(checks_verdict([run("checks")], ["checks", "review"])[0], "wait")

    def test_any_failure_fails(self):
        self.assertEqual(checks_verdict([run("checks"), run("review", "failure")], ["checks", "review"])[0], "fail")
        self.assertEqual(checks_verdict(GREEN + [run("lint", "failure")], ["checks", "review"])[0], "fail")

    def test_required_check_must_succeed_not_just_be_skipped(self):
        self.assertEqual(checks_verdict([run("checks"), run("review", "skipped")], ["checks", "review"])[0], "fail")

    def test_newest_run_of_a_check_counts(self):
        runs = [run("checks"), run("review", "failure", run_id=1), run("review", "success", run_id=2)]
        self.assertEqual(checks_verdict(runs, ["checks", "review"])[0], "pass")

    def test_the_gate_ignores_itself(self):
        self.assertEqual(checks_verdict(GREEN + [run("gate", None, "in_progress")], ["checks", "review"], {"gate"})[0], "pass")


class Decide(unittest.TestCase):
    def test_agent_pr_with_green_checks_and_everyday_changes_merges(self):
        self.assertEqual(decision(pr(), [changed("src/app.ts")])[0], "merge")

    def test_sensitive_change_is_held_for_the_owner(self):
        action, reasons = decision(pr(), [changed("src/app.ts"), changed(".claude/hooks/guard.py")])
        self.assertEqual(action, "hold")
        self.assertEqual(reasons[0][0], ".claude/hooks/guard.py")

    def test_needs_approval_label_stops_the_merge(self):
        self.assertEqual(decision(pr(labels=["needs-approval"]), [changed("src/app.ts")])[0], "skip")

    def test_only_agent_prs_merge_by_themselves(self):
        self.assertEqual(decision(pr(author="Janice69"), [changed("src/app.ts")])[0], "skip")
        self.assertEqual(decision(pr(author="someone-else"), [changed("src/app.ts")])[0], "skip")

    def test_drafts_conflicts_and_other_bases_do_not_merge(self):
        self.assertEqual(decision(pr(draft=True), [changed("src/app.ts")])[0], "skip")
        self.assertEqual(decision(pr(mergeable=False), [changed("src/app.ts")])[0], "skip")
        self.assertEqual(decision(pr(base="release"), [changed("src/app.ts")])[0], "skip")

    def test_failed_or_unfinished_checks_do_not_merge(self):
        self.assertEqual(decision(pr(), [changed("src/app.ts")], [run("checks"), run("review", "failure")])[0], "skip")
        self.assertEqual(decision(pr(), [changed("src/app.ts")], [run("checks")])[0], "skip")


if __name__ == "__main__":
    unittest.main()
