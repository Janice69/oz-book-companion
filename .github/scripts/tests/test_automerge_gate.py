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
            ".github/workflows/ci.yml", ".github/scripts/automerge_gate.py",
            ".claude/hooks/guard.py", ".claude/settings.json", "CLAUDE.md", "spec/AGENTS.md",
            ".env.example", "certs/server.pem",
            "src/auth/login.ts", "server/routes/permissions.js", "app/session.py", "lib/secrets/vault.ts",
            "Dockerfile", "docker-compose.yml", "Caddyfile", "vercel.json", "wrangler.toml", "infra/main.tf",
            "deploy/run.sh", "prisma/schema.prisma", "db/migrations/002_add.sql",
            "package.json", "server/package.json", "requirements.txt", "pyproject.toml",
            "LICENSE",
        ]:
            with self.subTest(path=path):
                self.assertTrue(sensitive_reasons([changed(path)]), f"{path} should need approval")

    def test_everyday_changes_do_not(self):
        for path in ["src/components/Button.tsx", "README.md", "docs/user-guide.md", "tests/test_app.py",
                     "static/style.css", "pnpm-lock.yaml", "docs/deploy.md", "src/authorship.ts"]:
            with self.subTest(path=path):
                self.assertEqual(sensitive_reasons([changed(path)]), [], f"{path} should not need approval")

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
        extra = extra_patterns("^server/src/(middleware|passwords)\\.ts$,\n ^server/src/(db|migrate)\\.ts$ ")
        self.assertEqual(len(extra), 2)
        for path in ["server/src/middleware.ts", "server/src/passwords.ts", "server/src/db.ts", "server/src/migrate.ts"]:
            with self.subTest(path=path):
                self.assertEqual(sensitive_reasons([changed(path)]), [], "not sensitive without the repo's list")
                self.assertTrue(sensitive_reasons([changed(path)], extra), f"{path} should need approval")
        self.assertEqual(sensitive_reasons([changed("server/src/routes.ts")], extra), [])

    def test_repo_specific_paths_hold_the_pr(self):
        action, _ = decide(pr(), [changed("server/src/db.ts")], GREEN, agent_authors={"claude[bot]"},
                           required=["checks", "review"], default_branch="main",
                           extra=extra_patterns("^server/src/db\\.ts$"))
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
        action, reasons = decision(pr(), [changed("src/app.ts"), changed(".github/workflows/ci.yml")])
        self.assertEqual(action, "hold")
        self.assertEqual(reasons[0][0], ".github/workflows/ci.yml")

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
