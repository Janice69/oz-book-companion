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

# Only CRITICAL changes wait for the owner (decided 19 Dec 2026): secrets, sign-in and permissions;
# the safety guardrails themselves; deleting data or repos; production hosting; repo visibility;
# new dependencies and major upgrades. Everything else merges once CI and the AI review pass.
# Spending money can't be read from a diff: the AI review flags it ("needs_owner").

# (pattern on the file path, why the owner must approve). First match wins per file.
SENSITIVE_PATHS = [
    (r"^\.claude/(hooks/|settings[^/]*\.json$)|^\.github/scripts/(automerge_gate\.py$|tests/)|"
     r"^\.github/workflows/(agent-automerge|claude|claude-review|claude-code-review)\.ya?ml$|"
     r"^\.github/CODEOWNERS$|(^|/)\.gitleaks[^/]*$",
     "changes the safety guardrails (hooks, auto-merge, the agent and review workflows)"),
    (r"(^|/)\.env[^/]*$|\.(pem|key)$", "touches secrets or settings"),
    (r"(^|/)(auth|authn|authz|login|logout|session|sessions|permission|permissions|rbac|acl|"
     r"secret|secrets|credential|credentials|oauth|jwt)([/._-]|$)",
     "touches sign-in, permissions or secrets handling"),
    (r"(^|/)(Dockerfile[^/]*|docker-compose[^/]*\.ya?ml|compose[^/]*\.ya?ml|Caddyfile|Procfile|"
     r"vercel\.json|netlify\.toml|wrangler\.toml|fly\.toml|render\.yaml|app\.yaml)$|"
     r"\.tf$|(^|/)(infra|deploy|deployment|k8s|helm|terraform)/|"
     r"^\.github/workflows/[^/]*(deploy|release|publish)[^/]*\.ya?ml$",
     "changes production deployment or hosting"),
    (r"(^|/)(Pipfile|go\.mod|Cargo\.toml|Gemfile)$", "changes dependencies"),
]

# Added lines anywhere that delete data, delete a repo or change who can see it.
DANGEROUS_LINES = [
    (re.compile(r"(?i)\b(drop\s+(table|database|schema|column)\b|truncate\s+(table\s+)?\w+|delete\s+from\b)"),
     "deletes data (DROP / TRUNCATE / DELETE FROM)"),
    (re.compile(r'(?i)\bgh\s+repo\s+(delete|archive)\b|-X\s*DELETE\s+\S*repos/|--visibility\b|"visibility"\s*:'),
     "deletes a repository or changes who can see it"),
]
DATA_DELETION = DANGEROUS_LINES[0][0]

# Added lines in other workflow files that hand out secrets or more permissions.
WORKFLOW_FILE = re.compile(r"^\.github/workflows/")
WORKFLOW_RISK = re.compile(r"(?im)\$\{\{\s*secrets\.|^\s*permissions\s*:|:\s*write\b|write-all|"
                           r"pull_request_target|id-token")

# Dependency files read line by line: version bumps inside the same major version merge,
# a new package or a major upgrade waits.
DEPENDENCY_FILES = [(re.compile(r"(^|/)package\.json$"), "npm"),
                    (re.compile(r"(^|/)requirements[^/]*\.txt$"), "requirements"),
                    (re.compile(r"(^|/)pyproject\.toml$"), "pyproject")]
VERSION = r"(?:[=<>~!]=?=?\s*v?([0-9][^\",;\s]*))?"
LINE_FORMS = {
    # "react": "^19.1.0"   (keys that aren't packages, like "version" or "scripts" entries, don't match)
    "npm": [re.compile(r'^\s*"(@?[^"]+)"\s*:\s*"(?:npm:@?[^@"]+@)?[\^~>=<v ]*(\d[^"]*)"')],
    # fastapi==0.115.0
    "requirements": [re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9_.\-]*)(?:\[[^\]]*\])?\s*" + VERSION)],
    # "fastapi>=0.115"  or  fastapi = "^0.115"
    "pyproject": [re.compile(r'^\s*"([A-Za-z0-9][A-Za-z0-9_.\-]*)(?:\[[^\]]*\])?\s*' + VERSION),
                  re.compile(r'^\s*([A-Za-z0-9][A-Za-z0-9_.\-]*)\s*=\s*"[\^~>=<]*(\d[^"]*)"')],
}
NOT_PACKAGES = {"version", "requires-python"}

PASSING = {"success", "neutral", "skipped"}


EXTRA_REASON = "is on this repo's own ask-the-owner list (EXTRA_SENSITIVE_PATHS)"


def extra_patterns(text):
    """Parse EXTRA_SENSITIVE_PATHS: comma- or newline-separated regexes on the file path."""
    return [(p.strip(), EXTRA_REASON) for p in re.split(r"[,\n]", text or "") if p.strip()]


def diff_lines(patch, sign):
    """The lines a patch adds (sign "+") or removes (sign "-"), without the sign."""
    head = sign * 3
    return [line[1:] for line in (patch or "").splitlines() if line.startswith(sign) and not line.startswith(head)]


def major(version):
    """The part of a version that marks a breaking change: 2 in 2.3.1, 0.4 in 0.4.1 (semver rule)."""
    numbers = re.findall(r"\d+", version.split("@")[-1])
    if not numbers:
        return version
    return numbers[0] if numbers[0] != "0" or len(numbers) == 1 else f"0.{numbers[1]}"


def dependencies(lines, kind):
    """{package name: version or ""} for the dependency lines among `lines`."""
    found = {}
    for line in lines:
        text = line.split("#")[0] if kind != "npm" else line
        for form in LINE_FORMS[kind]:
            match = form.match(text)
            if match and match.group(1).lower() not in NOT_PACKAGES:
                found[match.group(1).lower()] = match.group(2) or ""
                break
    return found


def dependency_reason(changed, kind):
    """Why a dependency-file change needs the owner, or None for in-major bumps and other edits."""
    before = dependencies(diff_lines(changed.get("patch"), "-"), kind)
    after = dependencies(diff_lines(changed.get("patch"), "+"), kind)
    added = sorted(name for name in after if name not in before)
    if added:
        return "adds a new dependency: " + ", ".join(added)
    upgraded = sorted(name for name, version in after.items()
                      if before[name] != version and major(before[name]) != major(version))
    if upgraded:
        return "major version upgrade: " + ", ".join(upgraded)
    return None


def sensitive_reasons(files, extra=()):
    """Return [(path, reason)] for every changed file the owner must approve.

    `files` is GitHub's "list pull request files" answer: dicts with filename, status, patch.
    A renamed file is checked under both its old and new name. `extra` adds this repo's own
    (pattern, reason) pairs, e.g. its sign-in code.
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
        # Join the added lines, so a statement split over lines ("DELETE\nFROM users") is caught.
        added = "\n".join(diff_lines(changed.get("patch"), "+"))
        if not found:
            for pattern, why in DANGEROUS_LINES:
                if pattern.search(added):
                    found = why
                    break
        if not found and any(WORKFLOW_FILE.search(path) for path in paths):
            if changed.get("patch") is None and changed.get("status") != "removed":
                found = "changes a workflow GitHub didn't show the diff of"
            elif WORKFLOW_RISK.search(added):
                found = "gives a workflow secrets or more permissions"
        if not found:
            kind = next((k for path in paths for pattern, k in DEPENDENCY_FILES if pattern.search(path)), None)
            if kind and changed.get("patch") is None and changed.get("status") != "removed":
                found = "changes dependencies (GitHub didn't show the diff)"
            elif kind:
                found = dependency_reason(changed, kind)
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
