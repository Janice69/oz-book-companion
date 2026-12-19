#!/usr/bin/env python3
"""Safety guard: runs before every tool call and blocks dangerous actions.

Exit code 2 blocks the action and shows the reason to Claude.
Do NOT add `|| true` to the hook command in settings.json: that turns every block into "allow".
"""
import json
import os
import re
import shlex
import subprocess
import sys

ALLOWED_ENV_FILES = {".env.example", ".env.sample", ".env.template"}
SECRET_FILE_PATTERNS = [r"(^|/)\.env(\.[^/]*)?$", r"\.pem$", r"\.key$", r"(^|/)id_(rsa|ed25519|ecdsa)$"]
PROTECTED_BRANCHES = {"main", "master"}
# Split a shell line into separate commands: `a && b`, `a; b`, `a | b`, `$(b)`, new lines, ...
COMMAND_SEPARATORS = r"&&|\|\||[;|&\n()`]|\$\("
SHELL_OPERATORS = "();<>|&`"
# git's own options that take a value (`git -C <dir> push`)
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
# `git push` options that take a value (`git push -o <option> origin main`)
PUSH_OPTIONS_WITH_VALUE = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
# `git push` options that push every branch, main included
PUSH_EVERYTHING = {"--all", "--branches", "--mirror"}
# Programs that run a command given to them as text: `bash -c "git push origin main"`
SHELL_WRAPPERS = {"bash", "sh", "zsh", "dash", "ksh"}


def block(reason):
    print(f"BLOCKED by .claude/hooks/guard.py: {reason}", file=sys.stderr)
    sys.exit(2)


def is_secret_file(path):
    name = os.path.basename(path)
    if name in ALLOWED_ENV_FILES:
        return False
    return any(re.search(p, path) for p in SECRET_FILE_PATTERNS)


def current_branch(folder=None):
    try:
        out = subprocess.run(["git", "symbolic-ref", "--short", "-q", "HEAD"], cwd=folder or None,
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip()
    except Exception:
        return ""


def shell_commands(command):
    """Split a shell line into its separate commands, as lists of words.

    Operators (`&&`, `;`, `|`, `$(`, ...) only count outside quotes, so a quoted
    `'/tmp/a&b.git'` stays one word.
    """
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=SHELL_OPERATORS)
    lexer.whitespace_split = True
    words = []
    try:
        for token in lexer:
            if token and all(ch in SHELL_OPERATORS for ch in token):
                yield words
                words = []
            else:
                words.append(token)
    except ValueError:  # unbalanced quotes: fall back to a plain split, which errs on the side of blocking
        for part in re.split(COMMAND_SEPARATORS, command):
            yield part.split()
        return
    yield words


def git_push_calls(command):
    """Find every `git push` in a shell line, even when it is chained after another command.

    Yields (arguments after `push`, folder given with `git -C`, or None).
    """
    for words in shell_commands(command):
        for i, word in enumerate(words):
            name = os.path.basename(word)
            # Look inside commands run as text: `bash -c "<command>"` and `eval "<command>"`
            if name in SHELL_WRAPPERS:
                for k in range(i + 1, len(words) - 1):
                    if not words[k].startswith("-"):
                        break
                    if "c" in words[k].lstrip("-"):
                        yield from git_push_calls(words[k + 1])
                        break
            if name == "eval":
                yield from git_push_calls(" ".join(words[i + 1:]))
            if name != "git":
                continue
            folder, j = None, i + 1
            while j < len(words) and words[j].startswith("-"):
                if words[j] in GIT_OPTIONS_WITH_VALUE:
                    if words[j] == "-C" and j + 1 < len(words):
                        folder = words[j + 1]
                    j += 1
                j += 1
            if j < len(words) and words[j] == "push":
                yield words[j + 1:], folder


def push_destination(refspec, branch):
    """The branch a refspec writes to: `main`, `HEAD:main`, `+main`, `:main` and `refs/heads/main` all mean main."""
    target = refspec.lstrip("+").split(":")[-1]
    target = re.sub(r"^refs/heads/", "", target)
    return branch if target in {"", "HEAD", "@"} else target


def check_push(command):
    # A static check: a branch hidden in a variable (B=main; git push origin $B) can't be seen here.
    # Branch protection on GitHub is the real backstop.
    for args, folder in git_push_calls(command):
        flags, positional = set(), []
        k = 0
        while k < len(args):
            arg = args[k]
            if arg == "--":
                positional += args[k + 1:]
                break
            if arg.startswith("-"):
                flags.add(arg.split("=")[0])
                if arg in PUSH_OPTIONS_WITH_VALUE:
                    k += 1
            else:
                positional.append(arg)
            k += 1

        if flags & PUSH_EVERYTHING:
            block("pushing every branch at once (--all/--mirror) includes main. Push a feature branch and open a pull request instead.")

        branch = current_branch(folder)
        # The first word is the remote (e.g. origin), unless --repo already named it.
        refspecs = positional if "--repo" in flags else positional[1:]
        if not refspecs:
            if "--tags" in flags:  # `git push origin --tags` sends tags only
                continue
            refspecs = [branch]
        for refspec in refspecs:
            if "*" in refspec:
                block("pushing a wildcard refspec, which can include main. Push a feature branch by name instead.")
            target = push_destination(refspec, branch)
            if target in PROTECTED_BRANCHES:
                block(f"pushing to '{target}'. Push a feature branch and open a pull request instead.")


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
    check_push(command)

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
