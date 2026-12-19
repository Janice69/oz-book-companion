#!/usr/bin/env python3
"""Auto-merge gate for agent pull requests.

Run by .github/workflows/agent-automerge.yml after CI or the Claude review finishes.
It merges a pull request on its own only when ALL of these are true:

  1. The agent opened it (author is in AGENT_AUTHORS, default "claude[bot]").
  2. It is open, not a draft, targets the default branch and has no merge conflict.
  3. Every check on its latest commit passed, including REQUIRED_CHECKS
     (CI "checks" and the Claude "review", which only passes when the AI reviewer says "pass").
  4. It has no `needs-approval` label.
  5. It changes nothing on the "ask the owner first" list (see SENSITIVE_PATHS below).

If 5 fails, it adds the `needs-approval` label, assigns the owner and says why in a comment.
The owner then reviews and merges it by hand. Everything else just waits (nothing is merged).

Plain Python, no packages to install. The rule functions are tested in tests/.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

NEEDS_APPROVAL = "needs-approval"
COMMENT_MARKER = "<!-- agent-automerge -->"

# (pattern on the file path, why the owner must approve). First match wins per file.
SENSITIVE_PATHS = [
    (r"^\.github/", "changes GitHub automation (workflows, CI, who can do what)"),
    (r"^\.claude/|(^|/)(CLAUDE|AGENTS)\.md$", "changes the agent's rules or safety guardrails"),
    (r"(^|/)\.env[^/]*$|\.(pem|key)$", "touches secrets or settings"),
    (r"(^|/)(auth|authn|authz|login|logout|session|sessions|permission|permissions|rbac|acl|"
     r"secret|secrets|credential|credentials|oauth|jwt)([/._-]|$)",
     "touches sign-in, permissions or secrets handling"),
    (r"(^|/)(Dockerfile[^/]*|docker-compose[^/]*\.ya?ml|compose[^/]*\.ya?ml|Caddyfile|Procfile|"
     r"vercel\.json|netlify\.toml|wrangler\.toml|fly\.toml|render\.yaml|app\.yaml)$|"
     r"\.tf$|(^|/)(infra|deploy|deployment|k8s|helm|terraform)/",
     "changes deployment, hosting or infrastructure"),
    (r"(^|/)(migrations?|prisma)/|\.sql$", "changes the database structure"),
    (r"(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml|Pipfile|go\.mod|Cargo\.toml|Gemfile)$",
     "adds, removes or upgrades dependencies"),
    (r"(^|/)(LICENSE|LICENCE)[^/]*$", "changes the licence"),
]

# Added lines that delete data. Checked in every file's diff.
DATA_DELETION = re.compile(r"(?i)\b(drop\s+(table|database|schema|column)\b|truncate\s+(table\s+)?\w+|delete\s+from\b)")

PASSING = {"success", "neutral", "skipped"}


EXTRA_REASON = "is on this repo's own ask-the-owner list (EXTRA_SENSITIVE_PATHS)"


def extra_patterns(text):
    """Parse EXTRA_SENSITIVE_PATHS: comma- or newline-separated regexes on the file path."""
    return [(p.strip(), EXTRA_REASON) for p in re.split(r"[,\n]", text or "") if p.strip()]


def sensitive_reasons(files, extra=()):
    """Return [(path, reason)] for every changed file the owner must approve.

    `files` is GitHub's "list pull request files" answer: dicts with filename, status, patch.
    A renamed file is checked under both its old and new name. `extra` adds this repo's own
    (pattern, reason) pairs, e.g. its sign-in code or database setup.
    """
    patterns = SENSITIVE_PATHS + list(extra)
    reasons = []
    for changed in files:
        paths = [changed.get("filename", "")]
        if changed.get("previous_filename"):
            paths.append(changed["previous_filename"])
        found = None
        for path in paths:
            for pattern, why in patterns:
                if re.search(pattern, path):
                    found = why
                    break
            if found:
                break
        if not found:
            # Join the added lines, so a statement split over lines ("DELETE\nFROM users") is caught.
            added = "\n".join(line[1:] for line in (changed.get("patch") or "").splitlines()
                              if line.startswith("+") and not line.startswith("+++"))
            if DATA_DELETION.search(added):
                found = "deletes data (DROP / TRUNCATE / DELETE FROM)"
        if found:
            reasons.append((paths[0], found))
    return reasons


def checks_verdict(check_runs, required, ignore=()):
    """Decide from the check runs on the PR's latest commit.

    Returns ("pass", "") when every check finished and passed and each required check ran,
    ("wait", why) while something is still running or missing, ("fail", why) if one failed.
    When a check ran more than once, only its newest run counts.
    """
    latest = {}
    for run in check_runs:
        name = run.get("name", "")
        if name in ignore:
            continue
        if name not in latest or run.get("id", 0) > latest[name].get("id", 0):
            latest[name] = run
    for name, run in sorted(latest.items()):
        if run.get("status") != "completed":
            return "wait", f"'{name}' is still running"
        if run.get("conclusion") not in PASSING:
            return "fail", f"'{name}' finished as {run.get('conclusion')}"
    for name in required:
        if name not in latest:
            return "wait", f"'{name}' has not run yet"
        if latest[name].get("conclusion") != "success":
            return "fail", f"'{name}' did not pass"
    return "pass", ""


def decide(pr, files, check_runs, *, agent_authors, required, default_branch, ignore=(), extra=()):
    """Return (action, detail). action is merge, hold (needs the owner), or skip (do nothing yet)."""
    if pr.get("user", {}).get("login") not in agent_authors:
        return "skip", "not opened by the agent: the owner merges it"
    if pr.get("state") != "open" or pr.get("draft"):
        return "skip", "closed or draft"
    if pr.get("base", {}).get("ref") != default_branch:
        return "skip", f"targets {pr.get('base', {}).get('ref')}, not {default_branch}"
    reasons = sensitive_reasons(files, extra)
    if reasons:
        return "hold", reasons
    if NEEDS_APPROVAL in {label.get("name") for label in pr.get("labels", [])}:
        return "skip", f"has the {NEEDS_APPROVAL} label"
    if pr.get("mergeable") is False:
        return "skip", "has a merge conflict"
    state, why = checks_verdict(check_runs, required, ignore)
    if state != "pass":
        return "skip", why
    return "merge", ""


# ---------- GitHub API (only used when run for real) ----------

def api(method, path, body=None):
    request = urllib.request.Request(
        f"https://api.github.com{path}", method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                 "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(request, timeout=30) as response:
        text = response.read().decode()
        return json.loads(text) if text else None


def paged(path):
    items, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        batch = api("GET", f"{path}{sep}per_page=100&page={page}")
        batch = batch.get("check_runs", []) if isinstance(batch, dict) else batch
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def hold(repo, pr, reasons, owner):
    number = pr["number"]
    api("POST", f"/repos/{repo}/issues/{number}/labels", {"labels": [NEEDS_APPROVAL]})
    try:
        api("POST", f"/repos/{repo}/issues/{number}/assignees", {"assignees": [owner]})
    except urllib.error.HTTPError:
        pass
    comments = paged(f"/repos/{repo}/issues/{number}/comments")
    if any(COMMENT_MARKER in (c.get("body") or "") for c in comments):
        return
    lines = "\n".join(f"- `{path}`: {why}" for path, why in reasons)
    api("POST", f"/repos/{repo}/issues/{number}/comments", {"body": (
        f"{COMMENT_MARKER}\n**Waiting for @{owner}'s approval.** This pull request changes something "
        f"on the \"ask the owner first\" list, so it will not merge by itself:\n\n{lines}\n\n"
        "Review it and merge it yourself if it looks right.")})


def main():
    repo, sha = os.environ["REPO"], os.environ["HEAD_SHA"]
    owner = repo.split("/")[0]
    agent_authors = {a.strip() for a in os.environ.get("AGENT_AUTHORS", "claude[bot]").split(",") if a.strip()}
    required = [c.strip() for c in os.environ.get("REQUIRED_CHECKS", "checks,review").split(",") if c.strip()]
    ignore = {c.strip() for c in os.environ.get("IGNORE_CHECKS", "gate").split(",") if c.strip()}
    extra = extra_patterns(os.environ.get("EXTRA_SENSITIVE_PATHS", ""))
    default_branch = api("GET", f"/repos/{repo}")["default_branch"]

    for listed in api("GET", f"/repos/{repo}/commits/{sha}/pulls"):
        # Read the checks first, then the PR: the review adds `needs-approval` before its check
        # finishes, so a finished review check means the label (if any) is already on the PR.
        runs = paged(f"/repos/{repo}/commits/{sha}/check-runs")
        pr = api("GET", f"/repos/{repo}/pulls/{listed['number']}")
        if pr["head"]["sha"] != sha:
            print(f"PR #{pr['number']}: newer commit pushed since; its own run decides.")
            continue
        files = paged(f"/repos/{repo}/pulls/{pr['number']}/files")
        action, detail = decide(pr, files, runs, agent_authors=agent_authors, required=required,
                                default_branch=default_branch, ignore=ignore, extra=extra)
        print(f"PR #{pr['number']}: {action} {detail}")
        if action == "hold":
            hold(repo, pr, detail, owner)
        elif action == "merge":
            try:
                # `sha` makes GitHub refuse if anything was pushed after the checks ran.
                api("PUT", f"/repos/{repo}/pulls/{pr['number']}/merge", {"merge_method": "squash", "sha": sha})
            except urllib.error.HTTPError as error:  # e.g. the other gate run merged it a moment ago
                print(f"PR #{pr['number']}: not merged ({error.code}): {error.read().decode()[:300]}")
                continue
            for workflow in filter(None, (w.strip() for w in os.environ.get("AFTER_MERGE_WORKFLOWS", "").split(","))):
                # A merge made by this workflow doesn't start "on: push" workflows, so start them here.
                api("POST", f"/repos/{repo}/actions/workflows/{workflow}/dispatches", {"ref": default_branch})
    return 0


if __name__ == "__main__":
    sys.exit(main())
