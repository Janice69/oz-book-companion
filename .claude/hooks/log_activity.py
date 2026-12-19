#!/usr/bin/env python3
"""Agent activity log: records each action an agent takes, one JSON line per action.

Writes to logs/agent/<date>-<session>.jsonl (git-ignored). Records WHAT was done (tool,
command, file path), never file contents. Values that look like secrets are masked.
Logging must never interrupt the agent, so every error is swallowed.
"""
import datetime
import json
import os
import re
import sys

SECRET_PATTERNS = [
    r"(?i)(api[_-]?key|token|secret|password|passwd|pwd|authorization|cookie)(\s*[:=]\s*|\s+)\S+",
    r"(?i)bearer\s+\S+",
    r"\b(sk|pk|rk)-[A-Za-z0-9_-]{12,}",
    r"\bgh[pousr]_[A-Za-z0-9]{20,}",
    r"\bgithub_pat_[A-Za-z0-9_]{20,}",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"://[^/\s:@]+:[^/\s@]+@",
]


def mask(text):
    text = str(text)[:300]
    for pattern in SECRET_PATTERNS:
        text = re.sub(pattern, "<REDACTED>", text)
    return text


def main():
    try:
        data = json.load(sys.stdin)
        tool_input = data.get("tool_input", {}) or {}
        entry = {
            "time": datetime.datetime.now().isoformat(timespec="seconds"),
            "event": data.get("hook_event_name", ""),
            "tool": data.get("tool_name", ""),
        }
        if "command" in tool_input:
            entry["command"] = mask(tool_input["command"])
        for key in ("file_path", "notebook_path", "pattern", "url", "description"):
            if key in tool_input:
                entry[key] = mask(tool_input[key])
        response = data.get("tool_response")
        if isinstance(response, dict) and "is_error" in response:
            entry["error"] = bool(response.get("is_error"))

        project = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
        folder = os.path.join(project, "logs", "agent")
        os.makedirs(folder, exist_ok=True)
        session = re.sub(r"[^A-Za-z0-9_-]", "", str(data.get("session_id", "session")))[:40]
        name = f"{datetime.date.today().isoformat()}-{session}.jsonl"
        with open(os.path.join(folder, name), "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
    except Exception:
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
