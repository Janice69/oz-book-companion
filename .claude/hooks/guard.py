#!/usr/bin/env python3
"""Safety guard: runs before every tool call and blocks dangerous actions.

Exit code 2 blocks the action and shows the reason to Claude.
Do NOT add `|| true` to the hook command in settings.json: that turns every block into "allow".
"""
import json
import os
import re
import subprocess
import sys

ALLOWED_ENV_FILES = {".env.example", ".env.sample", ".env.template"}
SECRET_FILE_PATTERNS = [r"(^|/)\.env(\.[^/]*)?$", r"\.pem$", r"\.key$", r"(^|/)id_(rsa|ed25519|ecdsa)$"]
PROTECTED_BRANCHES = {"main", "master"}


def block(reason):
    print(f"BLOCKED by .claude/hooks/guard.py: {reason}", file=sys.stderr)
    sys.exit(2)


def is_secret_file(path):
    name = os.path.basename(path)
    if name in ALLOWED_ENV_FILES:
        return False
    return any(re.search(p, path) for p in SECRET_FILE_PATTERNS)


def current_branch():
    try:
        out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"],
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip()
    except Exception:
        return ""


def check_bash(command):
    cmd = " ".join(command.split())

    # Deleting folders recursively: force-delete anything, or recursive delete of a broad target
    for rm_args in re.findall(r"\brm\s+([^;&|]*)", cmd):
        words = rm_args.split()
        flags = "".join(w.lstrip("-") for w in words if w.startswith("-") and not w.startswith("--"))
        long_flags = {w for w in words if w.startswith("--")}
        recursive = "r" in flags.lower() or "--recursive" in long_flags
        force = "f" in flags or "--force" in long_flags
        targets = [w for w in words if not w.startswith("-")]
        broad = any(t in {"/", "/*", "~", "~/", "$HOME", ".", "./", "..", "../", "*"} for t in targets)
        if recursive and (force or broad):
            block("recursive delete (rm -r/-rf). Delete specific files instead, or ask the owner.")

    # Git: history-destroying commands
    for pattern, why in [
        (r"\bgit\s+push\b.*(\s--force\b|\s-f\b|\s--force-with-lease\b|\s\+\S)", "force push"),
        (r"\bgit\s+reset\s+--hard\b", "git reset --hard (throws away work)"),
        (r"\bgit\s+clean\s+-[a-zA-Z]*f", "git clean -f (deletes untracked files)"),
        (r"\bgit\s+branch\s+-D\b", "git branch -D (force-deletes a branch)"),
        (r"\bgit\s+(checkout|restore)\s+(--\s+)?\.(\s|$)", "discarding all changes"),
    ]:
        if re.search(pattern, cmd):
            block(f"{why}. Ask the owner to do this themselves if it's really needed.")

    # Git: never push to main/master
    m = re.search(r"\bgit\s+push\b(.*)", cmd)
    if m:
        args = [a for a in m.group(1).split() if not a.startswith("-")]
        target = args[1] if len(args) >= 2 else current_branch()
        target = target.split(":")[-1].replace("refs/heads/", "")
        if target in PROTECTED_BRANCHES or (not args[1:] and current_branch() in PROTECTED_BRANCHES):
            block(f"pushing to '{target or 'main'}'. Push a feature branch and open a pull request instead.")

    # Reading secret files from the shell
    for token in re.findall(r"[^\s'\"<>|;&]+", cmd):
        if is_secret_file(token) and re.search(r"\b(cat|less|more|head|tail|grep|rg|sed|awk|source|\.|cp|mv|base64|xxd|strings|open)\b", cmd):
            block(f"reading or copying a secrets file ({token}). Use .env.example for setting names.")

    # Downloading and running a script in one go
    if re.search(r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z)?sh\b", cmd):
        block("piping a downloaded script into a shell. Download it, read it, then ask the owner.")

    # Turning off safety
    if "--dangerously-skip-permissions" in cmd:
        block("running Claude with permission checks turned off.")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception as error:  # A broken hook must not silently allow or block everything
        print(f"guard.py could not read the tool call ({error}); allowing it.", file=sys.stderr)
        sys.exit(0)

    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input", {}) or {}

    if tool == "Bash":
        check_bash(tool_input.get("command", ""))
    elif tool in {"Read", "Edit", "MultiEdit", "Write", "NotebookEdit"}:
        path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if is_secret_file(path):
            block(f"opening a secrets file ({os.path.basename(path)}). Use .env.example for setting names.")
        if tool in {"Edit", "MultiEdit", "Write"} and re.search(r"(^|/)\.claude/hooks/", path):
            block("changing the safety hooks. Only the owner may change them.")
    sys.exit(0)


if __name__ == "__main__":
    main()
